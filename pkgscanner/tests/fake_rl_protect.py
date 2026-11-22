#!/usr/bin/env python3
"""A stand-in for the rl-protect command line scanner, for tests.

The real scanner needs a ReversingLabs account and network access. This fake
accepts the same arguments the server passes, writes a small report in the
shape the server reads, and records the command line it was given so tests can
check what reached the scanner.

Switches (environment variables):
  FAKE_RL_ARGV_LOG  file to append the received argv to, one JSON list per line
  FAKE_RL_SLEEP     seconds to wait before answering (to trigger the timeout)
  FAKE_RL_CRASH     exit 1 without a report, echoing the command line to stderr
  FAKE_RL_BADJSON   write a report that is not valid JSON
"""
import json
import os
import sys
import time


def main(argv: list[str]) -> int:
    log = os.environ.get("FAKE_RL_ARGV_LOG")
    if log:
        with open(log, "a", encoding="utf-8") as f:
            f.write(json.dumps(argv) + "\n")

    delay = float(os.environ.get("FAKE_RL_SLEEP", "0") or 0)
    if delay:
        time.sleep(delay)

    if os.environ.get("FAKE_RL_CRASH"):
        print("rl-protect: fatal error while running: " + " ".join(argv), file=sys.stderr)
        return 1

    if "--save-report" not in argv:
        print("missing --save-report", file=sys.stderr)
        return 2
    report_path = argv[argv.index("--save-report") + 1]
    target = argv[2] if len(argv) > 2 else ""

    packages = []
    for purl in [p for p in target.split(",") if p.startswith("pkg:")]:
        packages.append({
            "purl": purl,
            "analysis": {
                "recommendation": "APPROVE",
                "assessment": {k: {"status": "pass", "label": "No issues"} for k in (
                    "secrets", "licenses", "vulnerabilities", "hardening",
                    "tampering", "malware", "repository")},
            },
        })

    report = {
        "analysis": {
            "timestamp": "2026-11-21T00:00:00Z",
            "duration": "0s",
            "profile": {"name": "baseline"},
            "report": {"packages": packages, "errors": []},
        }
    }
    with open(report_path, "w", encoding="utf-8") as f:
        if os.environ.get("FAKE_RL_BADJSON"):
            f.write('{"analysis": {"report": ')
        else:
            json.dump(report, f)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
