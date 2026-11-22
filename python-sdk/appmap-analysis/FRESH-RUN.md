# Fresh run compared with the rebuilt analysis — ReversingLabs Python SDK

**Branch:** `appmap-fresh-run`, started from the project's code (`da12206`) · **Date:** 2026-11-21

The rebuilt analysis (`appmap-analysis` branch) covered the A1000 client. This fresh run started
over from the project's code and drove the two clients that analysis did not: **TitaniumScale**
(upload a file, then poll for its result) and **SpectraAssureClient** (the Spectra Assure portal).
Four tests in `tests/test_fresh_run.py` run them against mock HTTP services on 127.0.0.1, recorded
with AppMap. No real appliance, account or service was used.

**Recording config.** `ReversingLabs` plus the fresh-run test module; outgoing HTTP is recorded
through `appmap.http` (`tests/conftest.py`). The private helpers involved
(`TitaniumScale.__validate_host`, `__get_results`, `__raise_on_error`) are recorded by default;
no config change was needed to follow either flow end to end.

## Result

| Test | Result | Relation to the rebuilt findings |
| --- | --- | --- |
| TitaniumScale upload and result on the same host | ✅ pass | — |
| Portal: submit a package, then read its status | ✅ pass | — |
| TitaniumScale token stays with the appliance | ❌ fail | **Same cause as #2** (token follows a link the server names), in a second client |
| Portal status request does not carry upload headers | ❌ fail | **New, low** |

## New since the rebuilt analysis

1. **🟡 TitaniumScale sends its token to whatever `task_url` the appliance returns.**
   `upload_sample_and_get_results` reads `task_url` from the upload reply and polls it with the
   client's `Authorization` header. Recorded: event 10, `POST 127.0.0.1:40789/api/tiscale/v1/upload`;
   event 24, `GET 127.0.0.1:35339/api/tiscale/v1/task/1` with `Authorization: Token
   test-token-not-a-real-secret`, a different host. This is the A1000 "next link" finding (#2)
   in a second client; the same fix applies (check that the URL's scheme, host and port match the
   appliance's before sending the token).
2. **🟢 The portal client keeps upload headers on later requests.** `submit_package` writes
   `Content-Type: application/octet-stream` and `Content-Disposition: attachment; filename=…` into
   the client's shared `self._headers`, so every later request carries them. Recorded: event 18,
   the status `GET`, sent with `Content-Type: application/octet-stream`; the mock service also saw
   `Content-Disposition: attachment; filename=pkg.zip`. A strict server may reject such a GET;
   build the upload headers in a copy instead.

The TitaniumScale and portal clients also send requests without a time limit, the same cause as
the rebuilt finding #3; no separate test was written for it.

## Summary

The fresh run confirmed that the token-follows-a-link pattern (#2) is not limited to the A1000
client, and found one low issue in the portal client. It found nothing that contradicts the
rebuilt findings.
