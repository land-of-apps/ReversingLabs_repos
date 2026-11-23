# Fixes for the AppMap findings — rl-mcp-community

**Branch:** `appmap-fix` (built on `appmap-analysis` and `appmap-fresh-run`) · **Date:** 2026-11-21

Each finding in `REPORT.md` and `FRESH-RUN.md` has a fix on this branch. The finding's failing test
now passes, and the AppMap recording of that test was made again to show the new flow. To accept
a fix, merge the commit that makes it (or the whole branch); to decline one, leave it out.

Tests: `pytest tests` — 24 pass, 1 expected failure (below). Run against the mock scanner in
`tests/fake_rl_protect.py`; no ReversingLabs account or live service is used.

| # | Finding | Fix | Where | Test that now passes |
| --- | --- | --- | --- | --- |
| 1 | A timeout error contains the access key | Catch `TimeoutExpired`; raise `rl-protect timed out after N seconds`. Scanner stderr in error text has the key and proxy password replaced with `[redacted]` | `src/scanning.py` `_run_scan`; `src/server.py` `redact_secrets` | `test_timeout_message_does_not_reveal_token`, `test_scanner_crash_message_does_not_reveal_token` |
| 2 | The access key is on the scanner's command line | With `RL_CONNECTION_ID` (and optional `RL_CONFIG_PATH`), scans pass `--connection-id` and no key; the key is saved once with `rl-protect server connect`. `RL_TOKEN` alone still works as before | `src/server.py` `get_auth_args` | `test_token_is_not_on_the_command_line` (runs with a saved connection), `test_scan_with_only_a_token_still_runs` |
| 3 | A package name can become a scanner option | Every entry must start with `pkg:`; a manifest path may not start with `-` | `src/scanning.py` `_normalize_purls`, `_check_manifest_path` | `test_purl_cannot_become_a_scanner_option`, `test_manifest_path_cannot_become_a_scanner_option` |
| 4 | A report ID can name a file outside the reports folder | Resolve the path; refuse it unless the reports folder contains it | `src/interpret.py` `_report_path` | `test_report_id_stays_inside_reports_dir`, `test_diff_behavior_report_ids_stay_inside_reports_dir` |
| 5 | A report name can save outside the reports folder | Letters, digits, `-` and `_` only, checked before the scan | `src/scanning.py` `_check_report_name` | `test_report_name_stays_inside_reports_dir` |

**Not changed.** `test_manifest_path_outside_the_project_mount_is_refused` is marked `xfail`:
whether manifests must live under `/project` is a decision for the maintainers.

## Risk analysis

| Fix | What could go wrong | How likely | Mitigation |
| --- | --- | --- | --- |
| 1 | An operator loses the command line in timeout messages, which helped debugging | Low | The timeout is still reported with its length; the command is in the server's debug log |
| 2 | Only helps deployments that set `RL_CONNECTION_ID`; `RL_TOKEN`-only setups still put the key on the command line. `rl-protect` reads a key only from its command line or a saved connection (checked against rl-protect 1.3.0's help text), so no complete fix exists without the one-time `server connect` step | Certain, by design | Document the saved-connection setup in the README and Docker instructions; the server keeps working unchanged until then |
| 3 | An agent that sent package names without `pkg:` (for example `npm/react`) now gets an error | Low: the tool's description already asks for PURLs | The error message says what is expected |
| 4 | None expected: valid report IDs resolve inside the folder | Very low | — |
| 5 | A report name with spaces or dots, which worked before, is now refused | Low to medium | The error lists the allowed characters; the tool's examples already use dashes |

## Before and after, as AppMap recorded it

Each fix's before graph, code change and after graph are side by side in
[`before-after/BEFORE-AFTER.md`](before-after/BEFORE-AFTER.md).
