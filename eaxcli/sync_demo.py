"""eax sync-demo: site pairing shown live on the command line (owner, 29 Nov 2026, 17:15; how it works and is tested,
17:32). The documentation: docs/sync-demo.md.

  out   EA Explorer -> the utility:
          1. eax sync-demo out              it listens on port 8080 and shows an address, a key and its certificate
          2. on EA Explorer: System Admin > Running > Site pairings > Pair with a site: the address
             (https://localhost:8080), the key, the models you choose (or the entire site), Read the certificate and
             tick It matches; Save, then Sync now
          3. the first batch shows what each model holds; from then on, every change you commit shows here within
             seconds (entities added, values changed before and after, removed; relationships)
  in    the utility -> EA Explorer:
          1. eax sync-demo in               it asks for a key
          2. on EA Explorer: System Admin > Running > Site pairings > Make a key; paste it in the utility
          3. it asks which model gets the values (or --into), accepts the pairing for you and every few seconds
             changes one value in that model at random, sends it and commits it: open the model and see it change

  eax sync-demo                          asks out or in, then as above
  eax sync-demo out [--port 8080] [--push-every 10]
  eax sync-demo in [--into NAME] [--every 15] [--count N] [--seed N] [--commit itself]
  eax sync-demo clean                    remove every pairing the demo made with this site (both sides)

Keys are never written to a file. Ctrl+C ends it.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import random
import sys
import time
import uuid
import zipfile
from datetime import datetime

from .sync_sim import ROOT, Sink, Source, batch_of, certificate, helper, remote_key, site_url

WORK = ROOT / "work" / "sync-demo"
CONFIG = WORK / "demo.json"
WORDS = ("amber", "basalt", "cobalt", "delta", "ember", "fjord", "garnet", "harbour", "indigo", "jasper", "kestrel",
         "lumen", "marula", "nimbus", "onyx", "protea", "quartz", "riverine", "sable", "tundra")


def now() -> str:
    """The time now, as shown in the demonstration's lines (HH:MM:SS)."""
    return datetime.now().strftime("%H:%M:%S")


def say(line: str = "") -> None:
    """Prints one line of the demonstration, with the time in front."""
    print(line, flush=True)


def ask(question: str, default: str = "") -> str:
    """Asks a question in the terminal; the answer typed, or the default when nothing is typed."""
    got = input(f"{question}{f' [{default}]' if default else ''}: ").strip()
    return got or default


# ---------------------------------------------------------------- the model as a batch carries it (pure)
def snapshot_of(model_zip: bytes) -> dict:
    """The model's entities and relationships from its backup file (restore/side.json: what a commit puts back)."""
    z = zipfile.ZipFile(io.BytesIO(model_zip))
    side = json.loads(z.read("restore/side.json"))
    snap = side.get("snapshot") or {}
    ents, rels = snap.get("entities") or {}, snap.get("relationships") or {}
    if isinstance(ents, list):
        ents = {e["guid"]: e for e in ents}
    if isinstance(rels, list):
        rels = {r["guid"]: r for r in rels}
    return {"entities": ents, "relationships": rels, "commit": side.get("commit")}


def _kind(e: dict) -> str:
    return f"{e.get('entity_type') or e.get('type_code') or 'entity':<24}"


def _short(v, n: int = 50) -> str:
    s = "" if v is None else str(v)
    return s if len(s) <= n else s[: n - 1] + "..."


def changes(before: dict | None, after: dict) -> list[str]:
    """What changed between two snapshots, one line each; the first time, what the model holds."""
    if before is None:
        by: dict[str, int] = {}
        for e in after["entities"].values():
            k = e.get("entity_type") or e.get("type_code") or "entity"
            by[k] = by.get(k, 0) + 1
        return ([f"  holds {len(after['entities'])} entities and {len(after['relationships'])} relationships:"]
                + [f"    {n:>4}  {k}" for k, n in sorted(by.items())])
    out = []
    b, a = before["entities"], after["entities"]
    for g, e in a.items():
        if g not in b:
            out.append(f"  + {_kind(e)} {e.get('name')}")
            continue
        old = b[g]
        if old.get("name") != e.get("name"):
            out.append(f"  ~ {_kind(e)} {old.get('name')}: name -> {e.get('name')}")
        if (old.get("description") or "") != (e.get("description") or ""):
            out.append(f"  ~ {_kind(e)} {e.get('name')}: description '{_short(old.get('description'))}' -> '{_short(e.get('description'))}'")
        if (old.get("status") or "") != (e.get("status") or ""):
            out.append(f"  ~ {_kind(e)} {e.get('name')}: status {old.get('status')} -> {e.get('status')}")
        ov, nv = old.get("values") or {}, e.get("values") or {}
        for code in sorted(set(ov) | set(nv)):
            if ov.get(code) != nv.get(code):
                out.append(f"  ~ {_kind(e)} {e.get('name')}: {code} {_short(ov.get(code))} -> {_short(nv.get(code))}")
    for g, e in b.items():
        if g not in a:
            out.append(f"  - {_kind(e)} {e.get('name')}")
    br, ar = before["relationships"], after["relationships"]
    for g, r in ar.items():
        if g not in br:
            out.append(f"  + {r.get('relationship_type') or r.get('type_code')}: {r.get('source_name')} -> {r.get('target_name')}")
    for g, r in br.items():
        if g not in ar:
            out.append(f"  - {r.get('relationship_type') or r.get('type_code')}: {r.get('source_name')} -> {r.get('target_name')}")
    return out or ["  (sent again, nothing in its entities or relationships changed: its metamodel or views did)"]


def randomise(model_zip: bytes, rng: random.Random) -> tuple[bytes, str]:
    """One entity changed at random: a number it holds moved up or down 5 to 25%, else its description set to a random
    value. Returns the new file and what was changed (pure but for rng)."""
    z = zipfile.ZipFile(io.BytesIO(model_zip))
    members = {n: z.read(n) for n in z.namelist()}
    side = json.loads(members["restore/side.json"])
    ents = side["snapshot"]["entities"]
    pool = list(ents.values()) if isinstance(ents, dict) else list(ents)
    if not pool:
        raise RuntimeError("the model has no entities to change: choose one with entities")
    e = rng.choice(pool)
    numbers = [(k, v) for k, v in (e.get("values") or {}).items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if numbers:
        code, old = rng.choice(numbers)
        factor = 1 + rng.choice((-1, 1)) * rng.uniform(0.05, 0.25)
        new = round(old * factor) if isinstance(old, int) else round(old * factor, 2)
        if new == old:
            new = old + 1
        e["values"][code] = new
        what = f"{e.get('entity_type') or e.get('type_code')} {e.get('name')}: {code} {old} -> {new}"
    else:
        old = e.get("description") or ""
        new = f"Set by eax sync-demo at {now()}: {rng.choice(WORDS)} {rng.randint(100, 999)}"
        e["description"] = new
        what = f"{e.get('entity_type') or e.get('type_code')} {e.get('name')}: description '{_short(old, 30)}' -> '{new}'"
    members["restore/side.json"] = json.dumps(side, ensure_ascii=False).encode("utf-8")
    info = json.loads(members["backup.json"])
    info["why"] = "eax sync-demo: a random value"
    info.pop("files", None)                      # the members' fingerprint: no longer the same, and not read on restore
    members["backup.json"] = json.dumps(info, indent=2, ensure_ascii=False).encode("utf-8")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
        for n, b in members.items():
            out.writestr(n, b)
    return buf.getvalue(), what


def key_id(key: str) -> str:
    """The pairing a key opens (eaxp_<its id, 32 hex>_<random>), as EA Explorer reads it; "" when it is not a key."""
    parts = (key or "").strip().split("_")
    try:
        return str(uuid.UUID(parts[1])) if len(parts) >= 3 and parts[0] == "eaxp" else ""
    except ValueError:
        return ""


# ---------------------------------------------------------------- choosing
def models() -> list[dict]:
    """The models of this installation the demonstration can use, read from its API."""
    return helper("models").get("models") or []


def find_model(name: str) -> dict:
    """The model with this name, or an error naming the models there are."""
    ms = models()
    hit = [m for m in ms if m["name"].lower() == name.lower()] or [m for m in ms if name.lower() in m["name"].lower()]
    if not hit:
        raise SystemExit(f"No model called '{name}'. The models: {', '.join(m['name'] for m in ms)[:600]}")
    if len(hit) > 1 and hit[0]["name"].lower() != name.lower():
        raise SystemExit(f"'{name}' matches more than one model: {', '.join(m['name'] for m in hit)}: give its whole name.")
    return hit[0]


def pick_model(question: str, default: str = "") -> dict:
    """Asks which model to use, offering the default; the model chosen."""
    ms = [m for m in models() if m["entities"]]
    for i, m in enumerate(ms, 1):
        say(f"    {i:>2}. {m['name']} ({m['entities']} entities)")
    got = ask(question, default)
    if got.isdigit() and 1 <= int(got) <= len(ms):
        return ms[int(got) - 1]
    return find_model(got)


def load_config() -> dict:
    """The demonstration's settings kept from last time (work/sync-demo), or none."""
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save_config(c: dict) -> None:
    """Keeps the demonstration's settings for next time (work/sync-demo)."""
    WORK.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(c, indent=1), encoding="utf-8")      # the model's name only: never a key


# ---------------------------------------------------------------- out: EA Explorer to the utility
def show_batch(sink: Sink, b: dict, last: dict) -> None:
    """Shows what a batch received from the paired site changed, against the one before."""
    say(f"{now()}  batch {b['seq']} from {b.get('site') or 'EA Explorer'}: "
        f"{'every SHA-256 right' if b['ok'] else 'PROBLEMS: ' + '; '.join(b['bad'])}")
    z = zipfile.ZipFile(io.BytesIO((sink.folder / f"{b['seq']:08d}.zip").read_bytes()))
    for it in json.loads(z.read("batch.json")).get("items") or []:
        if it.get("kind") != "model":
            say(f"  {it.get('kind')}: {it.get('name')}")
            continue
        snap = snapshot_of(z.read(it["file"]))
        say(f"  model {it.get('name')} (commit {snap.get('commit')}):")
        for line in changes(last.get(it["id"]), snap):
            say(line)
        last[it["id"]] = snap


def run_out(a) -> int:
    """sync-demo out: listens as the other site, shows the key to pair with and each change this site sends."""
    say("eax sync-demo out: EA Explorer -> this utility. Ctrl+C ends it.")
    rk = remote_key()
    if rk != "set":
        say(f"  EAX_REMOTE_SECRET_KEY: {rk}")
    crt, key, pin = certificate()
    sink = Sink(a.port, crt, key, WORK / "received")
    try:
        sink.start()
    except OSError as exc:
        raise SystemExit(f"Port {a.port} is in use ({exc}): choose another with --port.") from exc
    say(f"  Listening on port {a.port}.")
    say("")
    say("  On EA Explorer: System Admin > Running > Site pairings > Pair with a site:")
    say("      Name:                        anything, for example: demo on this laptop")
    say(f"      The other site's address:    https://localhost:{a.port}")
    say(f"      Pairing key:                 {sink.key}")
    say("      What is sent:                Content sync")
    say("      What:                        the entire site, or the models you choose")
    say(f"      The other site's certificate: press Read; it shows {pin[:16]}...: if it matches, tick It matches: trust it")
    say("      Save, then press Sync now on the pairing.")
    say("  (The key is shown here only, and works only while this runs.)")
    say("")
    say("  Waiting for EA Explorer...")
    shown, last, next_push = 0, {}, 0.0
    try:
        while True:
            if sink.sender and shown == 0 and not sink.received and not getattr(sink, "_said", False):
                say(f"{now()}  paired with '{sink.sender.get('name')}' (EA Explorer {sink.sender.get('version')}). Press Sync now.")
                sink._said = True                  # noqa: SLF001 - said once
            while shown < len(sink.received):
                show_batch(sink, sink.received[shown], last)
                shown += 1
                if shown == 1:
                    say(f"  From now on, change anything in {'these models' if len(last) > 1 else 'the model'} on EA "
                        f"Explorer and commit: it shows here within {a.push_every} seconds.")
            if sink.sender and time.monotonic() >= next_push:
                next_push = time.monotonic() + a.push_every
                try:                              # what changed, sent now (as the automatic sync does, but every few seconds)
                    helper("send-changed-peer", sink.pairing)
                except Exception as exc:  # noqa: BLE001 - shown, the demo goes on
                    say(f"{now()}  asking EA Explorer to send what changed failed: {str(exc)[:200]}")
            time.sleep(1)
    except KeyboardInterrupt:
        say("\nEnded. Remove the pairing on Site pairings (or eax sync-demo clean).")
        return 0
    finally:
        sink.stop()


# ---------------------------------------------------------------- in: the utility to EA Explorer
def run_in(a) -> int:
    """sync-demo in: sends random values into a model of this site as the other site would, and shows them arrive."""
    say("eax sync-demo in: this utility -> EA Explorer. Ctrl+C ends it.")
    rk = remote_key()
    if rk != "set":
        say(f"  EAX_REMOTE_SECRET_KEY: {rk}")
    say("  On EA Explorer: System Admin > Running > Site pairings > Make a key (any name), and copy it.")
    key = ""
    while not key_id(key):
        key = ask("  Paste the key here")
        if not key_id(key):
            say("  That is not a pairing key (it starts with eaxp_): copy it again.")
    pid = key_id(key)
    c = load_config()
    model = find_model(a.into) if a.into else pick_model("  Which model gets the random values (number or name)", c.get("in_model", ""))
    save_config({**c, "in_model": model["name"]})
    src = Source(site_url(), key)
    code, ans = src.hello()
    if code != 200:
        raise SystemExit(f"EA Explorer did not take the key: {code} {ans.get('message') or ans}")
    helper("accept-id", pid, "auto" if a.commit == "itself" else "manual")
    say(f"{now()}  paired and accepted (as Accept on Site pairings does); the values go to '{model['name']}'.")
    say(f"  Open '{model['name']}' on EA Explorer: a value changes every {a.every} seconds.")
    code, ans = src.status()
    seq, sent, rng = int(ans.get("last_seq") or 0), 0, random.Random(a.seed)
    try:
        while not a.count or sent < a.count:
            try:
                got = helper("model-file", model["id"])     # the model as it is now: only the one value differs
                data, what = randomise(base64.b64decode(got["file"]), rng)
                code, ans = src.batch(seq + 1, batch_of([({"kind": "model", "id": model["id"], "name": model["name"]}, data)]))
                if code == 409 and ans.get("expect"):     # EA Explorer expects another number: from there
                    seq = int(ans["expect"]) - 1
                    continue
                if code != 200:
                    say(f"{now()}  EA Explorer answered {code}: {ans.get('message') or ans}")
                else:
                    seq += 1
                    sent += 1
                    if a.commit == "now":
                        cm = helper("commit-id", pid, str(seq))
                        how = "committed" if cm.get("status") == "committed" else f"not committed: {cm.get('error') or cm.get('failed')}"
                    else:
                        how = "EA Explorer commits it by itself within the minute"
                    say(f"{now()}  -> {what}  ({how})")
            except Exception as exc:  # noqa: BLE001 - shown, the demo goes on
                say(f"{now()}  sending failed: {str(exc)[:300]}")
            time.sleep(a.every)
        say(f"{sent} values sent.")
        return 0
    except KeyboardInterrupt:
        say("\nEnded. Remove the pairing on Site pairings (or eax sync-demo clean).")
        return 0


def clean() -> int:
    """Removes what the demonstration made: its settings, its received batches and its pairing."""
    out = helper("demo-pairings")
    for p in out.get("pairings") or []:
        helper("remove", p["name"])
        say(f"Removed the pairing '{p['name']}' ({p['side']}).")
    say("Done. The values the demo sent stay in the model (each commit is in its change log).")
    return 0


def main(argv: list[str]) -> int:
    """eax sync-demo: site pairing shown live; its exit code."""
    ap = argparse.ArgumentParser(prog="eax sync-demo", description=__doc__.split("\n\n")[0])
    ap.add_argument("mode", nargs="?", default="", choices=["", "out", "in", "clean"])
    ap.add_argument("--port", type=int, default=8080, help="out: the port the utility listens on")
    ap.add_argument("--push-every", type=int, default=10, help="out: send what changed every N seconds")
    ap.add_argument("--into", default="", help="in: the model that gets the random values (else asked; the last kept)")
    ap.add_argument("--every", type=int, default=15, help="in: a random value every N seconds")
    ap.add_argument("--count", type=int, default=0, help="in: stop after N values (0: until Ctrl+C)")
    ap.add_argument("--commit", default="now", choices=["now", "itself"],
                    help="in: commit each at once (now), or let EA Explorer commit by itself within the minute")
    ap.add_argument("--seed", type=int, default=None, help="in: the same random values every time")
    a = ap.parse_args(argv)
    mode = a.mode or ask("eax sync-demo: out (EA Explorer -> this utility) or in (this utility -> EA Explorer)", "out")
    if mode == "clean":
        return clean()
    if mode == "out":
        return run_out(a)
    if mode == "in":
        return run_in(a)
    raise SystemExit("out, in or clean")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
