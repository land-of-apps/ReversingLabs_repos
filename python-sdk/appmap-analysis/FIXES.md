# Fixes for the AppMap findings — ReversingLabs Python SDK

**Branch:** `appmap-fix` (built on `appmap-analysis` and `appmap-fresh-run`) · **Date:** 2026-11-21

Each finding in `REPORT.md` and `FRESH-RUN.md` has a fix on this branch. The finding's failing test
now passes, and the AppMap recording of that test was made again to show the new flow. To accept
a fix, merge the commit that makes it (or the whole branch); to decline one, leave it out.

Tests: `pytest tests` — 147 pass. The scenario tests use the mock appliance in
`tests/fake_a1000.py`; no appliance, account or live service is used.

| # | Finding | Fix | Where | Test that now passes |
| --- | --- | --- | --- | --- |
| 1 | A failed later page returns a shorter list and no error | Check every page with `__raise_on_error` | `a1000.py` `get_yara_repositories_aggregated` | `test_failed_page_raises_an_error` |
| 2 | The login token goes to whichever server a next-page link names | Follow a link only when scheme, host and port match the client's host (`helper.is_same_origin`) | `a1000.py`, `helper.py` | `test_token_stays_with_the_appliance` |
| 2b | Same, for TitaniumScale's `task_url` (fresh run) | Refuse a `task_url` on another server | `tiscale.py` `get_results` | `test_tiscale_token_stays_with_the_appliance` |
| 3 | A request to a silent appliance waits forever | `A1000(timeout=60)`: every session request uses it | `a1000.py` | `test_silent_appliance_does_not_hang_a_request` |
| 4 | Username/password login can wait forever | The login request uses the same timeout | `a1000.py` `__get_token` | `test_silent_appliance_does_not_hang_login` |
| 5 | The aggregated call returns one list per page | `extend` instead of `append`, so `max_results` counts repositories | `a1000.py` | `test_aggregated_repositories_is_one_list_of_repositories` |
| — | Portal upload headers stay on later requests (fresh run, low) | Upload headers go on a copy for that request only | `advanced.py` `submit_package` | `test_portal_status_request_does_not_carry_upload_headers` |

The two silent-appliance tests pass `timeout=2` so they finish quickly, and check that a default
limit is set. The existing `test_a1000.py` tests now expect `timeout=60` on session calls.

## Risk analysis

| Fix | What could go wrong | How likely | Mitigation |
| --- | --- | --- | --- |
| 1 | A caller that relied on partial results when a later page failed now gets an exception | Low; the old result looked complete, which is worse | The exception is the SDK's usual error type for that status |
| 2, 2b | An appliance behind a proxy that rewrites next-page links to another host name now fails | Low | The error names the link; callers can create the client with the host the links use |
| 3, 4 | A legitimately slow request (a large report) longer than 60 seconds now times out | Medium for some endpoints | `timeout` is a constructor argument: pass a larger number, a `(connect, read)` pair, or `None` for the old behaviour |
| 5 | A caller that expected a list of pages now receives a flat list | Medium if anyone depends on the old shape | Matches the other aggregated methods and the docstring ("list of results") |
| Portal headers | None expected | Very low | — |

## Before and after, as AppMap recorded it

Each fix's before graph, code change and after graph are side by side in
[`before-after/BEFORE-AFTER.md`](before-after/BEFORE-AFTER.md).
