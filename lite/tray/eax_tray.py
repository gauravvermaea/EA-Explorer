"""EA Explorer Lite's system tray app (Release 16, R27.9 and R27.13; D1078, D1083).

Owner, 3 Dec 2026, 06:42: "I like this executable thing which they can start and something appears in system tray";
07:07: "I like the backup option from the tray". A small program: an icon in the system tray whose colour says whether
EA Explorer Lite is running, and a menu:

  Open EA Explorer          https://localhost/ in the browser (also a double click on the icon)
  Start / Stop              eax up / eax down
  Back up now               eax backup tray: the whole of Lite (its databases, documents and settings)
  Restore…                  pick a backup; eax restore <name> --what full --yes
  Backup folder…            where backups go (EAX_BACKUP_DIR): a OneDrive, Google Drive or Dropbox folder takes them
                            off this computer; EA Explorer is restarted to use it
  Daily backup              on: every day at 12:30, the last 10 kept (Backups' own schedule, set through the API)
  Check it works            eax status problems, in a window
  Start with Windows        a shortcut in this user's Startup folder
  Quit                      the tray app only; EA Explorer keeps running

It runs eax underneath (eax.ps1 in the installation's folder), so it does nothing the command line cannot do. It never
asks for, shows or logs a password: Lite has no sign-in, and the API's token for Lite's one person (GET
/api/v1/lite/session) is read when needed and kept in memory only. Its own log: work/logs/tray.log.

Built into one executable with build-tray.ps1 (PyInstaller). Written, not run (D1073).
"""

from __future__ import annotations

import json
import logging
import os
import re
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

URL = "https://localhost/"
DAILY = {"enabled": True, "cron": "30 12 * * *", "tag": "daily", "keep": 10, "warn_after_hours": 48,
         "accept_maintenance": True}     # owner: the last 10 kept (D1083); midday, when a desktop is on
POLL_SECONDS = 15
STARTUP_NAME = "EA Explorer Lite.cmd"
log = logging.getLogger("eax-tray")


# ---------------------------------------------------------------- the installation's folder and its config file

def find_root(start: Path | None = None) -> Path:
    """The installation's folder: EAX_LITE_HOME, else the first folder at or above this program that holds eax.ps1."""
    given = os.environ.get("EAX_LITE_HOME")
    if given and (Path(given) / "eax.ps1").exists():
        return Path(given)
    here = Path(start or (sys.executable if getattr(sys, "frozen", False) else __file__)).resolve()
    for folder in [here, *here.parents]:
        if (folder / "eax.ps1").exists():
            return folder
    raise FileNotFoundError("EA Explorer Lite's folder (with eax.ps1) was not found: set EAX_LITE_HOME.")


def env_file(root: Path) -> Path:
    return root / "work" / "eaexplorer.env"


def read_setting(text: str, key: str, default: str = "") -> str:
    """A setting's value in a config file's text (pure)."""
    m = re.search(rf"(?m)^{re.escape(key)}=(.*)$", text)
    return m.group(1).strip() if m else default


def with_setting(text: str, key: str, value: str) -> str:
    """The config file's text with one setting changed, or added at its end (pure). Values with a line break are refused."""
    if "\n" in value or "\r" in value:
        raise ValueError("a setting is one line")
    line = f"{key}={value}"
    if re.search(rf"(?m)^{re.escape(key)}=", text):
        return re.sub(rf"(?m)^{re.escape(key)}=.*$", lambda _m: line, text)
    return text.rstrip("\n") + f"\n{line}\n"


def is_lite(root: Path) -> bool:
    f = env_file(root)
    return f.exists() and read_setting(f.read_text(encoding="utf-8"), "EAX_DEPLOYMENT") == "lite"


# ---------------------------------------------------------------- eax underneath

def eax_command(root: Path, args: list[str]) -> list[str]:
    """The command line that runs eax with these arguments (pure): PowerShell on Windows, eax.sh elsewhere."""
    if os.name == "nt":
        return ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(root / "eax.ps1"), *args]
    return ["bash", str(root / "eax.sh"), *args]


def run_eax(root: Path, args: list[str], timeout: int = 3600) -> tuple[int, str]:
    """Runs eax and returns its exit code and output, with no window of its own; written to the tray's log."""
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    log.info("eax %s", " ".join(args))
    try:
        done = subprocess.run(eax_command(root, args), cwd=root, capture_output=True, text=True, timeout=timeout,
                              creationflags=flags, env={**os.environ, "EAX_NONINTERACTIVE": "1"})
    except subprocess.TimeoutExpired:
        return 124, f"eax {' '.join(args)} did not finish within {timeout // 60} minutes."
    out = (done.stdout or "") + (done.stderr or "")
    log.info("eax %s ended with %s", " ".join(args), done.returncode)
    return done.returncode, out


# ---------------------------------------------------------------- the API, as Lite's one person

def tls_context(root: Path) -> ssl.SSLContext:
    """Trusts the installation's own certificate authority (work/data/tls/ca.crt), else the computer's."""
    ca = root / "work" / "data" / "tls" / "ca.crt"
    return ssl.create_default_context(cafile=str(ca)) if ca.exists() else ssl.create_default_context()


def _call(root: Path, method: str, path: str, body: dict | None = None, token: str | None = None, timeout: int = 15):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(URL.rstrip("/") + path, data=data, method=method,
                                 headers={"Content-Type": "application/json",
                                          **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, context=tls_context(root), timeout=timeout) as r:
        raw = r.read()
    return json.loads(raw) if raw else {}


def session_token(root: Path) -> str | None:
    """Lite's one person's token, or None when EA Explorer is not answering (never logged)."""
    try:
        return _call(root, "GET", "/api/v1/lite/session").get("token")
    except (urllib.error.URLError, OSError, ValueError):
        return None


def api(root: Path, method: str, path: str, body: dict | None = None):
    token = session_token(root)
    if not token:
        raise RuntimeError("EA Explorer Lite is not running: Start it first.")
    return _call(root, method, path, body, token)


def running(root: Path) -> bool:
    """Whether EA Explorer Lite answers (its sign-in for Lite's person answers only when the API is up)."""
    return session_token(root) is not None


def backup_names(listing: dict) -> list[str]:
    """The whole-installation backups to restore from, newest first, only those that finished well (pure), from GET
    /api/v1/admin/backups (its "infrastructure" holds the operations helper's list, under "infrastructure" again)."""
    infra = listing.get("infrastructure") or {}
    rows = infra.get("infrastructure", []) if isinstance(infra, dict) else infra
    good = [r for r in rows if isinstance(r, dict) and r.get("name") and r.get("status") == "ok"]
    return [r["name"] for r in sorted(good, key=lambda r: str(r.get("created") or r["name"]), reverse=True)]


# ---------------------------------------------------------------- start with Windows

def startup_folder() -> Path:
    return Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"


def startup_script(exe: str) -> str:
    """The Startup folder's one-line script that starts the tray app at sign-in (pure)."""
    return f'@echo off\r\nstart "" "{exe}"\r\n'


def starts_with_windows() -> bool:
    return (startup_folder() / STARTUP_NAME).exists()


def set_start_with_windows(on: bool) -> None:
    f = startup_folder() / STARTUP_NAME
    if on:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(startup_script(sys.executable if getattr(sys, "frozen", False) else sys.argv[0]), encoding="utf-8")
    elif f.exists():
        f.unlink()


# ---------------------------------------------------------------- small windows (tkinter, in the program itself)

def show_text(title: str, text: str) -> None:
    import tkinter as tk
    from tkinter import scrolledtext
    w = tk.Tk()
    w.title(title)
    box = scrolledtext.ScrolledText(w, width=110, height=32, font=("Consolas", 9))
    box.insert("1.0", text or "(nothing)")
    box.configure(state="disabled")
    box.pack(fill="both", expand=True)
    tk.Button(w, text="Close", command=w.destroy).pack(pady=6)
    w.mainloop()


def ask_yes(title: str, question: str) -> bool:
    import tkinter as tk
    from tkinter import messagebox
    r = tk.Tk()
    r.withdraw()
    try:
        return bool(messagebox.askyesno(title, question, parent=r))
    finally:
        r.destroy()


def pick(title: str, prompt: str, choices: list[str]) -> str | None:
    import tkinter as tk
    w = tk.Tk()
    w.title(title)
    tk.Label(w, text=prompt, justify="left").pack(padx=10, pady=8, anchor="w")
    lb = tk.Listbox(w, width=70, height=min(12, max(3, len(choices))))
    for c in choices:
        lb.insert("end", c)
    if choices:
        lb.selection_set(0)
    lb.pack(padx=10)
    got: dict = {}

    def ok():
        sel = lb.curselection()
        got["v"] = choices[sel[0]] if sel else None
        w.destroy()

    tk.Button(w, text="Restore this one", command=ok).pack(side="left", padx=10, pady=8)
    tk.Button(w, text="Cancel", command=w.destroy).pack(side="right", padx=10, pady=8)
    w.mainloop()
    return got.get("v")


def choose_folder(title: str, start: str = "") -> str | None:
    import tkinter as tk
    from tkinter import filedialog
    r = tk.Tk()
    r.withdraw()
    try:
        return filedialog.askdirectory(title=title, initialdir=start or str(Path.home()), parent=r) or None
    finally:
        r.destroy()


# ---------------------------------------------------------------- the tray app

def icon_image(colour: str):
    """The tray icon, drawn here (no image file to ship): a rounded square in the state's colour with "EA"."""
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, 62, 62), radius=12, fill=colour)
    d.text((14, 20), "EA", fill="white")
    return img


COLOURS = {"running": "#1a7f37", "stopped": "#8c959f", "busy": "#bf8700"}


class Tray:
    def __init__(self, root: Path):
        self.root = root
        self.state = "stopped"
        self.busy = ""
        self.icon = None

    # each action runs in its own thread: the menu never waits
    def _do(self, what: str, fn) -> None:
        if self.busy:
            self.notify(f"Still {self.busy}: try again when it has finished.")
            return

        def work():
            self.busy = what
            self.refresh()
            try:
                fn()
            except Exception as exc:  # noqa: BLE001 - every failure is said, none stops the tray app
                log.exception("%s failed", what)
                self.notify(f"{what.capitalize()} did not work: {exc}")
            finally:
                self.busy = ""
                self.refresh()

        threading.Thread(target=work, daemon=True).start()

    def notify(self, text: str) -> None:
        log.info("said: %s", text)
        try:
            self.icon.notify(text, "EA Explorer Lite")
        except Exception:  # noqa: BLE001 - notifications are a courtesy
            pass

    def refresh(self) -> None:
        if not self.icon:
            return
        shown = "busy" if self.busy else self.state
        self.icon.icon = icon_image(COLOURS[shown])
        self.icon.title = f"EA Explorer Lite: {self.busy + '…' if self.busy else self.state}"
        self.icon.update_menu()

    def watch(self) -> None:
        while True:
            if not self.busy:
                was, self.state = self.state, ("running" if running(self.root) else "stopped")
                if was != self.state:
                    self.refresh()
            time.sleep(POLL_SECONDS)

    # ---- the menu's actions
    def open(self, *_a) -> None:
        if self.state != "running":
            self.notify("EA Explorer Lite is not running: choose Start.")
            return
        webbrowser.open(URL)

    def start(self, *_a) -> None:
        def go():
            code, out = run_eax(self.root, ["up", "--wait-all"])
            if code:
                show_text("EA Explorer Lite did not start", out[-20000:])
                return
            self.state = "running"
            self.notify("EA Explorer Lite is running.")
            webbrowser.open(URL)
        self._do("starting", go)

    def stop(self, *_a) -> None:
        def go():
            code, out = run_eax(self.root, ["down"])
            if code:
                show_text("EA Explorer Lite did not stop", out[-20000:])
                return
            self.state = "stopped"
            self.notify("EA Explorer Lite has stopped. Your data is kept.")
        self._do("stopping", go)

    def backup_now(self, *_a) -> None:
        def go():
            code, out = run_eax(self.root, ["backup", "tray"])
            if code:
                show_text("The backup did not work", out[-20000:])
                return
            self.notify("Backed up: the whole of EA Explorer Lite, into its backup folder.")
        self._do("backing up", go)

    def restore(self, *_a) -> None:
        def go():
            names = backup_names(api(self.root, "GET", "/api/v1/admin/backups"))
            if not names:
                self.notify("There is no backup to restore yet: choose Back up now first.")
                return
            name = pick("Restore EA Explorer Lite", "Pick the backup to go back to. Everything after it is replaced\n"
                        "(a backup of how it is now is taken first).", names)
            if not name or not ask_yes("Restore EA Explorer Lite", f"Go back to {name}?"):
                return
            code, out = run_eax(self.root, ["restore", name, "--what", "full", "--yes"])
            if code:
                show_text("The restore did not work", out[-20000:])
                return
            self.notify(f"Restored from {name}.")
        self._do("restoring", go)

    def backup_folder(self, *_a) -> None:
        def go():
            f = env_file(self.root)
            text = f.read_text(encoding="utf-8")
            folder = choose_folder("Where should EA Explorer Lite's backups go? (a OneDrive, Google Drive or Dropbox "
                                   "folder takes them off this computer)", read_setting(text, "EAX_BACKUP_DIR"))
            if not folder:
                return
            f.write_text(with_setting(text, "EAX_BACKUP_DIR", folder.replace("\\", "/")), encoding="utf-8", newline="\n")
            self.notify(f"Backups now go to {folder}. Restarting EA Explorer Lite to use it.")
            if self.state == "running":
                run_eax(self.root, ["down"])
                code, out = run_eax(self.root, ["up", "--wait-all"])
                if code:
                    show_text("EA Explorer Lite did not start again", out[-20000:])
        self._do("changing the backup folder", go)

    def daily_backup(self, *_a) -> None:
        def go():
            api(self.root, "PUT", "/api/v1/admin/backups/schedules/infrastructure", DAILY)
            self.notify("Daily backup on: every day at 12:30, the last 10 kept.")
        self._do("setting the daily backup", go)

    def check(self, *_a) -> None:
        self._do("checking", lambda: show_text("EA Explorer Lite: Check it works",
                                               run_eax(self.root, ["status"], timeout=300)[1]))

    def toggle_startup(self, *_a) -> None:
        set_start_with_windows(not starts_with_windows())
        self.refresh()

    def menu(self):
        import pystray
        item, sep = pystray.MenuItem, pystray.Menu.SEPARATOR
        idle = lambda _i: not self.busy                                         # noqa: E731
        return pystray.Menu(
            item("Open EA Explorer", self.open, default=True, enabled=lambda _i: self.state == "running"),
            item("Start", self.start, enabled=lambda _i: idle(_i) and self.state != "running"),
            item("Stop", self.stop, enabled=lambda _i: idle(_i) and self.state == "running"),
            sep,
            item("Back up now", self.backup_now, enabled=lambda _i: idle(_i) and self.state == "running"),
            item("Restore…", self.restore, enabled=lambda _i: idle(_i) and self.state == "running"),
            item("Backup folder…", self.backup_folder, enabled=idle),
            item("Daily backup (last 10 kept)", self.daily_backup, enabled=lambda _i: idle(_i) and self.state == "running"),
            sep,
            item("Check it works", self.check, enabled=idle),
            item("Start with Windows", self.toggle_startup, checked=lambda _i: starts_with_windows()),
            sep,
            item("Quit (EA Explorer keeps running)", lambda icon, _i: icon.stop()),
        )

    def run(self) -> None:
        import pystray
        self.icon = pystray.Icon("eax-lite", icon_image(COLOURS["stopped"]), "EA Explorer Lite", self.menu())
        threading.Thread(target=self.watch, daemon=True).start()
        self.icon.run()


def main() -> int:
    root = find_root()
    (root / "work" / "logs").mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=root / "work" / "logs" / "tray.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    if not is_lite(root):
        show_text("EA Explorer Lite", f"{root} is not an EA Explorer Lite installation (EAX_DEPLOYMENT=lite in "
                  "work/eaexplorer.env). Install it with the Lite installer, or run eax init lite there.")
        return 1
    Tray(root).run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
