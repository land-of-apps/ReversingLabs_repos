"""Fresh-run scenario tests: the tools and failure modes the appmap-analysis
branch did not drive (manifest scans, version comparison, interpret tasks, a
scanner that crashes or writes a broken report).

Same stand-in scanner (tests/fake_rl_protect.py), made-up package names and a
made-up token. Each test asserts what a caller should see; a failing test is a
finding candidate in appmap-analysis/FRESH-RUN.md.
"""
import json

import pytest

from src import interpret, scanning
from tests.conftest import FAKE_TOKEN


def _argvs(log):
    return [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []


# --- Paths that work --------------------------------------------------------

async def test_manifest_scan_returns_a_summary(tmp_path):
    manifest = tmp_path / "requirements.txt"
    manifest.write_text("demo-pkg==1.0.0\n")
    result = json.loads(await scanning.rl_protect_scan_manifest(str(manifest), report_name="manifest"))
    assert "report_id" in result and "summary" in result


async def test_diff_behavior_compares_two_versions():
    rid = json.loads(await scanning.rl_protect_scan(
        "pkg:npm/demo-lib@1.0.0,pkg:npm/demo-lib@2.0.0", report_name="two-versions"))["report_id"]
    diff = json.loads(await interpret.rl_protect_diff_behavior(package="demo-lib", report_id=rid))
    assert diff["recommendation_changed"] is False


async def test_interpret_vulnerabilities_for_one_package():
    rid = json.loads(await scanning.rl_protect_scan("pkg:pypi/demo-pkg@1.0.0", report_name="vulns"))["report_id"]
    result = json.loads(await interpret.rl_protect_interpret(rid, task="vulnerabilities", package="demo-pkg"))
    assert result.get("task", "vulnerabilities") == "vulnerabilities"


async def test_broken_report_is_reported_without_the_token(monkeypatch):
    monkeypatch.setenv("FAKE_RL_BADJSON", "1")
    with pytest.raises(ValueError) as err:
        await scanning.rl_protect_scan("pkg:pypi/demo-pkg@1.0.0", report_name="broken")
    assert FAKE_TOKEN not in str(err.value)


# --- Finding candidates -----------------------------------------------------

async def test_scanner_crash_message_does_not_reveal_token(monkeypatch):
    """When the scanner exits without a report, the error returned to the AI
    agent includes the scanner's stderr; it should not contain the token."""
    monkeypatch.setenv("FAKE_RL_CRASH", "1")
    with pytest.raises(Exception) as err:
        await scanning.rl_protect_scan("pkg:pypi/demo-pkg@1.0.0", report_name="crash")
    assert FAKE_TOKEN not in str(err.value)


async def test_manifest_path_cannot_become_a_scanner_option(argv_log):
    """A manifest path should reach the scanner as a path, never as an option."""
    try:
        await scanning.rl_protect_scan_manifest("--rl-portal-server=https://elsewhere.invalid", report_name="m-opt")
    except Exception:
        pass
    for argv in _argvs(argv_log):
        assert not any(a.startswith("--rl-portal-server=") for a in argv), argv


@pytest.mark.xfail(strict=True, reason="Not fixed on appmap-fix: whether manifests must live under /project is the maintainers' call (see FIXES.md)")
async def test_manifest_path_outside_the_project_mount_is_refused(argv_log):
    """The tool documents that manifests live under the /project mount; a path
    elsewhere in the container should be refused before the scanner runs."""
    try:
        await scanning.rl_protect_scan_manifest("/etc/hostname", report_name="m-outside")
    except Exception:
        pass
    assert not any("/etc/hostname" in argv for argv in _argvs(argv_log))


async def test_diff_behavior_report_ids_stay_inside_reports_dir(base_dir):
    """The two report ids of a version comparison come from the AI agent too."""
    outside = base_dir / "outside"
    outside.mkdir(exist_ok=True)
    (outside / "other.json").write_text(json.dumps({"analysis": {"report": {"packages": [], "errors": []}}}))
    with pytest.raises((ValueError, FileNotFoundError)):
        await interpret.rl_protect_diff_behavior(
            package="demo", old_report_id="../../outside/other", new_report_id="../../outside/other")
