"""D1080, reverted (owner, 3 Dec 2026, 06:29: "ok then revert back to previous config in laptop mode"): the laptop's
config template keeps the workers it had before: the API and the library and views services at the defaults in
entrypoint.sh (two workers each, with threads, D943), and two web workers for Documents."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def _values(name: str) -> dict[str, str]:
    out = {}
    for line in (REPO / "deploy" / "templates" / name).read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            out[key.strip()] = value.strip()
    return out


def test_the_laptop_keeps_its_earlier_workers():
    laptop = _values("eaexplorer.laptop.env")
    for name in ("EAX_API_WORKERS", "EAX_API_THREADS", "EAX_SERVICE_WORKERS", "EAX_SERVICE_THREADS"):
        assert name not in laptop, name
    assert laptop["EAX_MAYAN_WEB_WORKERS"] == "2" and laptop["EAX_MAYAN_WORKER_CONCURRENCY"] == "1"


def test_the_defaults_are_two_workers_with_threads():
    entry = (REPO / "services" / "api" / "entrypoint.sh").read_text(encoding="utf-8")
    assert '--workers "${EAX_API_WORKERS:-2}"' in entry and '--threads "${EAX_API_THREADS:-8}"' in entry
    assert '--workers "${EAX_SERVICE_WORKERS:-2}"' in entry and '--threads "${EAX_SERVICE_THREADS:-4}"' in entry
