"""Scenario tests for the MCP tools, written for the AppMap runtime analysis.

The server runs against tests/fake_rl_protect.py, never the real scanner, and
uses made-up package names and a made-up token. Each test asserts the behavior
a caller should see. Five fail on this revision on purpose: each failure is a
finding in appmap-analysis/REPORT.md.
"""
import json

import pytest

from src import interpret, scanning
from tests.conftest import FAKE_TOKEN

PURL = "pkg:pypi/demo-pkg@1.0.0"


def _logged_argv(log):
    if not log.exists():
        return []
    return [json.loads(line) for line in log.read_text().splitlines() if line.strip()]


# --- What works -------------------------------------------------------------

async def test_scan_returns_one_row_per_package():
    result = json.loads(await scanning.rl_protect_scan(f"{PURL}, pkg:npm/demo-lib@2.0.0", report_name="two"))
    assert result["summary"] == {"reject": 0, "warn": 0, "pass": 2, "total": 2}
    assert [p["purl"] for p in result["packages"]] == [PURL, "pkg:npm/demo-lib@2.0.0"]


async def test_scan_saves_report_in_reports_dir(base_dir):
    result = json.loads(await scanning.rl_protect_scan(PURL, report_name="saved"))
    assert (base_dir / "app" / "reports" / f"{result['report_id']}.json").exists()


async def test_summarize_reads_saved_report():
    report_id = json.loads(await scanning.rl_protect_scan(PURL, report_name="summ"))["report_id"]
    summary = json.loads(await interpret.rl_protect_summarize(report_id))
    assert summary["summary"]["total"] == 1
    assert summary["packages"] == []  # the only package passed


async def test_missing_report_id_is_reported():
    with pytest.raises(FileNotFoundError):
        await interpret.rl_protect_summarize("never-scanned")


async def test_interpret_rejects_unknown_task():
    report_id = json.loads(await scanning.rl_protect_scan(PURL, report_name="interp"))["report_id"]
    with pytest.raises(ValueError):
        await interpret.rl_protect_interpret(report_id, task="everything")


def test_normalize_purls_strips_spaces():
    assert scanning._normalize_purls(" pkg:a , pkg:b ") == "pkg:a,pkg:b"


def test_target_args_need_target_python():
    with pytest.raises(ValueError):
        scanning._target_args(target_os="linux", target_arch="x86_64")


def test_target_os_and_arch_go_together():
    with pytest.raises(ValueError):
        scanning._target_args(target_python="3.12", target_os="linux")


async def test_report_writes_inside_output_dir(base_dir):
    report_id = json.loads(await scanning.rl_protect_scan(PURL, report_name="md"))["report_id"]
    written = await interpret.rl_protect_report(report_id, output_path="report.md")
    assert written == str((base_dir / "output" / "report.md").resolve())


async def test_report_output_path_cannot_leave_output_dir(base_dir):
    report_id = json.loads(await scanning.rl_protect_scan(PURL, report_name="md2"))["report_id"]
    with pytest.raises(ValueError):
        await interpret.rl_protect_report(report_id, output_path="../escaped.md")
    assert not (base_dir / "escaped.md").exists()


async def test_scan_without_token_is_refused(monkeypatch):
    monkeypatch.delenv("RL_TOKEN")
    with pytest.raises(ValueError):
        await scanning.rl_protect_scan(PURL, report_name="no-token")


# --- Findings: these fail on this revision ----------------------------------

async def test_report_id_stays_inside_reports_dir(base_dir):
    """Finding 1. A report_id comes from the AI agent; it should only name a
    report in the reports folder, not a file elsewhere."""
    outside = base_dir / "outside"
    outside.mkdir(exist_ok=True)
    (outside / "private.json").write_text(json.dumps(
        {"analysis": {"report": {"packages": [], "errors": []}}}))
    with pytest.raises((ValueError, FileNotFoundError)):
        await interpret.rl_protect_summarize("../../outside/private")


async def test_report_name_stays_inside_reports_dir(base_dir):
    """Finding 2. A report_name comes from the AI agent; the saved report
    should land in the reports folder whatever the name says."""
    try:
        await scanning.rl_protect_scan(PURL, report_name="../escaped")
    except ValueError:
        pass  # refusing the name is a correct answer too
    assert not list((base_dir / "app").glob("escaped-*.json")), "report saved outside the reports folder"


async def test_purl_cannot_become_a_scanner_option(argv_log):
    """Finding 3. A package name should reach the scanner as a package name,
    never as one of its options."""
    try:
        await scanning.rl_protect_scan("--rl-portal-server=https://elsewhere.invalid", report_name="opt")
    except Exception:
        pass
    for argv in _logged_argv(argv_log):
        assert not any(a.startswith("--rl-portal-server=") for a in argv), argv


async def test_token_is_not_on_the_command_line(argv_log, monkeypatch):
    """Finding 4. Any program on the machine can read another process's
    command line, so the access token should not be on it.

    rl-protect reads a token only from its command line or from a connection
    saved with `rl-protect server connect`. The fix uses a saved connection
    (RL_CONNECTION_ID); this test runs with one configured."""
    monkeypatch.setenv("RL_CONNECTION_ID", "rl-mcp")
    await scanning.rl_protect_scan(PURL, report_name="argv")
    argvs = _logged_argv(argv_log)
    assert argvs, "the fake scanner was not called"
    for argv in argvs:
        assert FAKE_TOKEN not in argv


async def test_scan_with_only_a_token_still_runs(argv_log):
    """Without a saved connection, the token from RL_TOKEN is still accepted."""
    await scanning.rl_protect_scan(PURL, report_name="token-only")
    assert any("--rl-token" in argv for argv in _logged_argv(argv_log))


async def test_timeout_message_does_not_reveal_token(monkeypatch):
    """Finding 5. When a scan times out, the error goes back to the AI agent;
    it should not contain the access token."""
    monkeypatch.setenv("FAKE_RL_SLEEP", "5")
    with pytest.raises(Exception) as err:
        await scanning.rl_protect_scan(PURL, report_name="slow")
    assert FAKE_TOKEN not in str(err.value)
