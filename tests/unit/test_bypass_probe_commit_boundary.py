"""Pin `commit` boundary behaviour in `scripts/bypass_probe.py` (issue #179)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from scripts import bypass_probe


def init_repo(path: Path) -> Path:
    path.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=path, check=True)
    subprocess.run(["git", "config", "user.name", "test"], cwd=path, check=True)
    subprocess.run(["git", "config", "user.email", "test@localhost"], cwd=path, check=True)
    return path


def test_commit_stages_and_commits_a_new_file(tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")
    (repo / "index.js").write_text("module.exports = {};\n", encoding="utf-8")

    bypass_probe.commit(repo, "base: clean tree")

    tracked = subprocess.run(
        ["git", "-C", str(repo), "ls-files"], capture_output=True, text=True, check=True
    ).stdout.split()
    assert tracked == ["index.js"]
    message = subprocess.run(
        ["git", "-C", str(repo), "log", "-1", "--format=%s"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    assert message == "base: clean tree"


def test_commit_with_nothing_to_commit_raises(tmp_path: Path) -> None:
    repo = init_repo(tmp_path / "repo")

    with pytest.raises(subprocess.CalledProcessError):
        bypass_probe.commit(repo, "empty")
