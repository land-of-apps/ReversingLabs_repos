# AppMap Runtime Analysis — rl-mcp-community

**Scope:** whole project at `f012807` (Updated metadata configuration) · **Date:** 2026-11-21 ·
**Branch:** `appmap-analysis` (recording config, scenario tests, this report)

**Method:** runtime analysis. The sixteen scenario tests in `tests/test_scenarios.py` were
recorded with AppMap (appmap-python 4.0.0, CLI 3.206.0), run inside a Docker container.

> ⚠️ **How this analysis works.** AppMap records every function call, argument and return
> value while tests run. The project had no tests, so sixteen were written for this analysis.
> They run the server's tools against a stand-in for the `rl-protect` scanner
> (`tests/fake_rl_protect.py`) with made-up package names and a made-up token; the real
> scanner, a ReversingLabs account and any network service were not used. Every test asserts
> what a caller should see, so a failing test is a finding. Produced with the beta
> `appmap-analyze` skill.

## What the code does

The server lets an AI assistant check open source packages before it uses them. The assistant
calls a tool such as `rl_protect_scan` with a list of package names; the server runs the
`rl-protect` command-line scanner, saves the scanner's report in a reports folder, and answers
with a short summary. Other tools read a saved report back by its report id, or write a
Markdown version of it into an output folder.

## Summary

| Severity | Findings | Action required |
| --- | --- | --- |
| 🔴 High | 2 (#1, #2) | Keep the access token out of the command line and out of error messages |
| 🟡 Medium | 3 (#3, #4, #5) | Check the values the assistant supplies before they become paths or scanner arguments |
| 🟢 Low | 0 | — |

All five come from values the AI assistant supplies, or from the access token's route to the
scanner. The output folder is already checked correctly (`_validate_output_path`), and the
same check would close #4 and #5.

## Findings

### 1 · 🔴 HIGH — When a scan times out, the error sent to the assistant contains the access token

**File:** [src/scanning.py:126](../src/scanning.py#L126) · **Evidence:** failing test
`test_timeout_message_does_not_reveal_token`; recorded exception
([evidence](evidence/test_timeout_message_does_not_reveal_token.appmap.json), event 12)

**Background.** `_run_scan` starts the scanner and waits up to `RL_SCAN_TIMEOUT` seconds. The
command line it builds includes `--rl-token <token>` (see #2). If the wait runs out, Python
raises `subprocess.TimeoutExpired`, and its message spells out the whole command line.

```
assistant ──rl_protect_scan──▶ _run_scan
                                 ├─ get_auth_args → ['--rl-token', '<token>']
                                 └─ subprocess.run(cmd, timeout=…)   scanner is slow
                                        !! TimeoutExpired: "Command '[… '--rl-token',
                                           '<token>', …]' timed out"
                                 ▼
assistant receives the error text, token included        (recorded, event 12)
```

```
$ node analyze.mjs tree tmp/appmap/pytest/test_timeout_message_does_not_reveal_token.appmap.json --params --focus _run_scan --depth 2
scanning._run_scan(target=pkg:pypi/demo-pkg@1.0.0, report_name=slow, profile=None, extra_args=[])  !! TimeoutExpired: Command '['/tmp/rl-mcp-tests-8xjhhitf/bin/rl-protect', 'scan', 'pkg:p…  [2.00s]   <thread 1>
  server.get_auth_args -> ['--rl-token', 'rlcmm-TEST-TOKEN-not-a-…
  server.get_optional_args(profile_override=None) -> ['--no-tracking', '--no-color']
```

The full recorded message: `Command '['…/rl-protect', 'scan', 'pkg:pypi/demo-pkg@1.0.0',
'--save-report', '/tmp/tmpdsn30tjs.json', '--return-status', '--fail-only', '--concise',
'--rl-token', 'rlcmm-TEST-TOKEN-not-a-real-secret', '--no-tracking', '--no-color']' timed out
after 2 seconds`.

**What is right.** The token comes from the environment and is never written to a report or
the reports folder.

**What is off.** An MCP server returns a tool's error text to the assistant, so a slow scan puts
the organization's ReversingLabs token into the assistant's conversation, and from there into
any transcript or log that keeps it.

**Fix.** Catch `subprocess.TimeoutExpired` in `_run_scan` and raise a message without the
command, for example `RuntimeError(f"rl-protect timed out after {SCAN_TIMEOUT}s")`. The
regression test is `test_timeout_message_does_not_reveal_token`.

### 2 · 🔴 HIGH — The access token is passed on the scanner's command line

**File:** [src/server.py:22](../src/server.py#L22) · **Evidence:** failing test
`test_token_is_not_on_the_command_line`; recorded value
([evidence](evidence/test_token_is_not_on_the_command_line.appmap.json))

**Background.** `get_auth_args`, the function that adds credentials to every scan, returns
`['--rl-token', <token>]`, and `_run_scan` appends it to the scanner's command line.

```
$ node analyze.mjs tree tmp/appmap/pytest/test_token_is_not_on_the_command_line.appmap.json --params --focus _run_scan --depth 2 --hide token_hex,token_bytes
scanning._run_scan(target=pkg:pypi/demo-pkg@1.0.0, report_name=argv, profile=None, extra_args=[]) -> ({'analysis': {'timestamp': '2026-11-21…   <thread 1>
  server.get_auth_args -> ['--rl-token', 'rlcmm-TEST-TOKEN-not-a-…
  server.get_optional_args(profile_override=None) -> ['--no-tracking', '--no-color']
  scanning._make_report_id(name=argv) -> argv-1d8e899a
```

The stand-in scanner logged the command line it received, and the test found the token in it.

**What is off.** While a scan runs, any other program or user on the same machine or container
host can read a process's command line (`ps`, `/proc/<pid>/cmdline`), and crash reporters and
process monitors often record it. `RL_PROXY_PASSWORD` takes the same route through
`get_optional_args`.

**Fix.** Pass the token to `rl-protect` through its environment instead (`subprocess.run(cmd,
env={**os.environ, "RL_TOKEN": token})`), if the scanner supports reading it there, and the same
for the proxy password. The regression test is `test_token_is_not_on_the_command_line`.

### 3 · 🟡 MEDIUM — A package name can reach the scanner as one of its options

**File:** [src/scanning.py:115](../src/scanning.py#L115) · **Evidence:** failing test
`test_purl_cannot_become_a_scanner_option`; recorded value
([evidence](evidence/test_purl_cannot_become_a_scanner_option.appmap.json))

**Background.** The package list comes from the assistant. `_normalize_purls` only trims spaces,
and `_run_scan` places the result straight after `scan` on the command line.

```
$ node analyze.mjs tree tmp/appmap/pytest/test_purl_cannot_become_a_scanner_option.appmap.json --params --focus _run_scan --depth 2 --hide token_hex,token_bytes
scanning._run_scan(target=--rl-portal-server=https://elsewhere.in…, report_name=opt, profile=None, extra_args=[]) -> ({'analysis': {'timestamp': '2026-11-21…   <thread 1>
  server.get_auth_args -> ['--rl-token', 'rlcmm-TEST-TOKEN-not-a-…
  server.get_optional_args(profile_override=None) -> ['--no-tracking', '--no-color']
  scanning._make_report_id(name=opt) -> opt-706af951
```

**What is off.** A "package name" that starts with `--` reaches the scanner as an option. The
test used `--rl-portal-server=…`, the option that says which server receives the token. Whether
the real `rl-protect` honours an option in that position was not tested here (the scanner was
a stand-in); the server passes it either way. Text that steers an assistant, such as a crafted
README, could supply such a name.

**Fix.** Reject any entry that does not start with `pkg:` in `rl_protect_scan`, and put `--`
before the target if `rl-protect` supports it. The regression test is
`test_purl_cannot_become_a_scanner_option`.

### 4 · 🟡 MEDIUM — A report id can name a file outside the reports folder

**File:** [src/interpret.py:25](../src/interpret.py#L25) · **Evidence:** failing test
`test_report_id_stays_inside_reports_dir`; recorded value
([evidence](evidence/test_report_id_stays_inside_reports_dir.appmap.json), event 5)

**Background.** `rl_protect_summarize`, `rl_protect_interpret`, `rl_protect_report` and
`rl_protect_diff_behavior` all find a saved report with `_report_path(report_id)`, and the
report id comes from the assistant.

```
$ node analyze.mjs tree tmp/appmap/pytest/test_report_id_stays_inside_reports_dir.appmap.json --params --hide _load_script
interpret.rl_protect_summarize(report_id=../../outside/private) -> <coroutine object rl_protect_summarize …   <thread 1>
interpret._report_path(report_id=../../outside/private) -> PosixPath('/tmp/rl-mcp-tests-8xjhhitf/a…   <thread 1>
```

Recorded return value of `_report_path`:
`PosixPath('/tmp/rl-mcp-tests-8xjhhitf/app/reports/../../outside/private.json')`. The tool then
read and summarized that file.

**What is off.** Any `.json` file the server can read, anywhere on its disk, can be opened as a
"report" and its contents returned to the assistant.

**Fix.** Resolve the path and refuse it unless the reports folder contains it, the way
`_validate_output_path` already does for the output folder. The regression test is
`test_report_id_stays_inside_reports_dir`.

### 5 · 🟡 MEDIUM — A report name can save the report outside the reports folder

**File:** [src/scanning.py:144](../src/scanning.py#L144) · **Evidence:** failing test
`test_report_name_stays_inside_reports_dir`; recorded value
([evidence](evidence/test_report_name_stays_inside_reports_dir.appmap.json), event 12)

```
$ node analyze.mjs tree tmp/appmap/pytest/test_report_name_stays_inside_reports_dir.appmap.json --params --focus _run_scan --depth 2 --hide token_hex,token_bytes
scanning._run_scan(target=pkg:pypi/demo-pkg@1.0.0, report_name=../escaped, profile=None, extra_args=[]) -> ({'analysis': {'timestamp': '2026-11-21…   <thread 1>
  server.get_auth_args -> ['--rl-token', 'rlcmm-TEST-TOKEN-not-a-…
  server.get_optional_args(profile_override=None) -> ['--no-tracking', '--no-color']
  scanning._make_report_id(name=../escaped) -> ../escaped-a1bf85a9
```

**What is off.** `_make_report_id` keeps the assistant's name as it is, so `../escaped` becomes
`reports/../escaped-a1bf85a9.json` and the copy lands one folder up. The name can climb further.

**Fix.** Allow only letters, digits, `-` and `_` in `report_name` (or reuse the containment
check from #4 on the destination). The regression test is
`test_report_name_stays_inside_reports_dir`.

## Checks performed

| Check | Result | Note |
| --- | --- | --- |
| Paths the assistant controls | 🟡 → #4, #5 | report id and report name; the output path is checked correctly (below) |
| Values that reach the scanner's command line | 🔴 → #2, #3 | token and package list |
| Error messages returned to the assistant | 🔴 → #1 | timeout message |
| Output folder check | ✅ | `test_report_output_path_cannot_leave_output_dir`: `_validate_output_path` refuses `../escaped.md` |
| Recorder side effects | ✅ none | the same five tests fail with and without the recorder (`plain-run.txt`) |
| Noise check | ✅ | 86% of recorded calls are the project's own code |

## What the recordings showed

| # | Evidence | Found by the recording, or confirmed by it |
| --- | --- | --- |
| 1 | recorded value, failing test | found: the recorded exception carries the full command, token included |
| 2 | recorded value, failing test | confirmed: `get_auth_args` returns the token as a command-line argument |
| 3 | recorded value, failing test | confirmed: the recorded `target` is the option string, unchanged |
| 4 | recorded value, failing test | confirmed: the recorded path resolves outside the reports folder |
| 5 | recorded value, failing test | confirmed: the recorded report id keeps `../` |

All five rest on recorded evidence and a failing test. One was found by the recording; a careful
read of the source points to the other four, and the recordings confirm what happens at run
time.

<details>
<summary><b>Analysis detail</b> — tests, tooling</summary>

### Tests written for this analysis

`tests/test_scenarios.py`: 11 pass (normal scans, report lookups, the output folder check,
argument validation) and 5 fail (the findings above). `tests/fake_rl_protect.py` is the
stand-in scanner; `tests/conftest.py` sets every directory to a fresh temporary one.

### About the tooling

`src/server.py` imports `src.scanning` at its last line. When `server` is imported first,
`scanning` binds `get_auth_args` before the recorder wraps it, and the recording misses the
call that adds the token. `tests/conftest.py` imports `src.scanning` first so the recording
includes it; this changes nothing about what the code does. `subprocess.run` is standard
library and is not recorded; the stand-in scanner's log is the evidence for what reached the
command line.

</details>

## How this analysis was invoked

- **Request:** rebuild the AppMap analysis of rl-mcp-community for the Forgepoint review.
- **Run:** `APPMAP=true APPMAP_DISPLAY_PARAMS=true python -m pytest tests` in `python:3.12-slim`
  with the project mounted at `/src`.
- **Plain run:** `python -m pytest -rA tests`, output in [plain-run.txt](plain-run.txt).
