"""Every bug fixed, feature, feature discussion and open security item logged in GitHub with its release (D1302; owner,
27 Dec 2026, 14:50: "moving forward every bug fixed need to be logged in github with a release number. Same goes for
feature request and feature discussions"; 15:05: "a script that provides bug or feature and the release it was done in
and logged in, including our open security issues").

Read from what the repository already keeps; nothing new to fill in:
  docs/decisions.md            every decision (D1 onwards): a bug fixed or a feature, closed, with the release it came in
  releases/<version>.md        a release names its decisions; else a decision goes in the first release made on or
                               after its date; after the newest release: "next"
  docs/todo.md                 an item: an open bug (it says something is broken) or feature request; under "Decisions
                               waiting", "Principles, still to settle", "Design session", "Waiting on input" or a
                               questions heading: a discussion; a ticked one is closed (done, had, answered)
  .../security_accepted.json   a security finding accepted for now (it has a date to look at it again): open
  work/tests/full-*/summary.json   the newest full test: each test not passing an open bug (its name only, never its log
                               text); one passing again in a later run is closed
Every entry says the release it was opened in (the release out at its date) and the one it was done in (owner, 15:13:
"Post everything we can all bugs all features, discussions we had on bugs and features questions decisions release they
were fixed in, release opened in etc").
Each one is an issue: labels (bug, enhancement, discussion or security; eax-log; release-<version>) and a milestone named
by the release. A finished one is closed with "Done in <release>". The issue carries a marker (<!-- eax-log:<key> -->)
so nothing is posted twice: run it again after every release and only what is new is posted.

    python tools/github_log.py                     what would be posted, counted; nothing posted
    python tools/github_log.py --list              ... and each one
    python tools/github_log.py --post              posted with the gh command you are signed in to (gh auth login)
    python tools/github_log.py --post --since 19.6.0     only the releases from 19.6.0 on (and next), plus the open items
    python tools/github_log.py --post --security-repo owner/private-name    the security items too, to a private repository
    python tools/github_log.py --post --only "Tutorial M-0"   only the entries whose title holds the text

Open security work is never posted to the public repository (owner, 15:15: "Can the security related bugs not be made
public. Including the ones we are waiting for"): a to-do item or a test about security (its words say so) and every
security finding accepted for now go only to the repository given by --security-repo, and only when GitHub says it is
private; without it they are counted and kept off GitHub. Once fixed they are posted to the public repository, closed, and
their private issue is closed (15:17: "We will post these private ones when we fix them").

What can be abused: text posted where it should not be. It posts only to the repository given by --repo or this
repository's origin, with your own gh sign-in (no token is read, kept or printed), only what is already public in this
repository, and every value goes to gh as an argument or on its standard input, never through a shell. Python's own
library only."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECURITY = ROOT / "services" / "api" / "eax" / "testing" / "security_accepted.json"
MARK = "eax-log"
NEXT = "next"
MONTHS = {m: i for i, m in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}
DATE = re.compile(r"\b(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (20\d\d)\b")
BUG = re.compile(r"\b(fix|fixes|fixed|fixing|bug|bugs|broke|broken|crash|crashed|crashes|failed|failing|fails|error|errors|"
                 r"wrong|regression|put right|not working|did not work|didn't work|hung|hangs|stuck|lost|leak)\b", re.I)
DISCUSS = re.compile(r"decisions waiting|still to settle|design session|waiting on input|to discuss|for the discussion|"
                     r"question|offered, waiting|waiting for the owner", re.I)
# security work is never posted to a public repository (owner, 15:15: "Can the security related bugs not be made public.
# Including the ones we are waiting for. Everything else can remain public"): only to a private one given by --security-repo
SECURE = re.compile(r"\b(security|secure|cve|cves|vulnerab\w*|xss|csrf|injection|exploit\w*|attack\w*|penetration|pen test|"
                    r"zap|bandit|semgrep|gitleaks|trivy|pip-audit|hotspots?|secrets?|credentials?|passwords?|tokens?|"
                    r"encrypt\w*|tls|certificates?|csp|owasp|rls|row-level security|permission\w*|privilege\w*)\b", re.I)
OPEN_BUG = re.compile(r"\b(bug|bugs|broken|crash|crashes|not working|doesn't work|does not work|regression)\b", re.I)
CHORE = re.compile(r"^(the owner|owner)\b", re.I)
# an item or decision whose title begins "Fix:" is a defect, open or done (owner, 27 Dec 2026, 19:32: "ensure these are
# logged into github as defects"; D1312)
FIX = re.compile(r"^fix(ed)?\s*:", re.I)
TITLE_MAX = 110
BODY_MAX = 6000
PAUSE = 15.0             # seconds between issues: GitHub allows about 500 created or changed an hour, and each is two


@dataclass
class Entry:
    """One thing to log in GitHub: a decision, a to-do item, a security finding or a test, as one issue with its kind,
    the release it was done in and the one it was opened in."""
    key: str                 # D1300, todo-<hash>, security-<id>: the marker
    kind: str                # bug, feature, discussion, security
    title: str
    body: str
    release: str             # a version, or "next"
    done: bool               # closed with "Done in <release>"
    labels: list[str] = field(default_factory=list)
    close_only: bool = False # a test passing again: closes its issue when there is one, never posted new
    opened: str = ""         # the release it was opened in: the one out at its date

    def all_labels(self) -> list[str]:
        """Its labels: the kind (a feature as GitHub's enhancement), eax-log, its release and the one it opened in."""
        kind = {"feature": "enhancement"}.get(self.kind, self.kind)
        return [kind, MARK, f"release-{self.release}"] + ([f"opened-{self.opened}"] if self.opened else [])

    def milestone(self) -> str:
        """The milestone it goes in: its release, or "Next release" for work not yet in one."""
        return "Next release" if self.release == NEXT else self.release


def _date(text: str) -> tuple[int, int, int] | None:
    m = DATE.search(text or "")
    return (int(m.group(3)), MONTHS[m.group(2).lower()[:3]], int(m.group(1))) if m else None


def version_key(v: str) -> tuple:
    """A version as numbers to sort by, a pre-release (19.0.0-rc.1) just before its release."""
    main, _, pre = v.partition("-")
    nums = tuple(int(x) for x in main.split(".") if x.isdigit())
    return nums + (0,) * (4 - len(nums)) + ((0, pre) if pre else (1, ""))


def releases(root: Path = ROOT) -> list[dict]:
    """Every release, oldest first: its version, the date it was made and the decisions it names."""
    out = []
    for f in sorted((root / "releases").glob("*.md"), key=lambda f: f.name):
        if not re.match(r"^\d+(\.\d+)+(-[\w.]+)?$", f.stem):
            continue
        text = f.read_text(encoding="utf-8")
        head = " ".join(text.splitlines()[:10])                     # "Release of 23 December 2026", "Release 2 (13 Nov 2026)"
        out.append({"version": f.stem, "date": _date(head), "names": set(re.findall(r"\bD(\d{1,5})\b", text))})
    return sorted(out, key=lambda r: version_key(r["version"]))


def release_of(number: str, when: tuple | None, rels: list[dict]) -> str:
    """The release a decision came in: the first made on or after its date (a later release's notes often name an old
    decision); after the newest release, next; with no date, the first that names it, else the first release. A
    pre-release is not where work lands."""
    full = [r for r in rels if "-" not in r["version"]]
    if when:
        for r in full:
            if r["date"] and r["date"] >= when:
                return r["version"]
        return NEXT
    for r in full:
        if number in r["names"]:
            return r["version"]
    return full[0]["version"] if full else NEXT              # older than any dated decision: the first release


def opened_in(when: tuple | None, rels: list[dict]) -> str:
    """The release out on a date (the newest made on or before it): where something was opened; "" with no date."""
    if not when:
        return ""
    out = ""
    for r in (r for r in rels if "-" not in r["version"]):
        if r["date"] and r["date"] <= when:
            out = r["version"]
    return out or next((r["version"] for r in rels if "-" not in r["version"]), "")


def _plain(text: str) -> str:
    """A title from Markdown: no emphasis marks or code ticks, one line."""
    s = re.sub(r"[*`]", "", text)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    return " ".join(s.split())


def _drop_owner_tail(s: str) -> str:
    """The title without a closing "(owner ...)" or "(the owner ...)" (its bracket may be cut off), and the colon or
    spaces after it. Read without a regular expression: SonarQube's S8786 found the pattern of before could backtrack."""
    for i, c in enumerate(s):
        if c != "(" or not (s.startswith("owner", i + 1) or s.startswith("the owner", i + 1)):
            continue
        close = s.find(")", i)
        if close < 0 or s[close + 1:].strip().strip(":").strip() == "" and s[close + 1:].count(":") <= 1:
            return s[:i].rstrip()
    return s


def _todo_line(line: str) -> tuple[bool, str] | None:
    """A todo.md item ("- [ ] text" or "- [x] text"): (ticked, its text), or None for any other line. Read without a
    regular expression (SonarQube S8786)."""
    t = line.lstrip()
    if len(t) < 7 or not t.startswith("- [") or t[4] != "]" or t[3] not in " xX" or not t[5].isspace():
        return None
    return t[3] != " ", t[5:].strip()


def _title(text: str) -> str:
    s = _plain(text)
    bold = re.match(r"^\*\*(.+?)\*\*", text.strip())
    if bold:
        s = _plain(bold.group(1))
    s = _drop_owner_tail(s)                                          # the owner's words stay in the body
    s = re.split(r"\s\((?:owner|the owner),", s)[0].strip(" :")
    return (s[:TITLE_MAX - 1] + "…") if len(s) > TITLE_MAX else s


def decisions(root: Path = ROOT, rels: list[dict] | None = None) -> list[Entry]:
    """Every decision once (the first row with its number), as a closed bug or feature with its release."""
    rels = releases(root) if rels is None else rels
    seen, rows = set(), []
    for line in (root / "docs" / "decisions.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*D(\d{1,5})\s*\|(.*)\|\s*$", line)
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        cells = [c.strip() for c in m.group(2).split(" | ")]
        last = cells[-1] if len(cells) > 1 and _date(cells[-1]) and len(cells[-1]) < 40 else ""
        text = " | ".join(cells[:-1] if last else cells).strip()
        rows.append((int(m.group(1)), last, text, _date(last) or _date(text)))
    out, when = [], None
    for number, last, text, own in sorted(rows):          # a decision with no date: the date of the one before it
        when = own or when
        kind = "security" if SECURE.search(_title(text)) else "bug" if BUG.search(_title(text)) else "feature"
        release = release_of(str(number), when, rels)
        opened = opened_in(when, rels)
        body = (f"**D{number}** in docs/decisions.md" + (f", decided {last}" if last else "") + ". "
                + (f"Opened in {opened}; " if opened else "") + f"done in {'the next release' if release == NEXT else release}.\n\n"
                + text[:BODY_MAX])
        out.append(Entry(f"D{number}", kind, f"D{number}: {_title(text)}", body, release, True, opened=opened))
    return out


def _key(text: str) -> str:
    import hashlib
    return hashlib.sha256(" ".join(text.split()).lower().encode("utf-8")).hexdigest()[:12]


def todo(root: Path = ROOT, rels: list[dict] | None = None, done_in: dict[str, str] | None = None) -> list[Entry]:
    """The items of docs/todo.md: open bugs (an item that says something is broken), feature requests, or discussions
    and questions under a discussion heading; a ticked one closes its issue. Opened in: the release out at the item's
    date (its own, else its heading's). A ticked item is done in the release of the decisions it names (done_in: D
    number -> release), else its heading's release, else the release it was opened in."""
    rels = releases(root) if rels is None else rels
    done_in = done_in or {}
    out, heading, seen = [], "", set()
    for line in (root / "docs" / "todo.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            continue
        item = _todo_line(line)
        if item is None:
            continue
        ticked, text = item
        if CHORE.match(_plain(text)):                           # the owner's own steps (commit, push, run): not work items
            continue
        kind = ("security" if SECURE.search(_plain(text)) else "discussion" if DISCUSS.search(heading)
                else "bug" if OPEN_BUG.search(_plain(text)) or FIX.match(_title(text)) else "feature")
        v = re.search(r"\bRelease (\d+(?:\.\d+)*)", heading + " " + text)
        release = (v.group(1) + ".0" * (3 - v.group(1).count(".") - 1)) if v else NEXT
        opened = opened_in(_date(text) or _date(heading), rels)
        body = (f"Open in docs/todo.md under \"{_plain(heading)}\"." + (f" Opened in {opened}." if opened else "")
                + f" For {'the next release' if release == NEXT else release}.\n\n{text[:BODY_MAX]}")
        key = f"todo-{_key(text)}"
        if key in seen:                                         # the same item twice in the file: once
            continue
        seen.add(key)
        if ticked:   # done: a closed issue (a discussion had, a question answered, a request done)
            named = [done_in[n] for n in re.findall(r"\bD(\d{1,5})\b", text) if n in done_in]
            release = (max(named, key=lambda v: (v == NEXT, version_key(v) if v != NEXT else ()))
                       if named else release if v else (opened or release))
            body = (f"Ticked in docs/todo.md under \"{_plain(heading)}\"." + (f" Opened in {opened}." if opened else "")
                    + f" Done in {'the next release' if release == NEXT else release}.\n\n{text[:BODY_MAX]}")
        out.append(Entry(key, kind, _title(text), body, release, ticked, opened=opened))
    return out


def security(path: Path = SECURITY) -> list[Entry]:
    """The security findings accepted for now (each with a date to look at it again): open, one issue a finding, with
    every place it is accepted in."""
    if not path.is_file():
        return []
    by: dict[str, list[dict]] = {}
    for a in json.loads(path.read_text(encoding="utf-8")).get("accepted") or []:
        if isinstance(a, dict) and a.get("until") and a.get("id"):
            by.setdefault(str(a["id"]), []).append(a)
    out = []
    for fid, rows in by.items():
        until = min(str(a["until"]) for a in rows)
        places = sorted({str(a.get("where") or "") for a in rows} - {""})
        where = f" in {', '.join(places)}" if places else ""
        body = (f"Accepted for now in services/api/eax/testing/security_accepted.json, to look at again by {until}.\n\n"
                + "\n\n".join(f"- {('**' + a['where'] + '**: ') if a.get('where') else ''}{str(a.get('reason') or '')[:1500]}"
                                f" ({a.get('by') or ''}, until {a['until']})" for a in rows))[:BODY_MAX]
        out.append(Entry(f"security-{fid}", "security", _title(f"Security: {fid}{where}, look again by {until}"), body, NEXT, False))
    return out


TESTS = ROOT / "work" / "tests"
ABSOLUTE = re.compile(r"([A-Za-z]:[\\/]|~[\\/]|(?<![\w.])/(?:home|Users|root|tmp|var|mnt|app|data)\b)\S*")


def _test_name(line: str, sep: str) -> str:
    """A test's name from a report line ("FAILED tests/x.py::test_y - why", "FAILED api: a check: why"): the name only,
    with no absolute path, never the reason (it can hold a path, a value or a secret from a log)."""
    s = re.sub(r"^(FAILED|ERROR)\s+", "", " ".join(str(line).split()))
    s = s.split(sep, 1)[0]
    return ABSOLUTE.sub("", s).strip(" :-")[:150]


def test_runs(tests: Path = TESTS) -> list[dict]:
    """The full test runs in work/tests, oldest first (their summary.json)."""
    out = []
    for f in sorted(tests.glob("full-*/summary.json"), key=lambda f: f.parent.name) if tests.is_dir() else []:
        try:
            s = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(s, dict):
            out.append(s)
    return out


def failing(summary: dict) -> list[tuple[str, str]]:
    """(where, test) for each test a run did not pass: the unit tests, the self-test's checks, the backup checks and the
    other parts (cases, the site mirror, the commands, the release and upgrade tests)."""
    got = []
    for x in (summary.get("dev") or {}).get("unit_failures") or []:
        got.append(("unit tests", _test_name(x, " - ")))
    for x in (summary.get("selftest") or {}).get("failed_lines") or []:
        got.append(("self-test", _test_name(x, ": ") + (": " + _test_name(x.split(": ", 1)[1], ": ") if ": " in x and
                                                       x.split(": ", 1)[0].strip().endswith(("tutorial", "journey")) else "")))
    for x in (summary.get("backup") or {}).get("failures") or []:
        got.append(("backup and restore", _test_name(x, ": ")))
    for m in summary.get("more") or []:
        for x in (m or {}).get("failures") or []:
            got.append((_plain(str(m.get("title") or "")), _test_name(x, ": ")))
    return [(w, t) for w, t in dict.fromkeys(got) if t]


def test_failures(tests: Path = TESTS) -> list[Entry]:
    """The newest full test's tests not passing, as open bugs (opened in its version, to fix in the next release); a
    test that an earlier run did not pass and the newest does is closed."""
    runs = test_runs(tests)
    if not runs:
        return []
    newest = runs[-1]
    version = str(newest.get("version") or "")
    now = set(failing(newest))
    out = []
    for where, name in sorted(now):
        body = (f"Not passing in the full test of {str(newest.get('started_at') or '')[:16].replace('T', ' ')} UTC "
                f"(EA Explorer {version}), in the {where}. Opened in {version}; to fix in the next release. The details and logs "
                "are in that run's failures.md on the test computer.")
        kind = "security" if SECURE.search(f"{where} {name}") else "bug"
        out.append(Entry(f"test-{_key(where + ' ' + name)}", kind, _title(f"Test not passing: {name} ({where})"), body, NEXT,
                         False, opened=version))
    for run in runs[:-1]:
        for where, name in failing(run):
            if (where, name) not in now:
                out.append(Entry(f"test-{_key(where + ' ' + name)}", "security" if SECURE.search(f"{where} {name}") else "bug",
                                 _title(f"Test not passing: {name} ({where})"), "", NEXT, True, close_only=True))
    return list({e.key: e for e in out}.values())


def everything(root: Path = ROOT, since: str = "") -> list[Entry]:
    """All the entries; with since, the decisions of that release on (and next) and every open item."""
    rels = releases(root)
    done = decisions(root, rels)
    if since:
        done = [e for e in done if e.release == NEXT or version_key(e.release) >= version_key(since)]
    every = decisions(root, rels)
    return (done + todo(root, rels, {e.key[1:]: e.release for e in every}) + security(SECURITY if root == ROOT else root / SECURITY.relative_to(ROOT))
            + test_failures(TESTS if root == ROOT else root / TESTS.relative_to(ROOT)))


# ---------------------------------------------------------------- GitHub, through the gh command you are signed in to
def gh(args: list[str], stdin: str | None = None, run=subprocess.run) -> str:
    """The gh command's answer, run with the arguments as a list and no shell; an error from gh stops with its words."""
    r = run(["gh", *args], input=stdin, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"gh {args[0]} {args[1] if len(args) > 1 else ''}: {(r.stderr or r.stdout).strip()[:400]}")
    return r.stdout


def origin_repo(root: Path = ROOT, run=subprocess.run) -> str:
    """owner/name of this repository's origin on GitHub."""
    r = run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, text=True)
    m = re.search(r"github\.com[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", (r.stdout or "").strip())
    if not m:
        raise RuntimeError("This repository's origin is not on GitHub: give --repo owner/name.")
    return f"{m.group(1)}/{m.group(2)}"


def is_private(repo: str, run=subprocess.run) -> bool:
    """Whether GitHub says the repository is private (only its members see its issues)."""
    return bool(json.loads(gh(["repo", "view", repo, "--json", "isPrivate"], run=run) or "{}").get("isPrivate"))


def split(entries: list[Entry]) -> tuple[list[Entry], list[Entry]]:
    """(public, private): open security work never goes to a public repository (owner, 15:15); fixed, it does, closed
    (15:17: "We will post these private ones when we fix them"). The private list also carries the fixed ones, only to
    close their issues in the private repository."""
    from dataclasses import replace
    public = [e for e in entries if e.kind != "security" or e.done]
    private = [e for e in entries if e.kind == "security" and not e.done]
    private += [replace(e, close_only=True) for e in entries if e.kind == "security" and e.done]
    return public, private


def posted(repo: str, run=subprocess.run) -> dict[str, tuple[int, str]]:
    """The keys already on GitHub (the marker in an issue labelled eax-log, open or closed): key -> (number, state)."""
    out = gh(["issue", "list", "--repo", repo, "--label", MARK, "--state", "all", "--limit", "10000", "--json", "number,state,body"],
             run=run)
    got = {}
    for issue in json.loads(out or "[]"):
        for key in re.findall(r"<!-- eax-log:([\w.:/@+-]+) -->", issue.get("body") or ""):
            got[key] = (int(issue["number"]), str(issue.get("state") or "").upper())
    return got


def stale(entries: list[Entry], have: dict[str, tuple[int, str]]) -> list[tuple[str, int]]:
    """The open issues of to-do items and tests that are no longer open here (Fix, D1346; owner, 29 Dec 2026, 08:32: "why do
    we have 142 issues open, please fix it to be the correct count", 08:33: "Lot of this stuff is fixed ages ago"): an
    item's key is its words, so an item reworded or tidied away left its first issue open for good, and a test's issue
    stayed open once the full test that failed it was pruned. (key, number) of each, to close (pure)."""
    open_now = {e.key for e in entries if not e.done and not e.close_only}
    return sorted(((k, n) for k, (n, state) in have.items()
                   if state == "OPEN" and k.startswith(("todo-", "test-")) and k not in open_now), key=lambda x: x[1])


def post(entries: list[Entry], repo: str, say=print, run=subprocess.run, pause: float = PAUSE, sleep=time.sleep,
         tidy: bool = False) -> int:
    """Labels and milestones made when missing, then each entry not yet posted; returns how many were posted. tidy: the
    open issues of items and tests no longer open here closed too (only with every entry, never with --only)."""
    if any(e.kind == "security" and not e.done for e in entries) and not is_private(repo, run):
        raise RuntimeError(f"{repo} is not private: security items are only posted to a private repository")
    have = posted(repo, run)
    closing = [e for e in entries if e.done and have.get(e.key, (0, ""))[1] == "OPEN"]   # done since it was posted
    for e in closing:                                        # a to-do item ticked since: its issue closed
        why = ("passing again in the newest full test" if e.key.startswith("test-") else
               "ticked in docs/todo.md" if e.key.startswith("todo-") else "recorded in docs/decisions.md")
        gh(["issue", "close", str(have[e.key][0]), "--repo", repo, "--comment",
            f"Done{' in ' + e.milestone() if e.release != NEXT else ''} ({why})."], run=run)
        say(f"  closed #{have[e.key][0]}: {e.title}")
    gone = [x for x in stale(entries, have) if x[0] not in {e.key for e in closing}] if tidy else []
    for key, number in gone:
        why = ("no longer failing in the newest full test" if key.startswith("test-") else
               "no longer open in docs/todo.md: done, reworded or tidied away since it was posted")
        gh(["issue", "close", str(number), "--repo", repo, "--comment", f"Closed: {why}."], run=run)
        say(f"  closed #{number} ({why})")
    todo_ = [e for e in entries if e.key not in have and not e.close_only]
    say(f"{len(entries)} entries, {len(todo_)} to post to {repo}, {len(closing) + len(gone)} closed.")
    if not todo_:
        return 0
    labels = {x["name"] for x in json.loads(gh(["label", "list", "--repo", repo, "--limit", "1000", "--json", "name"], run=run) or "[]")}
    for name in sorted({x for e in todo_ for x in e.all_labels()} - labels):
        gh(["label", "create", name, "--repo", repo, "--force"], run=run)
    miles = {m["title"] for m in json.loads(gh(["api", f"repos/{repo}/milestones?state=all&per_page=100", "--paginate"], run=run) or "[]")}
    for title in sorted({e.milestone() for e in todo_} - miles):
        gh(["api", f"repos/{repo}/milestones", "-f", f"title={title}"], run=run)
    n = 0
    for e in todo_:
        body = f"{e.body}\n\n<!-- {MARK}:{e.key} -->"
        url = gh(["issue", "create", "--repo", repo, "--title", e.title, "--body-file", "-", "--label", ",".join(e.all_labels()),
                  "--milestone", e.milestone()], stdin=body, run=run).strip()
        if e.done:
            gh(["issue", "close", url, "--repo", repo, "--comment", f"Done in {e.milestone() if e.release != NEXT else 'the next release'}."],
               run=run)
        n += 1
        say(f"  {n} of {len(todo_)}: {e.key} {url}")
        sleep(pause)
    return n


def counts(entries: list[Entry]) -> list[str]:
    """The entries counted by kind and by open or done, a line each, for the summary printed before posting."""
    by: dict[tuple[str, str], int] = {}
    for e in (x for x in entries if not x.close_only):
        by[(e.kind, "done" if e.done else "open")] = by.get((e.kind, "done" if e.done else "open"), 0) + 1
    return [f"  {kind} ({state}): {n}" for (kind, state), n in sorted(by.items())]


def main(argv: list[str]) -> int:
    """python tools/github_log.py [--list] [--post] [--since v] [--only text] [--repo o/n] [--security-repo o/n]."""
    args = list(argv)

    def opt(name: str) -> str:
        if name in args:
            i = args.index(name)
            if i + 1 >= len(args):
                raise SystemExit(f"{name} needs a value")
            return args[i + 1]
        return ""
    since, repo = opt("--since"), opt("--repo")
    if since and not re.match(r"^\d+(\.\d+)+$", since):
        raise SystemExit("--since takes a release, e.g. 19.6.0")
    if repo and not re.match(r"^[\w.-]+/[\w.-]+$", repo):
        raise SystemExit("--repo takes owner/name")
    entries = everything(ROOT, since)
    only = opt("--only")
    if only:                     # only the entries whose title holds this text (any case): a few, posted beside a long run
        entries = [e for e in entries if only.lower() in e.title.lower()]
    print(f"To log in GitHub: {len(entries)}" + (f" (decisions from {since} on, and every open item)" if since else ""))
    for line in counts(entries):
        print(line)
    if "--list" in args:
        for e in entries:
            if not e.close_only:
                print(f"  [{e.kind}{'' if e.done else ', open'}] {e.milestone()}: {e.title}")
    if "--post" not in args:
        print("Nothing posted. Add --post to post them (gh must be signed in: gh auth login).")
        return 0
    secure_repo = opt("--security-repo")
    if secure_repo and not re.match(r"^[\w.-]+/[\w.-]+$", secure_repo):
        raise SystemExit("--security-repo takes owner/name")
    public, secret = split(entries)
    try:
        repo = repo or origin_repo()
        gh(["auth", "status"])
        if secret and secure_repo == repo:
            raise RuntimeError("the security repository must not be the public one")
        post(public, repo, tidy=not only)
        waiting = [e for e in secret if not e.close_only]
        if not waiting:
            pass
        elif not secure_repo:
            print(f"{len(waiting)} open security item(s) kept off GitHub until they are fixed: give --security-repo owner/name "
                  "(a private repository) to track them there.")
        elif not is_private(secure_repo):
            raise RuntimeError(f"{secure_repo} is not private: security items are only posted to a private repository")
        else:
            post(secret, secure_repo, tidy=not only)
    except FileNotFoundError:
        print("The gh command is not here: install GitHub CLI (https://cli.github.com), run gh auth login, then this again.")
        return 1
    except RuntimeError as exc:
        print(f"Stopped: {exc}. Run it again: what is posted is skipped.")
        return 1
    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
