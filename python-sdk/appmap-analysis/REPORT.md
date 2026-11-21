# AppMap Runtime Analysis — ReversingLabs Python SDK (A1000 client)

**Scope:** `ReversingLabs.SDK.a1000` at `da12206` (Merge branch 'develop' into 'main') ·
**Date:** 2026-11-21 · **Branch:** `appmap-analysis` (recording config, scenario tests, this report)

**Method:** runtime analysis. The existing suite (135 tests) and eight new scenario tests in
`tests/test_a1000_scenarios.py` were recorded with AppMap (appmap-python 4.0.0, CLI 3.206.0),
run inside a Docker container.

> ⚠️ **How this analysis works.** AppMap records every function call, argument, return value
> and outgoing HTTP request while tests run. The existing tests replace the network with
> `requests_mock`, so they never exercise what happens between the SDK and a real appliance.
> Eight scenario tests were written for this analysis against `tests/fake_a1000.py`, an
> in-process HTTP server that can fail a page, point its "next" link at another server, or
> never answer. No real appliance, account or network service was used. Every test asserts what
> a caller should see, so a failing test is a finding. Produced with the beta `appmap-analyze`
> skill.

## What the code does

The `A1000` class is the Python client for ReversingLabs' A1000 malware analysis appliance. A
script creates it with the appliance's address and a login token (or a username and password,
which it exchanges for a token), then calls methods that send web requests to the appliance.
Methods ending in `_aggregated` fetch every page of a long list and return them together.

## Summary

| Severity | Findings | Action required |
| --- | --- | --- |
| 🔴 High | 0 | — |
| 🟡 Medium | 3 (#1, #2, #3) | Check every page's status; keep the token on the appliance; set a time limit |
| 🟢 Low | 2 (#4, #5) | Time limit on login; return one list from the aggregated call |

All five come from the paging and request code that every method shares. 138 of 143 tests pass;
the five that fail are the findings.

## Findings

### 1 · 🟡 MEDIUM — When a later page fails, the caller gets a shorter list and no error

**File:** [ReversingLabs/SDK/a1000.py:1828](../ReversingLabs/SDK/a1000.py#L1828) ·
**Evidence:** failing test `test_failed_page_raises_an_error`; recorded HTTP status and return
value ([evidence](evidence/test_failed_page_raises_an_error.appmap.json), event 9)

**Background.** `get_yara_repositories_aggregated` lists the YARA rule repositories configured
on the appliance. It asks for page 1 through `get_yara_repositories`, which checks the reply,
then follows each "next" link with the private helper `__get_request`, which does not.

```
get_yara_repositories_aggregated
 ├─ page 1: get_yara_repositories → GET → 200 → __raise_on_error  ✓ checked
 └─ page 2: __get_request          → GET → 503                     ✗ not checked
                                   └─ .json().get("results", []) → []
returns [[repo-a, repo-b, repo-c], []]          no error           (recorded)
```

```
$ node analyze.mjs tree tmp/appmap/pytest/test_failed_page_raises_an_error.appmap.json --params --depth 4 --hide _update_headers,__init__,__validate_host
…
A1000#get_yara_repositories_aggregated(active_filter=None, page_size=100, max_results=None) -> [[{'id': 1, 'name': 'repo-a'}, {'id': 2…   <thread 1>
  A1000#get_yara_repositories(active_filter=None, page_size=100, page_number=1) -> <Response [200]>
    A1000#__get_request(url=http://127.0.0.1:43401/api/yara/reposit…, params={'active_filter': None, 'page_size': 10…) -> <Response [200]>
      HTTP GET http://127.0.0.1:43401/api/yara/repositories/ -> 200
    A1000.__raise_on_error(response=<Response [200]>) -> None
  A1000#__get_request(url=http://127.0.0.1:43401/api/yara/reposit…, params=None) -> <Response [503]>
    HTTP GET http://127.0.0.1:43401/api/yara/repositories/ -> 503
…
```

Recorded return value: `[[{'id': 1, 'name': 'repo-a'}, {'id': 2, 'name': 'repo-b'}, {'id': 3,
'name': 'repo-c'}], []]`.

**What is right.** The first page is checked, and an error there reaches the caller.

**What is off.** A busy or restarting appliance turns into a partial list that looks complete.
A script that compares rule repositories, or acts on "everything configured", works on
incomplete data without knowing.

**Fix.** Call `self.__raise_on_error(response)` after each `__get_request` in the paging loop.
The regression test is `test_failed_page_raises_an_error`.

### 2 · 🟡 MEDIUM — The login token goes to whichever server the "next" link names

**File:** [ReversingLabs/SDK/a1000.py:1828](../ReversingLabs/SDK/a1000.py#L1828) ·
**Evidence:** failing test `test_token_stays_with_the_appliance`; recorded HTTP requests
([evidence](evidence/test_token_stays_with_the_appliance.appmap.json), events 16 and 33)

**Background.** The client keeps the token in an `Authorization` header and sends it with every
request. The paging loop requests the "next" URL exactly as the reply gives it.

```
$ node analyze.mjs tree tmp/appmap/pytest/test_token_stays_with_the_appliance.appmap.json --params --depth 4 --hide _update_headers,__init__,__validate_host
…
A1000#get_yara_repositories_aggregated(active_filter=None, page_size=100, max_results=None) -> [[{'id': 1, 'name': 'repo-a'}, {'id': 2…   <thread 1>
  A1000#get_yara_repositories(active_filter=None, page_size=100, page_number=1) -> <Response [200]>
    A1000#__get_request(url=http://127.0.0.1:45603/api/yara/reposit…, params={'active_filter': None, 'page_size': 10…) -> <Response [200]>
      HTTP GET http://127.0.0.1:45603/api/yara/repositories/ -> 200
    A1000.__raise_on_error(response=<Response [200]>) -> None
  A1000#__get_request(url=http://127.0.0.1:33259/api/yara/reposit…, params=None) -> <Response [200]>
    HTTP GET http://127.0.0.1:33259/api/yara/repositories/ -> 200
…
```

Recorded request headers: event 16, the appliance (`127.0.0.1:45603`), and event 33, the other
server (`127.0.0.1:33259`), both carry `Authorization: Token test-token-not-a-real-secret`.

**What is off.** Anything that can shape the appliance's reply (a proxy, a misconfigured
appliance, a compromised one) can send the client to another host, and the client hands that
host its token. The test used a second local server as the "other host".

**Fix.** Before following a "next" link, check that its scheme, host and port match the
appliance's; otherwise raise. The regression test is `test_token_stays_with_the_appliance`.

### 3 · 🟡 MEDIUM — A request to an appliance that stops answering waits forever

**File:** [ReversingLabs/SDK/a1000.py:2678](../ReversingLabs/SDK/a1000.py#L2678) ·
**Evidence:** failing test `test_silent_appliance_does_not_hang_a_request`; recorded call with
no return ([evidence](evidence/test_silent_appliance_does_not_hang_a_request.appmap.json))

**Background.** Every A1000 method sends its request through `__get_request`, `__post_request`,
`__put_request` or `__delete_request`, which call the `requests` session without a `timeout`.

```
$ node analyze.mjs tree tmp/appmap/pytest/test_silent_appliance_does_not_hang_a_request.appmap.json --params --depth 4 --hide _update_headers,__init__,__validate_host
FakeA1000#set(switches={'silent': True}) -> None   <thread 1>
test_a1000_scenarios._finishes(fn=<function test_silent_appliance_does_no…) -> False  [5.00s]   <thread 1>
test_a1000_scenarios._client(fake=<tests.fake_a1000.FakeA1000 object at 0…, kw={}) -> <ReversingLabs.SDK.a1000.A1000 object a…   <thread 11>
  FakeA1000#url (get)() -> http://127.0.0.1:36927
A1000#get_yara_repositories(active_filter=None, page_size=None, page_number=1)   <thread 11>
  A1000#__get_request(url=http://127.0.0.1:36927/api/yara/reposit…, params={'active_filter': None, 'page_size': No…)
    HTTP GET http://127.0.0.1:36927/api/yara/repositories/
…
```

The GET has no response and `get_yara_repositories` has no return: the call was still waiting
when the recording ended, five seconds later.

**What is off.** An appliance that accepts the connection and then stalls (overloaded, mid
restart, behind a stuck proxy) leaves the calling script, scheduled job or service thread
waiting indefinitely, with no error to act on.

**Fix.** Add a `timeout` parameter to `A1000.__init__` (for example 30 seconds by default) and
pass it on every session call. The regression test is
`test_silent_appliance_does_not_hang_a_request`.

### 🟢 Low

- **4** · Logging in with a username and password can also wait forever —
  [a1000.py:2491](../ReversingLabs/SDK/a1000.py#L2491) — `__get_token` calls `requests.post`
  without a timeout; the recording shows `HTTP POST …/api-token-auth/` with no response after
  five seconds ([evidence](evidence/test_silent_appliance_does_not_hang_login.appmap.json)). Use
  the same timeout as #3; regression test `test_silent_appliance_does_not_hang_login`.
- **5** · The aggregated call returns one list per page, and `max_results` counts pages —
  [a1000.py:1820](../ReversingLabs/SDK/a1000.py#L1820) — the recorded return value is
  `[[repo-a, repo-b, repo-c], [repo-d, repo-e]]` rather than five repositories
  ([evidence](evidence/test_aggregated_repositories_is_one_list_of_repositories.appmap.json),
  event 7), so `max_results=4` returns both pages. Use `results_list.extend(results)` as the other
  aggregated methods do; regression test
  `test_aggregated_repositories_is_one_list_of_repositories`.

## Checks performed

| Check | Result | Note |
| --- | --- | --- |
| Replies checked for errors | 🟡 → #1 | page 1 is checked, later pages are not |
| Where the token is sent | 🟡 → #2 | recorded headers show it on a second host |
| Time limits on requests | 🟡 → #3, #4 | no `timeout` on session calls or on login |
| Shape of aggregated results | 🟢 → #5 | list of pages instead of list of repositories |
| Existing suite | ✅ 135 pass | without the recorder (`plain-run.txt`) |
| Recorder side effects | ⚠️ see "About the tooling" | the five findings fail the same way with and without it |
| Noise check | ✅ | 88% of recorded calls are the SDK's own code |

## What the recordings showed

| # | Evidence | Found by the recording, or confirmed by it |
| --- | --- | --- |
| 1 | recorded status and return value, failing test | found: the 503 on page 2 and the empty second page in the result |
| 2 | recorded request headers, failing test | found: the same token on requests to two different hosts |
| 3 | absence (no return), failing test | confirmed: no `timeout` in the source; the recording shows the call still waiting |
| 4 | absence (no response), failing test | confirmed, as #3 |
| 5 | recorded return value, failing test | found: the nested list in the result |

All five rest on recorded evidence and a failing test; three were found by the recordings and two
confirmed.

<details>
<summary><b>Analysis detail</b> — tests, tooling</summary>

### Tests written for this analysis

`tests/test_a1000_scenarios.py`: 3 pass (the token reaches the appliance, username login, paging
stops at the last page) and 5 fail (the findings). `tests/fake_a1000.py` is the mock appliance.
`tests/conftest.py` imports `appmap.http` while recording, so outgoing requests are captured.

### About the tooling

- **Recorded test classes.** `appmap.yml` records only the analysis tests and the mock, not all
  of `tests/`: appmap-python 4.0.0 fails on the `@classmethod setup_class` the existing test
  classes use (`'classmethod' object has no attribute '__code__'`).
- **User-Agent under recording.** The SDK names the calling function in its `User-Agent` header.
  While recording, that name is the recorder's wrapper (`instrumented_fn`), so 72 existing tests
  that check the exact header fail under the recorder only (`recorded-run.txt`). They pass
  without it (`plain-run.txt`), and none of the findings depends on the header.

</details>

## How this analysis was invoked

- **Request:** rebuild the AppMap analysis of the ReversingLabs Python SDK for the Forgepoint
  review.
- **Run:** `APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests` in `python:3.12-slim`
  with the project mounted at `/src`.
- **Plain run:** `python -m pytest -rA tests`, output in [plain-run.txt](plain-run.txt).
