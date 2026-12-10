"""Tests of `conventions.checks.changes`, the rounds check of change documents: which
commits count as reviews, and the problems that it finds on a branch of a temporary
repository with an ``origin`` remote."""

import subprocess
from pathlib import Path

import pytest
from conventions.checks import changes
from conventions.config import Config


DOCUMENT = Path("docs/changes/2026-01-01-example.md")
JOON = ("Joon", "joon@example.org")
CLAUDE = ("Claude", changes.CLAUDE_EMAIL)
TRAILER = f"Co-Authored-By: Claude <{changes.CLAUDE_EMAIL}>"


@pytest.fixture(autouse=True)
def isolated_git(monkeypatch: pytest.MonkeyPatch) -> None:
    """Hide the global and system git configuration, so that no identity or signing
    setting of the machine reaches the temporary repositories."""
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for name in ("NAME", "EMAIL"):
        monkeypatch.delenv(f"GIT_AUTHOR_{name}", raising=False)
        monkeypatch.delenv(f"GIT_COMMITTER_{name}", raising=False)


def _document(*rows: str) -> str:
    """A change document whose *Review notes* hold one round with `rows`."""
    head = "## Review notes\n\n### Round 1: from `0000000`\n\n"
    table = "| Change | Thoughts | Modifications |\n|---|---|---|\n"
    return head + table + "".join(f"{row}\n" for row in rows)


def _commit(text: str, author: tuple[str, str], message: str) -> str:
    """Commit `text` as the document under `author`, and return the commit's hash."""
    DOCUMENT.parent.mkdir(parents=True, exist_ok=True)
    DOCUMENT.write_text(text, encoding="utf-8")
    name, email = author
    identity = ["-c", f"user.name={name}", "-c", f"user.email={email}"]
    subprocess.run(["git", "add", "."], check=True)
    subprocess.run(
        ["git", *identity, "commit", "--quiet", "--no-verify", "-m", message],
        check=True,
    )
    shown = subprocess.run(
        ["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    )
    return shown.stdout.strip()


def test_review_commits_are_those_claude_did_not_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A commit that adds rows is a review only when neither its author nor a
    ``Co-Authored-By`` trailer is Claude; a filled *Thoughts* cell by Joon is one."""
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "--quiet"], check=True)
    one = "| `a.py` — new. | | |"
    two = "| `b.py` — new. | | |"
    three = "| `c.py` — new. | | |"
    base = _commit(_document(), JOON, "Base")
    _commit(_document(one), CLAUDE, "Rows by Claude as author")
    _commit(_document(one, two), JOON, f"Rows by Claude under a trailer\n\n{TRAILER}")
    rows_by_joon = _commit(_document(one, two, three), JOON, "Rows by Joon")
    reviewed = "| `a.py` — new. | Fine. | |"
    review = _commit(_document(reviewed, two, three), JOON, "Review")
    _commit(_document(reviewed, two, three) + "\nA note.\n", JOON, "Text elsewhere")

    assert changes.review_commits(base, DOCUMENT) == [rows_by_joon, review]


# ------------------------------------------------- a branch with an `origin` remote --


def _git(*arguments: str) -> str:
    """The standard output of one git command in the working directory, which must
    succeed; a commit is Claude's, so that it reviews nothing."""
    identity = ["-c", "user.name=Claude", "-c", f"user.email={changes.CLAUDE_EMAIL}"]
    shown = subprocess.run(
        ["git", *identity, *arguments], check=True, capture_output=True, text=True
    )
    return shown.stdout.strip()


def _write(files: dict[str, str]) -> None:
    """Write each file of `files`, a map from path to text, under the working
    directory."""
    for name, text in files.items():
        Path(name).parent.mkdir(parents=True, exist_ok=True)
        Path(name).write_text(text, encoding="utf-8")


def _commit_files(files: dict[str, str], message: str) -> str:
    """Write and commit `files` as Claude, and return the commit's hash."""
    _write(files)
    _git("add", ".")
    _git("commit", "--quiet", "--no-verify", "-m", message)
    return _git("rev-parse", "HEAD")


def _repository(tmp_path: Path, base: str, monkeypatch: pytest.MonkeyPatch) -> Config:
    """A repository under `tmp_path` whose branch `base` holds one commit, pushed to a
    bare ``origin``; the working directory becomes the repository, and the `Config`
    names `base` as its base branch."""
    origin, root = tmp_path / "origin.git", tmp_path / "repository"
    subprocess.run(["git", "init", "--quiet", "--bare", str(origin)], check=True)
    subprocess.run(["git", "init", "--quiet", "-b", base, str(root)], check=True)
    monkeypatch.chdir(root)
    _commit_files({"README.md": "# Example\n"}, "Initial commit")
    _git("remote", "add", "origin", str(origin))
    _git("push", "--quiet", "origin", base)
    return Config(root=root, package="example", base=base)


def _change_document(start: str, *paths: str, status: str = "open") -> str:
    """A change document with one open round from `start` and one row per path of
    `paths`."""
    rows = "".join(f"| `{path}` — new. | | |\n" for path in paths)
    return (
        f"---\ntype: change\nstatus: {status}\n---\n\n# Example\n\n"
        "## Review notes\n\n"
        f"### Round 1: from `{start[:7]}`\n\n"
        "| Change | Thoughts | Modifications |\n|---|---|---|\n" + rows
    )


def _run(config: Config, capsys: pytest.CaptureFixture[str]) -> tuple[int, list[str]]:
    """The exit code and the printed lines of the check on every change document."""
    code = changes.main(config, [])
    return code, capsys.readouterr().out.splitlines()


def test_a_changed_file_without_a_row_is_flagged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A file that the branch changes and that no row of the round names fails."""
    config = _repository(tmp_path, "master", monkeypatch)
    start = _git("rev-parse", "HEAD")
    _git("checkout", "--quiet", "-b", "feature")
    document = _change_document(start, str(DOCUMENT))
    _commit_files({str(DOCUMENT): document, "a.py": "x = 1\n"}, "Add a.py")

    assert _run(config, capsys) == (
        1,
        [
            f"{DOCUMENT}: `a.py` is changed in round 1 but has no row there",
            "1 problem(s)",
        ],
    )


def test_a_row_that_covers_no_changed_file_is_flagged(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A row whose path the round does not change fails, at the row's line."""
    config = _repository(tmp_path, "master", monkeypatch)
    start = _git("rev-parse", "HEAD")
    _git("checkout", "--quiet", "-b", "feature")
    document = _change_document(start, str(DOCUMENT), "a.py", "b.py")
    _commit_files({str(DOCUMENT): document, "a.py": "x = 1\n"}, "Add a.py")
    line = document.splitlines().index("| `b.py` — new. | | |") + 1

    assert _run(config, capsys) == (
        1,
        [
            f"{DOCUMENT}:{line}: `b.py` covers no file changed in round 1",
            "1 problem(s)",
        ],
    )


def test_a_base_field_starts_round_one_from_that_branch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A document whose frontmatter names ``base: parent`` starts round 1 from the
    merge base with ``origin/parent``, so the files of ``parent`` need no row."""
    config = _repository(tmp_path, "master", monkeypatch)
    _git("checkout", "--quiet", "-b", "parent")
    parent = _commit_files({"p.py": "p = 1\n"}, "Add p.py")
    _git("push", "--quiet", "origin", "parent")
    _git("checkout", "--quiet", "-b", "feature")
    document = _change_document(parent, str(DOCUMENT), "a.py").replace(
        "status: open\n", "status: open\nbase: parent\n"
    )
    _commit_files({str(DOCUMENT): document, "a.py": "x = 1\n"}, "Add a.py")

    assert _run(config, capsys) == (0, ["0 problem(s)"])


def test_the_configured_base_replaces_master(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """With ``base = "main"`` the check reads ``origin/main``: on that branch it finds
    no branch under review, and the default ``master`` is absent there."""
    config = _repository(tmp_path, "main", monkeypatch)

    assert _run(config, capsys) == (
        0,
        ["`HEAD` is on `origin/main`: no branch under review"],
    )
    default = Config(root=config.root, package=config.package)
    assert _run(default, capsys) == (
        1,
        [
            "`origin/master` is absent, so the merge base is unknown: "
            "run `git fetch origin master` and check again"
        ],
    )


def test_a_merged_document_is_skipped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A document with ``status: merged`` is not checked, though its round names
    neither the merge base nor the changed files."""
    config = _repository(tmp_path, "master", monkeypatch)
    _git("checkout", "--quiet", "-b", "feature")
    document = _change_document("abcdef0", "elsewhere.py", status="merged")
    _commit_files({str(DOCUMENT): document, "a.py": "x = 1\n"}, "Add a.py")

    assert _run(config, capsys) == (0, ["0 problem(s)"])
