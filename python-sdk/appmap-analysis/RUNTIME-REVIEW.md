# Runtime review: ReversingLabs Python SDK (`python-sdk/`)

@dividedmind: for your review. Code tested: `da12206`, still upstream's latest on 25 Nov 2026.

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

| # | Finding | Runtime evidence | Found or confirmed | Without recorder | Rerun 25 Nov |
| --- | --- | --- | --- | --- | --- |
| 8 | Token sent to the host a next-page link (or TitaniumScale `task_url`) names | recorded request headers on a second host | found | yes | fails on main, passes on fix |
| R1 | Session requests have no time limit | recorded call, test times out | confirmed | yes | same |
| R2 | Password login has no time limit | hang | confirmed | yes | **test passes on main for the wrong reason** (see questions). I confirmed the hang separately: still waiting after 15 s |
| R3 | A failed later page returns a short list, no error | recorded return value | found | yes | fails on main, passes on fix |
| R4 | Aggregated call returns a list of pages | recorded return value | found | yes | same |
| R5 | Portal upload headers stay on later requests | recorded request headers | found (fresh run) | yes | same |

## 2. Coverage

This is a client library with no server of its own.

| Class | Technique | Status |
| --- | --- | --- |
| Secrets sent to the wrong host | IAST | **Found** (#8, two clients) |
| Redirects carrying the token | IAST | Not tested. `requests` drops `Authorization` on a cross-host redirect, so probably clean, but no test shows it |
| TLS verification | IAST | Not tested. Default is `verify=True`; whether every client passes it on is unchecked |
| Secrets in logs or errors | IAST | Not tested |
| Values placed in request paths (hashes, ids) | IAST | Not tested. Low risk: values come from the caller |
| Database, command, path injection | IAST, RASP | N/A |
| Authentication, authorization, CORS | DAST | N/A (client library) |
| Time limits and hangs | Reliability | **Found** (R1, R2). TitaniumScale and portal clients: same cause, no separate test |
| Silent partial results | Reliability | **Found** (R3) |
| Result shape | Reliability | **Found** (R4) |

## 3. Exploitability confidence

| # | Suggested severity | Confidence | Why |
| --- | --- | --- | --- |
| 8 | Medium | **Low** | The attacker must control what the appliance's reply says: a compromised appliance, or a misconfigured proxy. Someone who controls the appliance already has bigger options. The defect is clear, but the realistic attack is narrow |
| R1, R2 | not security | **Low** (as denial of service) | An appliance that stops answering hangs the caller forever. Annoying, rarely a deliberate attack |
| R3–R5 | not security | n/a | Correctness only |

## 4. Questions for you

1. **Fix `test_silent_appliance_does_not_hang_login` before we share it.** It passes `timeout=2`, which the published `A1000()` doesn't accept, so on main it fails at once instead of hanging, and the test passes. It should run without that argument and check for a hang.
2. Worth adding a test that `requests` really drops the token on a cross-host redirect, so we can say "clean" rather than "probably"?
3. Should the TitaniumScale and portal time limits get their own tests?
