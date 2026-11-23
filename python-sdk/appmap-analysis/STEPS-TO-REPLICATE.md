# Steps to replicate: ReversingLabs Python SDK (A1000)

One section per finding in `REPORT.md`. Each gives the test that shows it, the command that runs and records just that test, the saved recording, and what to look for. Do steps 1 and 2 of `setup/SETUP.md` first (build the image, install the project). Run every command from the project folder (`python-sdk/`).

The tests assert what a caller should see, so on the published code (`main`) a finding's test **fails**. On `appmap-fix` it passes; `fix-evidence/` holds that recording. Recordings land in `tmp/appmap/`.

Record every test at once:

```sh
./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests"
```

## 1 · Medium · When a later page fails, the caller gets a shorter list and no error

From the report: **File:** [ReversingLabs/SDK/a1000.py:1828](../ReversingLabs/SDK/a1000.py#L1828) · **Evidence:** failing test `test_failed_page_raises_an_error`; recorded HTTP status and return value ([evidence](evidence/test_failed_page_raises_an_error.appmap.json), event 9)

- **Test:** `test_failed_page_raises_an_error` in `tests/test_a1000_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_a1000_scenarios.py::test_failed_page_raises_an_error"
  ```
- **Saved recording:** `evidence/test_failed_page_raises_an_error.appmap.json`
- **After the fix:** check out `appmap-fix` and run the same command; the test passes. `FIXES.md` names the matching recording in `fix-evidence/`.
- **What to look for:** the report section above names the events and recorded values; open the recording in the AppMap extension, or print its calls with the appmap-analyze skill's `analyze.mjs tree <recording> --params`.

## 2 · Medium · The login token goes to whichever server the "next" link names

From the report: **File:** [ReversingLabs/SDK/a1000.py:1828](../ReversingLabs/SDK/a1000.py#L1828) · **Evidence:** failing test `test_token_stays_with_the_appliance`; recorded HTTP requests ([evidence](evidence/test_token_stays_with_the_appliance.appmap.json), events 16 and 33)

- **Test:** `test_token_stays_with_the_appliance` in `tests/test_a1000_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_a1000_scenarios.py::test_token_stays_with_the_appliance"
  ```
- **Saved recording:** `evidence/test_token_stays_with_the_appliance.appmap.json`
- **After the fix:** check out `appmap-fix` and run the same command; the test passes. `FIXES.md` names the matching recording in `fix-evidence/`.
- **What to look for:** the report section above names the events and recorded values; open the recording in the AppMap extension, or print its calls with the appmap-analyze skill's `analyze.mjs tree <recording> --params`.

## 3 · Medium · A request to an appliance that stops answering waits forever

From the report: **File:** [ReversingLabs/SDK/a1000.py:2678](../ReversingLabs/SDK/a1000.py#L2678) · **Evidence:** failing test `test_silent_appliance_does_not_hang_a_request`; recorded call with no return ([evidence](evidence/test_silent_appliance_does_not_hang_a_request.appmap.json))

- **Test:** `test_silent_appliance_does_not_hang_a_request` in `tests/test_a1000_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_a1000_scenarios.py::test_silent_appliance_does_not_hang_a_request"
  ```
- **Saved recording:** `evidence/test_silent_appliance_does_not_hang_a_request.appmap.json`
- **After the fix:** check out `appmap-fix` and run the same command; the test passes. `FIXES.md` names the matching recording in `fix-evidence/`.
- **What to look for:** the report section above names the events and recorded values; open the recording in the AppMap extension, or print its calls with the appmap-analyze skill's `analyze.mjs tree <recording> --params`.

## 4 · Low · Logging in with a username and password can also wait forever —

From the report: Logging in with a username and password can also wait forever — [a1000.py:2491](../ReversingLabs/SDK/a1000.py#L2491) — `__get_token` calls `requests.post` without a timeout; the recording shows `HTTP POST …/api-token-auth/` with no response after five seconds ([evidence](evidence/test_silent_appliance_does_not_hang_login.appmap.json)). Use the same timeout as #3; regression test `test_silent_appliance_does_not_hang_login`.

- **Test:** `test_silent_appliance_does_not_hang_login` in `tests/test_a1000_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_a1000_scenarios.py::test_silent_appliance_does_not_hang_login"
  ```
- **Saved recording:** `evidence/test_silent_appliance_does_not_hang_login.appmap.json`
- **After the fix:** check out `appmap-fix` and run the same command; the test passes. `FIXES.md` names the matching recording in `fix-evidence/`.
- **What to look for:** the report section above names the events and recorded values; open the recording in the AppMap extension, or print its calls with the appmap-analyze skill's `analyze.mjs tree <recording> --params`.

## 5 · Low · The aggregated call returns one list per page, and `max_results` counts pages —

From the report: The aggregated call returns one list per page, and `max_results` counts pages — [a1000.py:1820](../ReversingLabs/SDK/a1000.py#L1820) — the recorded return value is `[[repo-a, repo-b, repo-c], [repo-d, repo-e]]` rather than five repositories ([evidence](evidence/test_aggregated_repositories_is_one_list_of_repositories.appmap.json), event 7), so `max_results=4` returns both pages. Use `results_list.extend(results)` as the other aggregated methods do; regression test `test_aggregated_repositories_is_one_list_of_repositories`. ## Checks performed | Check | Result | Note | | --- | --- | --- | | Replies checked for errors | 🟡 → #1 | page 1 is checked, later pages are not | | Where the token is sent | 🟡 → #2 | recorded headers show it on a second host | | Time limits on requests | 🟡 → #3, #4 | no `timeout` on session calls or on login | | Shape of aggregated results | 🟢 → #5 | list of pages ins

- **Test:** `test_aggregated_repositories_is_one_list_of_repositories` in `tests/test_a1000_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_a1000_scenarios.py::test_aggregated_repositories_is_one_list_of_repositories"
  ```
- **Saved recording:** `evidence/test_aggregated_repositories_is_one_list_of_repositories.appmap.json`
- **After the fix:** check out `appmap-fix` and run the same command; the test passes. `FIXES.md` names the matching recording in `fix-evidence/`.
- **What to look for:** the report section above names the events and recorded values; open the recording in the AppMap extension, or print its calls with the appmap-analyze skill's `analyze.mjs tree <recording> --params`.

## Browse the recordings

The AppMap command-line tool has a small web interface for looking through recordings: a
dashboard, the endpoints, the hotspots (where time went), and each recording's call tree.
First build each folder's index (once, and again after adding recordings); without it `query ui` stops with "query DB not found". From the project folder:

```sh
npx @appland/appmap@latest index --appmap-dir appmap-analysis/evidence && npx @appland/appmap@latest query ui --appmap-dir appmap-analysis/evidence
npx @appland/appmap@latest index --appmap-dir appmap-analysis/fix-evidence && npx @appland/appmap@latest query ui --appmap-dir appmap-analysis/fix-evidence
npx @appland/appmap@latest index --appmap-dir appmap-analysis/fresh-evidence && npx @appland/appmap@latest query ui --appmap-dir appmap-analysis/fresh-evidence
npx @appland/appmap@latest index --appmap-dir appmap-analysis/traces && npx @appland/appmap@latest query ui --appmap-dir appmap-analysis/traces
npx @appland/appmap@latest index --appmap-dir tmp/appmap && npx @appland/appmap@latest query ui --appmap-dir tmp/appmap    # anything you recorded yourself
```

`evidence/` holds the recordings behind the findings, `fix-evidence/` the same scenarios after
the fix, `fresh-evidence/` a second run, and `traces/` every recording from the last runs.

It opens in your browser. Add `--port 4000` for a fixed address, or `--no-open` when an agent
starts it for someone else. It runs only on the computer that starts it (localhost), so the
person looking has to be on that computer. To share with someone elsewhere, use the videos or
the diagram pages. From the command line, or for an agent: `appmap query tree <recording>`,
`appmap query hotspots`, and `appmap query mcp` (the same queries as tools for an AI agent). To give Claude Code those tools for an indexed folder:
`claude mcp add appmap-query -- npx -y @appland/appmap@latest query mcp --appmap-dir <folder>`.
