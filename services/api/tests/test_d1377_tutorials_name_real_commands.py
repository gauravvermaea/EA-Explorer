"""D1377 (owner, 31 Dec 2026, 14:39: "Add new tutorial ... to get versed with day to day operations using command line",
"Add new turtoail for day to day things using jenkins", "also where possible test the tutorials"): every eax command a
lesson tells the reader to type is a real command, with options it really takes (eaxcli/help.txt, the one source of
the commands); every Jenkins pipeline, folder and field S-10 names is one Jenkins really has (eaxcli/jenkins.py, from
which the pipelines are written). A lesson that names a command or a pipeline the way it is not called sends the
reader nowhere, as D1148 is for the screens."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from eaxcli import help as H
from eaxcli import jenkins as J

REPO = Path(__file__).resolve().parents[3]
TUT = REPO.parent / "EA-Explorer-Tutorials"
LESSONS = TUT / "lessons"
pytestmark = pytest.mark.skipif(not (TUT / "catalogue.json").is_file(), reason="the tutorials repository is not beside this one")

DOC = H.parse(H.SOURCE.read_text(encoding="ascii"), H.TAGS)
BY_NAME = {n: c for s in DOC["sections"] for c in s["commands"] for n in c["names"]}
# what follows `eax` in code: the command and its words, up to the end of the code span
TYPED = re.compile(r"`eax ([a-z][a-z-]*)((?: [^`]*)?)`")


def commands_in(md: str) -> list[tuple[str, list[str]]]:
    """Every `eax <command> <words>` a lesson tells the reader to type (pure)."""
    return [(m.group(1), m.group(2).split()) for m in TYPED.finditer(md)]


def known_flags(c: dict) -> set[str]:
    """The options a command's help names: in its heading, its text or its examples (pure)."""
    text = " ".join([c["args"], *c["detail"], *c["examples"]])
    return set(re.findall(r"--[a-z][a-z-]*", text))


def lesson(slug: str) -> str:
    return (LESSONS / f"{slug}.md").read_text(encoding="utf-8")


def every_lesson() -> list[Path]:
    return sorted(p for p in LESSONS.glob("*.md") if not p.name.startswith("_") and p.name != "README.md")


def test_every_eax_command_a_lesson_names_is_a_command_with_its_options():
    problems = []
    for p in every_lesson():
        for name, words in commands_in(p.read_text(encoding="utf-8")):
            if name not in BY_NAME:
                problems.append(f"{p.name}: eax {name} is not a command (eax help lists them)")
                continue
            for w in words:
                if w == "--":                  # schedule add ... -- <command>: the command it runs follows
                    break
                if w.startswith("--") and w not in known_flags(BY_NAME[name]):
                    problems.append(f"{p.name}: eax {name} takes no {w}")
    assert not problems, "\n".join(problems)


def test_the_two_new_lessons_are_in_the_catalogue_and_written():
    cat = json.loads((TUT / "catalogue.json").read_text(encoding="utf-8"))
    by = {t["id"]: t for t in cat["tutorials"]}
    for tid, slug in (("S-09", "s-09-day-to-day-operations-from-the-command-line"),
                      ("S-10", "s-10-day-to-day-operations-with-jenkins")):
        assert by[tid]["slug"] == slug and by[tid]["path"] == "system-admin" and by[tid]["lab"]
        md = lesson(slug)
        assert (LESSONS / f"{slug}.md").read_bytes().startswith(f"---\r\nid: {tid}\r\n".encode()), "CRLF, its id first"
        for head in ("## What you will do", "## Before you start", "## Steps", "## Check your work",
                     "## If something goes wrong", "## What next"):
            assert head in md, (tid, head)
    ids = [t["id"] for t in cat["tutorials"]]
    assert ids.index("S-08") + 1 == ids.index("S-09") and ids.index("S-09") + 1 == ids.index("S-10")


def test_s09_covers_a_day_of_looking_after_it():
    used = {n for n, _w in commands_in(lesson("s-09-day-to-day-operations-from-the-command-line"))}
    for must in ("status", "errors", "logs", "restart", "diag", "backup", "backups", "check-backup", "schedule", "access",
                 "logins", "stop", "up", "test"):
        assert must in used, must
    # it never sends the reader to a command that deletes the data
    assert not used & {"cleanup", "clean-run", "clean-restart", "clean-restart-full-test"}


PIPES = {p.get("display") or p["name"]: p for p in J.pipelines()}
ADMIN_GROUPS = {a["group"] for a in J.ADMIN_TASKS}


def test_every_pipeline_s10_names_is_one_jenkins_has_in_the_folder_it_says():
    md = lesson("s-10-day-to-day-operations-with-jenkins")
    named = re.findall(r"\*\*([a-z][a-z-]+)\*\*", md)
    assert named, "S-10 names its pipelines in bold"
    for n in named:
        assert n in PIPES, f"S-10 names a pipeline {n} that Jenkins does not have"
    # each admin task S-10 sends the reader to is in the group it names before it
    for group in ("Start and stop", "Status and error codes", "Get back in", "Backup and DR", "Upkeep"):
        assert group in ADMIN_GROUPS and group in md, group
    in_group = {a["name"]: a["group"] for a in J.ADMIN_TASKS}
    assert in_group["status"] == "Status and error codes" and in_group["backup-now"] == "Backup and DR"
    assert in_group["smoke-test"] == "Upkeep" and in_group["restart"] == "Start and stop"
    assert in_group["admins"] == in_group["admin-unlock"] == in_group["admin-reset-password"] == "Get back in"


def test_the_fields_and_confirmations_s10_says_are_the_pipelines_own():
    md = lesson("s-10-day-to-day-operations-with-jenkins")
    fields = lambda name: {f["key"] for f in PIPES[name]["params"]}  # noqa: E731
    assert "TAG" in fields("backup-now") and "TAG `before-change`" in md
    assert "USER" in fields("admin-unlock") and "USER" in fields("admin-reset-password")
    assert "arg0" in fields("check-backup") and "in arg0" in md
    assert "CODE" in fields("error-code")
    # what asks for the installation's name, as S-10 says, and what does not
    assert J.ADMIN_BY_NAME["admin-restart"]["confirm"] and J.ADMIN_BY_NAME["admin-admin-reset-password"]["confirm"]
    assert not J.ADMIN_BY_NAME["admin-backup-now"].get("confirm") and not J.ADMIN_BY_NAME["admin-status"].get("confirm")
    seed = (REPO / "deploy" / "jenkins" / "seed.groovy").read_text(encoding="utf-8")
    assert "stringParam('CONFIRM'" in seed and "stringParam('EAX_PROBE'" in seed and "EAX_PROBE empty" in md
    assert "folder('eax-admin') { displayName(\"EA Explorer: ${spec.installation}, admin tasks\") }" in seed
    assert "folder('eax') { displayName(\"EA Explorer: ${spec.installation}, every command\") }" in seed
    assert "admin tasks**" in md and "every command**" in md


def test_the_jenkins_commands_s10_types_are_real():
    md = lesson("s-10-day-to-day-operations-with-jenkins")
    actions = {w[0] for n, w in commands_in(md) if n == "jenkins" and w}
    assert actions == {"up", "pipelines", "status", "down"}
    assert all(f" {a} " in BY_NAME["jenkins"]["args"].replace("|", " ").replace("[", " ").replace("]", " ") for a in actions)


def test_the_check_finds_a_wrong_command_and_a_wrong_option():
    assert commands_in("run `eax backup nightly` then `eax backups`") == [("backup", ["nightly"]), ("backups", [])]
    assert "--no-such" not in known_flags(BY_NAME["backup"]) and "--older-than" in known_flags(BY_NAME["logs"])
    assert "no-such-command" not in BY_NAME
