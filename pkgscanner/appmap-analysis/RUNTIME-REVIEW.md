# Runtime review: ReversingLabs rl-mcp-community (`pkgscanner/`)

@dividedmind: for your review. Code tested: `f012807`, still upstream's latest on 25 Nov 2026.

## How to read this review

**Rafał: please review this before anything goes to the company.** Each report has four sections:

1. **Runtime check.** Was each finding found or confirmed by running the code? And would it still show with the AppMap recorder switched off?
2. **Coverage.** The defect classes that runtime tools look for, and whether this analysis covered each one:
   - **IAST** (inside the app while tests run)
   - **RASP** (inside the app in production, blocking attacks)
   - **DAST** (from outside, over HTTP)
   - runtime reliability
3. **Exploitability confidence** for each issue.
4. **Questions for you.** These include the untested candidates.

**Coverage key:** **Found** = a finding came out of this class. **Clean** = a passing scenario test covers it. **Not tested** = applies to this project but was not tried (a gap). **N/A** = doesn't apply to this kind of project.

**Exploitability confidence** is how sure we are that an attacker could use the defect in a real deployment. It is separate from whether the defect is real: every finding listed here was reproduced on 25 Nov 2026.
- **High:** default setup, a clear attacker path, and the behavior doesn't depend on our mocks.
- **Medium:** real, but needs a precondition we did not verify, such as attacker position, a non-default mode or how the real tool behaves.
- **Low:** depends on behavior our mock invented, or on an attacker who would already have bigger options.

The draft disclosure for the company is at the repo root: `DISCLOSURE-DRAFT.md` (one report covers both ReversingLabs projects). Nothing has been sent.


## 1. Runtime check

| # | Finding | Runtime evidence | Found by recording, or confirmed by it? | Reproduces without the recorder? | Rerun 25 Nov |
| --- | --- | --- | --- | --- | --- |
| 1 | Timeout error carries the token | recorded exception text | **found** | yes (`plain-run.txt`) | fails on main, passes on fix |
| 2 | Token on the scanner's command line | recorded return value of `get_auth_args`, plus the mock's argv log | confirmed | yes | same |
| 3 | Package name becomes a scanner option | recorded `target` argument | confirmed | yes | same |
| 4 | Report id reads any `.json` | recorded return value of `_report_path` | confirmed | yes | same |
| 5 | Report name writes outside the folder | recorded report id | confirmed | yes | same |
| 6 | Crash message can carry the token | recorded exception | found (fresh run) | yes | same |
| 7 | Manifest tool accepts any path | recorded call | found (fresh run) | yes | expected-fail (left to maintainers) |

Every finding rests on a recorded value and a failing test. The report itself says that for #2–#5 a careful read of the source points to the problem, and the recording confirms what happens at run time. So these four are runtime-*confirmed*, not runtime-*discovered*.

## 2. Coverage

This is a stdio MCP server wrapping a command-line scanner, with no HTTP listener of its own.

| Class | Technique | Status |
| --- | --- | --- |
| Command / argument injection | IAST, RASP | **Found** (#3, manifest variant) |
| Path traversal, read and write | IAST, RASP | **Found** (#4, #5, #7). Output folder: **Clean** |
| Secrets in errors, command lines, logs | IAST | **Found** (#1, #2, #6). Debug log: **Not tested** (see questions) |
| Requests to attacker-chosen hosts (SSRF) | IAST | N/A here: the scanner makes the network calls, not the server. #3 is the only route |
| Database injection | IAST, RASP | N/A |
| Unsafe deserialization | IAST, RASP | Not tested. Low relevance: reports are parsed with `json` |
| Authentication, authorization, CORS, headers | DAST | N/A (stdio, no HTTP) |
| Time limits and hangs | Reliability | **Clean**: a timeout exists. #1 is about its message |
| Bad scanner output | Reliability | Mock switch `FAKE_RL_BADJSON` exists. Confirm it has a passing test |
| Very large inputs (package list, manifest) | Reliability, DoS | Not tested |

## 3. Exploitability confidence

| # | Suggested severity | Confidence | Why |
| --- | --- | --- | --- |
| 1 | High | **Medium** | The leak is certain in the default setup, and it is Python's own `TimeoutExpired` text, not mock behavior. Turning it into theft needs access to the assistant's conversation or its logs, or prompt injection that also gets the text out |
| 2 | High | **Medium** | Certain in a token-only setup (`RL_TOKEN`). Needs a foothold on the same host or container host. ReversingLabs may call it Medium |
| 3 | Medium | **Low** | Needs prompt injection, **and** the real `rl-protect` honoring an option in that position, which we did not test |
| 4 | Medium | **Medium** | Default setup, but needs prompt injection to choose the id. Reads `.json` files only |
| 5 | Medium | **Low** | The file contents are a scan report the attacker doesn't control |
| 6 | Medium | **Low** | Depends on `rl-protect` printing its command line on a crash. Our mock invented that |
| 7 | Low | **Low** | The scanner reports package data, not the file |

## 4. Questions for you

1. **Our fix logs scanner output unredacted at debug level** (`scanning.py` lines 163–164). Is that acceptable, or should `redact_secrets` apply there too?
2. Can we run one real `rl-protect` (free community tier) to settle #3 and #6? That would move them out of "Low".
3. Is it worth a test for very large package lists or manifests?
