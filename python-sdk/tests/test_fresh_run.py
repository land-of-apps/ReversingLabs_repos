"""Fresh-run scenario tests: the clients the appmap-analysis branch did not drive
(TitaniumScale upload and polling, the Spectra Assure portal client).

They run against mock HTTP services on 127.0.0.1 defined below; no real
appliance, account or network service is used. Each test asserts what a caller
should see; a failing test is a finding candidate in appmap-analysis/FRESH-RUN.md.
"""
import io
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from ReversingLabs.SDK.advanced import SpectraAssureClient
from ReversingLabs.SDK.tiscale import TitaniumScale

TOKEN = "test-token-not-a-real-secret"


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _handle(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        self.server.requests.append({
            "method": self.command, "path": self.path,
            "authorization": self.headers.get("Authorization"),
            "content_type": self.headers.get("Content-Type"),
            "content_disposition": self.headers.get("Content-Disposition"),
        })
        route = self.server.routes.get((self.command, self.path.split("?")[0]))
        if route is None:
            return self._reply(404, {"detail": "not found"})
        status, body = route() if callable(route) else route
        self._reply(status, body)

    do_GET = do_POST = _handle


class MockService:
    """An HTTP server on 127.0.0.1 answering fixed routes and logging requests."""

    def __init__(self, routes=None):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.server.daemon_threads = True
        self.server.requests = []
        self.server.routes = routes or {}
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server.server_port}"

    @property
    def requests(self):
        return self.server.requests

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def services():
    made = []

    def make(routes=None):
        s = MockService(routes)
        made.append(s)
        return s

    yield make
    for s in made:
        s.close()


# --- TitaniumScale ------------------------------------------------------------

def test_tiscale_upload_and_results_on_the_same_host(services):
    svc = services()
    svc.server.routes.update({
        ("POST", "/api/tiscale/v1/upload"): (200, {"task_url": f"{svc.url}/api/tiscale/v1/task/1"}),
        ("GET", "/api/tiscale/v1/task/1"): (200, {"processed": True, "tc_report": []}),
    })
    ts = TitaniumScale(host=svc.url, token=TOKEN, wait_time_seconds=0, retries=1)
    result = ts.upload_sample_and_get_results(file_source=io.BytesIO(b"sample"))
    assert result.json()["processed"] is True


def test_tiscale_token_stays_with_the_appliance(services):
    """Finding candidate. After an upload, the client fetches the result from
    the task_url the appliance returns; the token should not go to another host."""
    elsewhere = services({("GET", "/api/tiscale/v1/task/1"): (200, {"processed": True})})
    svc = services({("POST", "/api/tiscale/v1/upload"): (200, {"task_url": f"{elsewhere.url}/api/tiscale/v1/task/1"})})
    ts = TitaniumScale(host=svc.url, token=TOKEN, wait_time_seconds=0, retries=1)
    try:
        ts.upload_sample_and_get_results(file_source=io.BytesIO(b"sample"))
    except Exception:
        pass
    assert [r["authorization"] for r in elsewhere.requests if r["authorization"]] == []


# --- Spectra Assure portal client --------------------------------------------

PKG = ("proj", "pkg", "1.0")


def _portal_routes(svc_url):
    base = "/api/public/v1"
    org, grp = "org", "grp"
    return {
        ("POST", f"{base}/scan/{org}/{grp}/pkg:rl/proj/pkg@1.0"): (200, {"status": "accepted"}),
        ("GET", f"{base}/status/{org}/{grp}/pkg:rl/proj/pkg@1.0"): (200, {"status": "done"}),
    }


def test_portal_submit_then_status(services):
    svc = services()
    svc.server.routes.update(_portal_routes(svc.url))
    client = SpectraAssureClient(host=svc.url, token=TOKEN, organization="org", group="grp")
    assert client.submit_package(b"zip-bytes", "pkg.zip", *PKG).status_code == 200
    assert client.get_analysis_status(*PKG).json() == {"status": "done"}


def test_portal_status_request_does_not_carry_upload_headers(services):
    """Finding candidate. submit_package sets Content-Type and
    Content-Disposition for the upload; a later status request should not
    still claim to be a file attachment."""
    svc = services()
    svc.server.routes.update(_portal_routes(svc.url))
    client = SpectraAssureClient(host=svc.url, token=TOKEN, organization="org", group="grp")
    client.submit_package(b"zip-bytes", "pkg.zip", *PKG)
    client.get_analysis_status(*PKG)
    status_request = svc.requests[-1]
    assert status_request["content_disposition"] is None, status_request
