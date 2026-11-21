"""Test setup for the scenario tests.

src.server reads its settings from the environment when it is imported, so the
environment is set here, before any test imports src. Every directory is a
fresh temporary one, and the scanner is the fake in tests/fake_rl_protect.py.
"""
import os
import stat
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BASE = Path(tempfile.mkdtemp(prefix="rl-mcp-tests-"))

FAKE_TOKEN = "rlcmm-TEST-TOKEN-not-a-real-secret"

os.environ["RL_TOKEN"] = FAKE_TOKEN
os.environ["RL_REPORTS_DIR"] = str(BASE / "app" / "reports")
os.environ["RL_OUTPUT_DIR"] = str(BASE / "output")
os.environ["RL_SCRIPTS_DIR"] = str(ROOT / "scripts")
os.environ["RL_SCAN_TIMEOUT"] = "2"

_fake = BASE / "bin" / "rl-protect"
_fake.parent.mkdir(parents=True)
_fake.write_text(f"#!/bin/sh\nexec {sys.executable} {ROOT / 'tests' / 'fake_rl_protect.py'} \"$@\"\n")
_fake.chmod(_fake.stat().st_mode | stat.S_IEXEC)
os.environ["RL_PROTECT_BIN"] = str(_fake)

for d in ("RL_REPORTS_DIR", "RL_OUTPUT_DIR"):
    Path(os.environ[d]).mkdir(parents=True, exist_ok=True)


@pytest.fixture
def base_dir() -> Path:
    return BASE


@pytest.fixture
def argv_log(tmp_path, monkeypatch) -> Path:
    log = tmp_path / "argv.jsonl"
    monkeypatch.setenv("FAKE_RL_ARGV_LOG", str(log))
    return log


# Import order, for the AppMap recording. src/server.py imports src.scanning
# at its last line, so when server is imported first, scanning binds
# get_auth_args/get_optional_args before the recorder has wrapped them, and the
# recording misses the calls that add the token to the command line. Importing
# scanning first lets server finish loading before scanning binds its names.
# It changes nothing about what the code does.
import src.scanning  # noqa: E402, F401
