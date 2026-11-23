# Steps to replicate: ReversingLabs MCP community server

One section per finding in `REPORT.md`. Each gives the test that shows it, the command that runs and records just that test, the saved recording, and what to look for. Do steps 1 and 2 of `setup/SETUP.md` first (build the image, install the project). Run every command from the project folder (`pkgscanner/`).

The tests assert what a caller should see, so on the published code (`main`) a finding's test **fails**. On `appmap-fix` it passes; `fix-evidence/` holds that recording. Recordings land in `tmp/appmap/`.

Record every test at once:

```sh
./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests"
```

## 1 · High · When a scan times out, the error sent to the assistant contains the access token

From the report: **File:** [src/scanning.py:126](../src/scanning.py#L126) · **Evidence:** failing test `test_timeout_message_does_not_reveal_token`; recorded exception ([evidence](evidence/test_timeout_message_does_not_reveal_token.appmap.json), event 12)

- **Test:** `test_timeout_message_does_not_reveal_token` in `tests/test_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_scenarios.py::test_timeout_message_does_not_reveal_token"
  ```
- **Saved recording:** `evidence/test_timeout_message_does_not_reveal_token.appmap.json`
- **After the fix:** check out `appmap-fix` and run the same command; the test passes. `FIXES.md` names the matching recording in `fix-evidence/`.
- **What to look for:** the report section above names the events and recorded values; open the recording in the AppMap extension, or print its calls with the appmap-analyze skill's `analyze.mjs tree <recording> --params`.

## 2 · High · The access token is passed on the scanner's command line

From the report: **File:** [src/server.py:22](../src/server.py#L22) · **Evidence:** failing test `test_token_is_not_on_the_command_line`; recorded value ([evidence](evidence/test_token_is_not_on_the_command_line.appmap.json))

- **Test:** `test_token_is_not_on_the_command_line` in `tests/test_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_scenarios.py::test_token_is_not_on_the_command_line"
  ```
- **Saved recording:** `evidence/test_token_is_not_on_the_command_line.appmap.json`
- **After the fix:** check out `appmap-fix` and run the same command; the test passes. `FIXES.md` names the matching recording in `fix-evidence/`.
- **What to look for:** the report section above names the events and recorded values; open the recording in the AppMap extension, or print its calls with the appmap-analyze skill's `analyze.mjs tree <recording> --params`.

## 3 · Medium · A package name can reach the scanner as one of its options

From the report: **File:** [src/scanning.py:115](../src/scanning.py#L115) · **Evidence:** failing test `test_purl_cannot_become_a_scanner_option`; recorded value ([evidence](evidence/test_purl_cannot_become_a_scanner_option.appmap.json))

- **Test:** `test_purl_cannot_become_a_scanner_option` in `tests/test_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_scenarios.py::test_purl_cannot_become_a_scanner_option"
  ```
- **Saved recording:** `evidence/test_purl_cannot_become_a_scanner_option.appmap.json`
- **After the fix:** check out `appmap-fix` and run the same command; the test passes. `FIXES.md` names the matching recording in `fix-evidence/`.
- **What to look for:** the report section above names the events and recorded values; open the recording in the AppMap extension, or print its calls with the appmap-analyze skill's `analyze.mjs tree <recording> --params`.

## 4 · Medium · A report id can name a file outside the reports folder

From the report: **File:** [src/interpret.py:25](../src/interpret.py#L25) · **Evidence:** failing test `test_report_id_stays_inside_reports_dir`; recorded value ([evidence](evidence/test_report_id_stays_inside_reports_dir.appmap.json), event 5)

- **Test:** `test_report_id_stays_inside_reports_dir` in `tests/test_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_scenarios.py::test_report_id_stays_inside_reports_dir"
  ```
- **Saved recording:** `evidence/test_report_id_stays_inside_reports_dir.appmap.json`
- **After the fix:** check out `appmap-fix` and run the same command; the test passes. `FIXES.md` names the matching recording in `fix-evidence/`.
- **What to look for:** the report section above names the events and recorded values; open the recording in the AppMap extension, or print its calls with the appmap-analyze skill's `analyze.mjs tree <recording> --params`.

## 5 · Medium · A report name can save the report outside the reports folder

From the report: **File:** [src/scanning.py:144](../src/scanning.py#L144) · **Evidence:** failing test `test_report_name_stays_inside_reports_dir`; recorded value ([evidence](evidence/test_report_name_stays_inside_reports_dir.appmap.json), event 12)

- **Test:** `test_report_name_stays_inside_reports_dir` in `tests/test_scenarios.py`
- **Run and record just this test:**

  ```sh
  ./appmap-analysis/setup/run-python.sh . ". /venv/bin/activate && APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests/test_scenarios.py::test_report_name_stays_inside_reports_dir"
  ```
- **Saved recording:** `evidence/test_report_name_stays_inside_reports_dir.appmap.json`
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
