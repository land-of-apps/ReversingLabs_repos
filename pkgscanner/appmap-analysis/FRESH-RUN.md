# Fresh run compared with the rebuilt analysis — rl-mcp-community

**Branch:** `appmap-fresh-run`, started from the project's code (`f012807`) · **Date:** 2026-11-21

The rebuilt analysis (`appmap-analysis` branch) reproduced the findings shown in the video. This
fresh run started over from the project's code and drove what that analysis did not: manifest
scans, version comparison, `interpret` tasks, and a scanner that crashes or writes a broken
report. Same mock scanner, made-up package names and token; eight tests in
`tests/test_fresh_run.py`, recorded with AppMap.

**Recording config.** Unchanged from the rebuilt analysis (`src` and `tests`). The private helper
functions (`_run_scan`, `_report_path`, `_make_report_id`) are recorded by default, and the
import-order note in `tests/conftest.py` keeps `get_auth_args` in the recordings, so every flow
below can be followed end to end without config changes.

## Result

| Test | Result | Relation to the rebuilt findings |
| --- | --- | --- |
| Manifest scan returns a summary | ✅ pass | — |
| Version comparison (`rl_protect_diff_behavior`) | ✅ pass | — |
| `interpret` vulnerabilities for one package | ✅ pass | — |
| Broken report is reported without the token | ✅ pass | — |
| Version comparison report ids stay in the reports folder | ❌ fail | **Same cause as #4** (report id reaches files outside the folder): `_report_path(report_id='../../outside/other')` is called twice and both resolve outside |
| Manifest path cannot become a scanner option | ❌ fail | **Same cause as #3** (values reach the command line as options): `_run_scan(target='--rl-portal-server=…')` from `rl_protect_scan_manifest` |
| Scanner crash message does not reveal the token | ❌ fail | **New route for #1** (token in error text): see below |
| Manifest path outside the project mount is refused | ❌ fail | **New, low**: see below |

## New since the rebuilt analysis

1. **🟡 A crash message can carry the token, if the scanner prints its command line.** When the
   scanner exits without a report, `_run_scan` raises `RuntimeError("rl-protect produced an empty
   report (exit code 1). stderr: …")` with the scanner's full stderr, and the MCP server returns
   that text to the AI assistant (recorded exception on `_run_scan`). The mock scanner prints
   its command line on a crash; **whether the real `rl-protect` does was not tested.** Either way,
   the fix for #2 (token out of the command line) closes this, and trimming stderr in the message
   is cheap insurance.
2. **🟢 `rl_protect_scan_manifest` accepts any path in the container.** The tool's description
   says manifests live under the `/project` mount, but the recorded call shows `/etc/hostname`
   passed straight to `_run_scan` and the scanner. Low on its own (the scanner reads manifests;
   what it reports back is package data), but the server could refuse paths outside the project
   mount the same way `_validate_output_path` already does for the output folder.

## Summary

The fresh run reached the same two root causes as the rebuilt analysis through two more tools
(`rl_protect_diff_behavior` and `rl_protect_scan_manifest`), found one more route for the token
to reach the assistant (conditional on the real scanner's behavior), and one low finding. It found
nothing that contradicts the rebuilt findings. The fixes named in `REPORT.md` (a containment check
on every assistant-supplied path, `--` or a `pkg:` check before targets, the token in the
environment) cover all four.
