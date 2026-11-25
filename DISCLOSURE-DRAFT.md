# Confidential security report: two ReversingLabs open-source projects

**To:** ReversingLabs security team
**From:** Elizabeth Lawler, Founder, AppMap (AppLand Inc.)
**Date:** DRAFT, 25 November 2026
**Status:** Private. Not shared with anyone outside AppLand except as noted below. Not published.

## What we are asking

We found security issues in two of your public open-source projects and would like to report them privately so you can fix them before anything is said in public. We will follow your disclosure policy. If you don't have one, we propose the common 90-day window, or sooner if you ship fixes sooner. We are offering a fix for every issue, with the tests that prove it, and you are free to use or ignore them.

## What we tested, and how

| Project | Version tested | Same as your latest public code? |
| --- | --- | --- |
| rl-mcp-community (Spectra Assure Community MCP server) | `f012807`, 22 Oct 2026 | Yes, checked 25 Nov 2026 |
| reversinglabs-sdk-py3 (Python SDK, A1000 / TitaniumScale / portal clients) | `da12206`, 11 Sep 2026 | Yes, checked 25 Nov 2026 |

- We ran your public code on our own computers only. The tests talk to small **mock** servers on our machine (a mock `rl-protect` scanner, a mock A1000 appliance) using made-up tokens. We never used a ReversingLabs account, a real appliance or any of your services, and touched no customer data.
- AppMap recorded each test run: every function call, its arguments and return values, and every web request. Each finding below rests on two things: **a test that fails on your current code and passes with the fix**, and **the recording** of what the code actually did.
- We re-ran every test on 25 November 2026 against your current public code. All of the findings below still reproduce.

## Summary

Severities are our suggestion; please judge them yourselves.

### rl-mcp-community

| # | Suggested severity | What could happen |
| --- | --- | --- |
| 1 | High | When a scan times out, the error message sent back to the AI assistant contains the organization's ReversingLabs access token |
| 2 | High | The access token is put on the scanner's command line, where other programs on the same machine can read it |
| 3 | Medium | A "package name" supplied by the AI assistant can reach the scanner as one of its own options, such as the option that says which server receives the token |
| 4 | Medium | A report id supplied by the AI assistant can open any `.json` file the server can read, and return its contents to the assistant |
| 5 | Medium | A report name supplied by the AI assistant can save a file outside the reports folder |
| 6 | Medium (depends on rl-protect) | If the scanner crashes and prints its command line, the crash message returned to the assistant carries the token |
| 7 | Low | The manifest tool accepts any file path on the machine, not only paths under `/project` as its description says |

### reversinglabs-sdk-py3

| # | Suggested severity | What could happen |
| --- | --- | --- |
| 8 | Medium | The A1000 client sends its login token to whatever server a "next page" link names, even another host. TitaniumScale does the same with the `task_url` it is given |

We also found reliability problems in the SDK that are not security issues. They are listed at the end, with their fixes.

## The findings

### 1 · High · A timeout error hands the access token to the AI assistant

**Where:** `src/scanning.py`, `_run_scan` (line 126)

**What an attacker would get.** The organization's ReversingLabs token. Anyone who can make a scan run slowly, for example by asking for a very large package, can get the token into the assistant's conversation. From there it can end up in chat transcripts, logs or anything else that stores the conversation. No account is needed beyond the ability to talk to the assistant.

**What happens.** The server builds the scanner's command line with `--rl-token <token>` (see #2). When the scan runs past its time limit, Python's `subprocess.TimeoutExpired` error spells out the whole command line, and the MCP server returns that error text to the assistant. The recording shows the exception text carrying the full token.

**How to reproduce.** Test `test_timeout_message_does_not_reveal_token` (mock scanner set to answer slowly).

**Why a static scan missed it.** Semgrep (rule packs `p/python`, `p/security-audit`, `p/secrets`) reported nothing. Bandit flagged line 126 only with its general "subprocess call, check the input" note (B603, low). The leak happens in the text of a standard-library error at run time, and the token comes from an environment variable, not from the source code. No rule follows "secret goes into a command line, the command line goes into an error, the error goes back to an AI".

**Suggested fix.** Catch `TimeoutExpired` in `_run_scan` and raise `rl-protect timed out after N seconds` without the command. Also replace the token and proxy password with `[redacted]` in any scanner output put into an error.

**Risk of the fix.** Low. The timeout message no longer shows the command, which helped debugging. The command is still in the server's debug log.

### 2 · High · The access token is on the scanner's command line

**Where:** `src/server.py`, `get_auth_args` (line 22). The proxy password takes the same route through `get_optional_args`.

**What an attacker would get.** The token, if they can run any program on the same machine or container host while a scan runs. A process's command line is readable through `ps` and `/proc/<pid>/cmdline`, and crash reporters and process monitors often record it.

**What happens.** `get_auth_args` returns `['--rl-token', <token>]` and it is added to every scan. The recording shows the value returned, and the mock scanner logged the command line it received, token included.

**How to reproduce.** Test `test_token_is_not_on_the_command_line`.

**Why a static scan missed it.** Same Bandit B603 general note as #1; Semgrep reported nothing. Building a list that holds a secret is ordinary code. Telling that this list is a command line, and that the value is a secret, needs the path from `get_auth_args` to `subprocess.run`, which the recording shows directly.

**Suggested fix.** `rl-protect` 1.3.0's help text says it reads the token only from its command line or from a saved connection. Our fix uses the saved connection: when `RL_CONNECTION_ID` is set, scans pass `--connection-id` and no token, and the token is saved once with `rl-protect server connect`. Setups that only set `RL_TOKEN` keep working as before. A complete fix would be for `rl-protect` to also read the token from an environment variable, which is your call.

**Risk of the fix.** It only protects deployments that switch to the saved connection. Document that setup in the README and Docker instructions.

### 3 · Medium · A package name can become a scanner option

**Where:** `src/scanning.py`, `_normalize_purls` and `_run_scan` (line 115)

**What an attacker would get.** Possibly the token, sent to a server they choose. Text that steers the assistant, such as a crafted README in a project the assistant is asked to check, can make it pass a "package name" like `--rl-portal-server=https://elsewhere.example`. That is the option that says which server receives the token.

**What happens.** The package list is only trimmed for spaces and is placed straight after `scan` on the command line. The recording shows the option string arriving at the scanner unchanged. **We did not test whether the real `rl-protect` honors an option in that position**, because the scanner was a mock. The server passes it either way.

**How to reproduce.** Test `test_purl_cannot_become_a_scanner_option`; for manifests, `test_manifest_path_cannot_become_a_scanner_option`.

**Why a static scan missed it.** Bandit's general B603 note only. The code calls the scanner without a shell, so command-injection rules don't apply. This is argument injection, and whether it matters depends on what the scanner does with the argument, which source rules can't know.

**Suggested fix.** Refuse any entry that does not start with `pkg:`, and refuse a manifest path that starts with `-`.

**Risk of the fix.** Low. An assistant that sent names without `pkg:` now gets an error that says what is expected. The tool's description already asks for package URLs.

### 4 · Medium · A report id can open any `.json` file on the server

**Where:** `src/interpret.py`, `_report_path` (line 25). Used by `rl_protect_summarize`, `rl_protect_interpret`, `rl_protect_report` and `rl_protect_diff_behavior`.

**What an attacker would get.** The contents of any `.json` file the server can read, such as configuration or credential files, returned to the assistant. They would need to steer the assistant into using a report id like `../../outside/private`.

**What happens.** The recording shows `_report_path` returning a path outside the reports folder, and the tool reading and summarizing that file.

**How to reproduce.** Tests `test_report_id_stays_inside_reports_dir` and `test_diff_behavior_report_ids_stay_inside_reports_dir`.

**Why a static scan missed it.** Neither tool reported it. The report id arrives as an argument to an MCP tool function. Scanners treat function arguments as trusted unless a rule says that framework's inputs come from outside, and there are no such rules for MCP tools yet. Your own output-folder check (`_validate_output_path`) is correct, which also makes the gap easy to miss in review.

**Suggested fix.** Resolve the path and refuse it unless it is inside the reports folder, the same check `_validate_output_path` already does.

**Risk of the fix.** Very low. Valid report ids are inside the folder.

### 5 · Medium · A report name can save a file outside the reports folder

**Where:** `src/scanning.py`, `_make_report_id` keeps the name as given, and the report is saved with it at line 144

**What an attacker would get.** A file written wherever the server can write, under a name they partly choose. The contents are a scan report.

**What happens.** The name `../escaped` becomes `reports/../escaped-a1bf85a9.json` (recorded value), one folder up, and it can climb further.

**How to reproduce.** Test `test_report_name_stays_inside_reports_dir`.

**Why a static scan missed it.** Neither tool reported it, for the same reason as #4.

**Suggested fix.** Allow only letters, digits, `-` and `_` in `report_name`, checked before the scan runs.

**Risk of the fix.** Low to medium. A name with spaces or dots that worked before is now refused. The error lists the allowed characters.

### 6 · Medium (depends on rl-protect) · A crash message can carry the token

**Where:** `src/scanning.py`, `_run_scan`

When the scanner exits without a report, the server's error includes the scanner's full error output, and that error goes back to the assistant. Our mock scanner prints its command line when it crashes. **We did not test whether the real `rl-protect` does.** The fix for #2 closes this too, and the redaction in the fix for #1 is cheap insurance.

**How to reproduce.** Test `test_scanner_crash_message_does_not_reveal_token`.

### 7 · Low · The manifest tool accepts any path

**Where:** `rl_protect_scan_manifest`

The tool's description says manifests live under the `/project` mount, but `/etc/hostname` is passed straight to the scanner (recorded). It's low risk because the scanner reports package data, not the file itself. We did not change this, because where manifests may live is your decision. The test is marked "expected to fail": `test_manifest_path_outside_the_project_mount_is_refused`.

### 8 · Medium · The SDK sends its login token to whatever server a link names

**Where:** `ReversingLabs/SDK/a1000.py` (next-page links in the paged calls) and `ReversingLabs/SDK/tiscale.py` `get_results` (`task_url`)

**What an attacker would get.** The A1000 or TitaniumScale login token. They would need to control what a "next page" link or `task_url` says. That could be a misconfigured proxy, a compromised appliance, or a field filled from data someone else controls. Browsers and most HTTP clients drop the login header when a redirect changes host. This code follows the link itself, so that protection doesn't apply.

**What happens.** The client takes the `next` URL from the appliance's reply and requests it with the `Authorization: Token …` header, whatever its host. The recording shows the request going to a different host and port, token attached (TitaniumScale: upload to one host, then a poll with the token to another).

**How to reproduce.** Tests `test_token_stays_with_the_appliance` and `test_tiscale_token_stays_with_the_appliance`.

**Why a static scan missed it.** Neither tool reported it. The URL comes from the appliance's own JSON reply, and scanners treat replies from the service you are calling as trusted. The problem only shows when a reply names a different host, which is a run-time fact.

**Suggested fix.** Follow a link only when its scheme, host and port match the client's configured host (`helper.is_same_origin` in our fix). Refuse a `task_url` on another server.

**Risk of the fix.** Low. An appliance behind a proxy that rewrites links to another host name would now get an error that names the link. The caller can create the client with the host the links use.

## Other problems found in the SDK (not security)

| Problem | Suggested fix | Risk of the fix |
| --- | --- | --- |
| A request to an appliance that stops answering waits forever. Session requests have no time limit | `A1000(timeout=60)`, used by every request | A request slower than 60 s now times out. The setting can be raised or set to `None` |
| Logging in with a username and password waits forever if the appliance stops answering (line 2491) | The login request uses the same time limit | Same as above |
| When a later page fails, `get_yara_repositories_aggregated` returns a shorter list and no error | Check every page for errors | A caller that relied on partial results now gets the SDK's usual error |
| The aggregated call returns one list per page, so `max_results` counts pages, not repositories | `extend` instead of `append` | Medium, if anyone depends on the old shape. Matches the docstring |
| The portal client keeps upload headers on later requests | Build upload headers in a copy | Very low |

## What we did not test

The real `rl-protect` scanner, a real A1000 or TitaniumScale appliance, your hosted services, and the parts of the SDK without a scenario test (most of `ticloud.py`, `fie.py`). Passing tests do not mean the projects are secure, only that these findings are closed.

## What we can send you

- The test files, the fixes as one patch per finding, and the AppMap recordings before and after each fix.
- A short video per project that shows each problem, the code change and the fixed behavior.

All of it sits in a private repository that only AppLand can see. We can give your security team access, or send it as a file, whichever you prefer.

Elizabeth Lawler
Founder, AppMap · elizabeth@appmap.io
