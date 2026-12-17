"""Pin `install_script` boundary behaviour in `scripts/bypass_probe.py` (issue #178)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from scripts import bypass_probe


def init_repo(path: Path) -> Path:
    path.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=path, check=True)
    subprocess.run(["git", "config", "user.name", "test"], cwd=path, check=True)
    subprocess.run(["git", "config", "user.email", "test@localhost"], cwd=path, check=True)
    (path / "index.js").write_text("module.exports = {};\n", encoding="utf-8")
    bypass_probe.commit(path, "base")
    return path


def test_install_script_copies_and_commits_the_scanner(tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    script = tmp_path / "malware_scan.py"
    script.write_bytes(b"import sys\n")

    bypass_probe.install_script(repo, script)

    destination = repo / ".github" / "scripts" / "malware_scan.py"
    assert destination.read_bytes() == b"import sys\n"
    tracked = subprocess.run(
        ["git", "-C", str(repo), "ls-files"], capture_output=True, text=True, check=True
    ).stdout.split()
    assert ".github/scripts/malware_scan.py" in tracked
    log = subprocess.run(
        ["git", "-C", str(repo), "log", "-1", "--format=%s"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert log == "vendor: the scanner under test"


def test_install_script_overwrites_an_existing_copy(tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    destination = repo / ".github" / "scripts" / "malware_scan.py"
    destination.parent.mkdir(parents=True)
    destination.write_bytes(b"old\n")
    script = tmp_path / "malware_scan.py"
    script.write_bytes(b"new\n")

    bypass_probe.install_script(repo, script)

    assert destination.read_bytes() == b"new\n"
