"""Scenario tests for the A1000 client, written for the AppMap runtime analysis.

They run the SDK against tests/fake_a1000.py, an in-process HTTP server; no
real appliance, account or network service is used. Each test asserts what a
caller should see. Five fail on this revision on purpose: each failure is a
finding in appmap-analysis/REPORT.md.
"""
import threading
from urllib.parse import parse_qs, urlparse

import pytest

from ReversingLabs.SDK.a1000 import A1000
from tests.fake_a1000 import REPOS_PAGE_1, REPOS_PAGE_2, FakeA1000

TOKEN = "test-token-not-a-real-secret"
WAIT = 5  # seconds a call may take before the test calls it stuck


@pytest.fixture
def appliance():
    with FakeA1000() as fake:
        yield fake


@pytest.fixture
def other_host():
    with FakeA1000() as fake:
        yield fake


def _client(fake, **kw):
    kw.setdefault("token", TOKEN)
    return A1000(host=fake.url, **kw)


def _finishes(fn):
    """Run fn in a thread; True if it returns or raises within WAIT seconds."""
    done = threading.Event()

    def run():
        try:
            fn()
        except Exception:
            pass
        finally:
            done.set()

    threading.Thread(target=run, daemon=True).start()
    return done.wait(WAIT)


# --- What works -------------------------------------------------------------

def test_token_goes_to_the_appliance(appliance):
    _client(appliance).get_yara_repositories(page_number=1)
    assert appliance.requests[0]["authorization"] == f"Token {TOKEN}"


def test_login_with_username_gets_a_token(appliance):
    client = A1000(host=appliance.url, username="analyst", password="pw")
    client.get_yara_repositories(page_number=1)
    assert appliance.requests[-1]["authorization"] == "Token fake-a1000-token"


def test_paging_stops_when_there_is_no_next_page(appliance):
    _client(appliance).get_yara_repositories_aggregated()
    pages = [parse_qs(urlparse(r["path"]).query)["page"] for r in appliance.requests]
    assert pages == [["1"], ["2"]]


# --- Findings: these fail on this revision ----------------------------------

def test_failed_page_raises_an_error(appliance):
    """Finding 1. If the second page fails, the caller should get an error,
    not a shorter list that looks complete."""
    appliance.set(fail_page_2=True)
    with pytest.raises(Exception):
        _client(appliance).get_yara_repositories_aggregated()


def test_token_stays_with_the_appliance(appliance, other_host):
    """Finding 2. The login token should only go to the appliance the client
    was created for, even if a "next" link names another server."""
    appliance.set(next_base=other_host.url)
    try:
        _client(appliance).get_yara_repositories_aggregated()
    except Exception:
        pass
    assert [r["authorization"] for r in other_host.requests if r["authorization"]] == []


def test_silent_appliance_does_not_hang_a_request(appliance):
    """Finding 3. A request to an appliance that never answers should time out."""
    appliance.set(silent=True)
    assert A1000(host=appliance.url, token=TOKEN)._timeout is not None, "no time limit by default"
    assert _finishes(lambda: _client(appliance, timeout=2).get_yara_repositories(page_number=1)), \
        f"get_yara_repositories was still waiting after {WAIT}s"


def test_silent_appliance_does_not_hang_login(appliance):
    """Finding 4. Logging in with a username and password should time out too."""
    appliance.set(silent=True)
    assert _finishes(lambda: A1000(host=appliance.url, username="analyst", password="pw", timeout=2)), \
        f"login was still waiting after {WAIT}s"


def test_aggregated_repositories_is_one_list_of_repositories(appliance):
    """Finding 5. The aggregated call should return the repositories, not one
    list per page, and max_results should count repositories."""
    client = _client(appliance)
    assert client.get_yara_repositories_aggregated() == REPOS_PAGE_1 + REPOS_PAGE_2
    assert client.get_yara_repositories_aggregated(max_results=4) == (REPOS_PAGE_1 + REPOS_PAGE_2)[:4]
