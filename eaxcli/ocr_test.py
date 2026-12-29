"""eax test ocr: the OCR suite (owner, 1 Dec 2026, 14:16: "we need a test to check OCR case, can you build automated and I
will run it. We can have a seperate suite just for OCR"; D1044). A suite of its own, run when asked, never in the full
test. It asks nothing and switches nothing: it checks what the start did with the config file's EAX_DOCUMENTS_OCR, and
reads a scanned page of its own.

  O1  the config file's EAX_DOCUMENTS_OCR is the setting after the start (with --restart: EA Explorer restarted first,
      the case of 1 Dec: OCR on, eax down then up, and nothing was read)
  O2  every document type in Documents reads scanned pages as the setting says
  O3  on: the documents already there were asked to be read at the start, before the industry packs went in;
      off: no OCR job waits
  O4  the start-up list (the header's drop-down) shows OCR as the setting says
  O5  a later run of the packs job leaves a change made on the screen alone (D1044: it put the config file's value
      back every 10 minutes while the packs loaded)
  O6  outside the OCR window the queue is parked and inside it put back (on a probe queue of the test's own)
  O7  a scanned page of the test's own is read: its words found (up to 15 minutes; longer is a warning, D1040)
  O8  the test's document removed

The report: work/tests/ocr-<time>/report.md. The checks run in the api container (python -m eax.testing.ocr_check)."""

from __future__ import annotations

import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from .backup_restore import run_in
from .command_tests import run_one
from .core import ROOT, WORK, log_only, say
from .release_test import WARN, mark, word

API = ["exec", "-T", "api", "python", "-m", "eax.testing.ocr_check"]
READ_WAIT = 15 * 60          # seconds for the test's page to be read
# still not read after this long with nothing in the OCR queue: asked once more (the full test of 29 Dec 2026, O7: "not
# read within 15 minutes ... asked to read it: yes; the OCR queue now: 0 waiting, 0 parked"; D1345)
ASK_AGAIN = 5 * 60
APPLY_WAIT = 20 * 60         # seconds for the start to apply the config file (the packs load reaches Documents)


class Ocr:
    """The results and the report; every helper call through api() (injectable, so it can be tested)."""

    def __init__(self, folder: Path, api=None, eax=None, clock=time.time, sleep=time.sleep):
        self.folder, self.clock, self.sleep = folder, clock, sleep
        self.api = api or (lambda cmd, state: run_in(API, [cmd], state, timeout=900))
        self.eax = eax or (lambda args, seconds: run_one(args, seconds)[:2])
        self.results: list[dict] = []
        self.started = clock()

    def rec(self, case: str, name: str, ok, detail: str = "") -> bool:
        """A result: said, logged and kept (ok None: skipped; "warn": a warning)."""
        self.results.append({"case": case, "name": f"{case} {name}", "ok": ok, "detail": str(detail)[:1500]})
        m = mark(ok)
        say(f"  {m} {case} {name}{': ' + str(detail)[:240] if detail and ok is not True else ''}",
            "green" if ok is True else "yellow" if ok in (None, WARN) else "red")
        log_only(f"ocr: {m} {case} {name}: {detail}")
        return ok is True

    def helper(self, cmd: str, state: dict | None = None) -> dict:
        """One command of the helper in the api container (eax.testing.ocr_check): its JSON answer."""
        out = self.api(cmd, state or {})
        return out if isinstance(out, dict) else {"error": "no answer"}


def _on(x) -> str:
    """on or off, in words."""
    return "on" if x else "off"


def run(o: Ocr, restart: bool = False) -> None:
    """The checks, one after another (see the module)."""
    if restart:
        code, out = o.eax(["restart", "--wait-all"], 3600)
        if not o.rec("O1", "EA Explorer restarted (eax restart --wait-all)", True if code == 0 else WARN if code == -1 else False,
                     " ".join(out.strip().splitlines()[-2:])[-300:]):
            if code != -1:
                return
    s = o.helper("start")
    until = o.clock() + APPLY_WAIT
    while not s.get("error") and (s.get("progress") or {}).get("apply_pending") and o.clock() < until:
        o.sleep(30)                                 # the start applies it when the packs load reaches Documents
        s = o.helper("start")
    if s.get("error"):
        o.rec("O1", "what the start did, read", False, s["error"])
        return
    if (s.get("progress") or {}).get("apply_pending"):
        o.rec("O1", "the start applied the config file", WARN, f"not within {APPLY_WAIT // 60} minutes: Documents or the packs "
              f"load not there yet ({json.dumps(s.get('packs'))[:200]})")
    env, setting = bool(s.get("env")), bool(s.get("setting"))
    said = f"EAX_DOCUMENTS_OCR={s.get('env_raw') or '(not set: ' + s.get('deployment', '') + ')'}, so {_on(env)}; the setting {_on(setting)}"
    o.rec("O1", "the config file's EAX_DOCUMENTS_OCR is the setting after the start",
          True if env == setting else False if restart else WARN,
          said + ("" if env == setting or restart else " (changed on the screen since the start: run with --restart to check the start itself)"))
    types = s.get("types") or []
    off_from = [t for t in types if t.get("auto_ocr") is not setting]
    o.rec("O2", "every document type reads scanned pages as the setting says", bool(types) and not off_from,
          f"{len(types)} type(s), automatic OCR {_on(setting)}" if types and not off_from else
          ("no document type in Documents" if not types else
           "; ".join(f"{t.get('label')}: {t.get('auto_ocr')}" for t in off_from)[:600]))
    p, q = s.get("progress") or {}, s.get("queue") or {}
    if setting:
        o.rec("O3", "the documents already there were asked to be read at the start", bool(p.get("existing_asked"))
              and p.get("state") in ("running", "done", "parked"),
              f"{p.get('documents')} document(s) asked at {p.get('started_at')}; now {p.get('state')}, {q.get('waiting', 0)} "
              f"page(s) waiting, {q.get('parked', 0)} held; the packs: {(s.get('packs') or {}).get('status')}")
    else:
        o.rec("O3", "OCR off: no OCR job waits", not q.get("waiting") and not q.get("parked"),
              f"{q.get('waiting', 0)} waiting, {q.get('parked', 0)} held")
    line = s.get("startup") or {}
    want = ("off",) if not setting else ("working", "up")
    o.rec("O4", "the start-up list shows OCR as the setting says", line.get("status") in want,
          f"{line.get('status')}: {line.get('detail')}" if line else "no OCR line in the start-up list")
    a = o.helper("again")
    if a.get("error"):
        o.rec("O5", "a later packs run leaves the screen's choice alone", False, a["error"])
    elif a.get("skipped"):
        o.rec("O5", "a later packs run leaves the screen's choice alone", None, a["skipped"])
    else:
        o.rec("O5", "a later packs run leaves the screen's choice alone", a.get("before") == a.get("after") and not a.get("touched"),
              f"{a.get('said')}" + (f"; it would have: {', '.join(a['touched'])}" if a.get("touched") else ""))
    w = o.helper("window")
    o.rec("O6", "outside the OCR window the queue is parked, inside it put back",
          not w.get("error") and bool(w.get("parked_probe")) and bool(w.get("back")) and not w.get("left_parked")
          and bool(w.get("probe_gone")),
          w.get("error") or f"parked: {w.get('parked_probe')} ({w.get('status_parked')}), put back: {w.get('back')}, "
                            f"the probe removed: {w.get('probe_gone')}")
    r = o.helper("read")
    doc = r.get("document")
    if r.get("error") or not doc:
        o.rec("O7", "a scanned page of the test's own is read", False, r.get("error") or "the page was not uploaded")
        return
    ahead = (r.get("ahead") or {}).get("waiting", 0)
    until, last, again = o.clock() + READ_WAIT, {}, o.clock() + ASK_AGAIN
    while o.clock() < until:
        last = o.helper("wait", {"document": doc})
        if last.get("all") or last.get("error"):
            break
        q = last.get("queue") or {}
        if again and o.clock() >= again and not q.get("waiting") and not q.get("parked"):
            # still not read with nothing waiting: the ask was lost, so it is asked once more (D1345)
            r["asked_again"] = o.helper("ask", {"document": doc}).get("asked")
            again = 0
        o.sleep(15)
    if last.get("all"):
        o.rec("O7", "a scanned page of the test's own is read", True, f"found {', '.join(last.get('found') or [])}")
    elif last.get("error"):
        o.rec("O7", "a scanned page of the test's own is read", False, last["error"])
    else:
        # what the warning needs to be looked into (D1227: the full test of 17 Dec 2026 gave only "not read yet"): whether
        # Documents was asked to read it, and its OCR queue now (waiting, parked outside the OCR window)
        asked = r.get("asked")
        q = last.get("queue") or {}
        o.rec("O7", "a scanned page of the test's own is read", WARN,
              f"not read within {READ_WAIT // 60} minutes ({last.get('where')}; {ahead} page(s) were waiting before it; "
              f"read so far: {last.get('text', '')[:120]!r}; asked to read it: {'yes' if asked is True else asked}"
              f"{'' if 'asked_again' not in r else '; asked again: ' + ('yes' if r['asked_again'] is True else str(r['asked_again']))}; "
              f"its pages when asked: {r.get('pages', '?')}; "
              f"the OCR queue now: {q.get('waiting', '?')} waiting, {q.get('parked', '?')} parked)")
    f = o.helper("finish", {"document": doc})
    o.rec("O8", "the test's document removed", bool(f.get("deleted")), f.get("delete_error") or f"document {doc}")


def report(o: Ocr) -> dict:
    """report.json and report.md; the summary returned."""
    o.folder.mkdir(parents=True, exist_ok=True)
    failed = [r for r in o.results if r["ok"] is False]
    rep = {"passed": not failed and any(r["ok"] is True for r in o.results), "minutes": round((o.clock() - o.started) / 60, 1),
           "counts": {"passed": sum(1 for r in o.results if r["ok"] is True), "failed": len(failed),
                      "warnings": sum(1 for r in o.results if r["ok"] == WARN),
                      "skipped": sum(1 for r in o.results if r["ok"] is None)},
           "results": o.results}
    (o.folder / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    c = rep["counts"]
    md = ["# eax test ocr", "", f"{'PASSED' if rep['passed'] else 'FAILED'} in {rep['minutes']} minutes: {c['passed']} passed, "
          f"{c['failed']} failed, {c['warnings']} warning(s), {c['skipped']} skipped.", "", "| Check | Result | Detail |", "|---|---|---|"]
    md += [f"| {r['name']} | {word(r['ok'])} | {str(r['detail']).replace('|', '/')[:300]} |" for r in o.results]
    (o.folder / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return rep


def main(args: list[str]) -> int:
    """eax test ocr [--restart]: it asks nothing."""
    restart = "--restart" in args
    folder = WORK / "tests" / f"ocr-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
    say("The OCR suite: what the start did with EAX_DOCUMENTS_OCR, the document types, the start-up list, the window, and "
        f"a scanned page of its own read{' (EA Explorer restarted first)' if restart else ''}. Nothing is switched. "
        f"The report goes to {folder.relative_to(ROOT)}.", "cyan")
    o = Ocr(folder)
    run(o, restart)
    rep = report(o)
    c = rep["counts"]
    say(f"The OCR suite {'PASSED' if rep['passed'] else 'FAILED'} in {rep['minutes']} minutes ({c['passed']} passed, "
        f"{c['failed']} failed, {c['warnings']} warning(s)). Report: {(folder / 'report.md').relative_to(ROOT)}",
        "green" if rep["passed"] else "red")
    return 0 if rep["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
