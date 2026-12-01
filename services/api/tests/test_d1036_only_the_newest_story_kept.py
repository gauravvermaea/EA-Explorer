"""D1036 (owner, 1 Dec 2026, 07:39: "Play the story should only keep last story video and screens"): when a story ends,
the story folder (pictures, story.json, captions and video) of every other run is removed, and of this run's videos only
story.webm stays; the Story tab offers only the newest run, and an older run's story says it was not kept."""
from pathlib import Path

from eax.testing import story

ROOT = Path(__file__).resolve().parents[3]


def _run(base: Path, name: str, story_files=("story.json", "001.jpg", "story.webm")) -> Path:
    run = base / name
    (run / story.FOLDER).mkdir(parents=True)
    for f in story_files:
        (run / story.FOLDER / f).write_bytes(b"x")
    (run / "report.html").write_text("kept", encoding="utf-8")
    return run


def test_the_older_stories_go_and_their_runs_stay(tmp_path):
    old1, old2 = _run(tmp_path, "20261129T000000Z"), _run(tmp_path, "20261130T000000Z")
    new = _run(tmp_path, "20261201T000000Z", ("story.json", "001.jpg", "story.webm", "d0f9fee5.webm"))
    (tmp_path / "backup-restore-20261201T035020Z").mkdir()
    gone = story.prune(new)
    assert gone == ["20261129T000000Z", "20261130T000000Z"]
    assert not (old1 / story.FOLDER).exists() and not (old2 / story.FOLDER).exists()
    assert (old1 / "report.html").read_text(encoding="utf-8") == "kept"            # only the story goes, not the run
    assert sorted(p.name for p in (new / story.FOLDER).iterdir()) == ["001.jpg", "story.json", "story.webm"]
    assert (tmp_path / "backup-restore-20261201T035020Z").is_dir()


def test_a_link_to_this_run_is_never_followed(tmp_path):
    new = _run(tmp_path, "20261201T000000Z")
    (tmp_path / "latest").symlink_to(new, target_is_directory=True)
    assert story.prune(new) == [] and (new / story.FOLDER / "story.json").exists()


def test_nothing_else_to_prune_is_fine(tmp_path):
    new = _run(tmp_path, "only")
    assert story.prune(new) == [] and (new / story.FOLDER / "story.webm").exists()
    assert story.prune(tmp_path / "no-such-run" / "x") == []


def test_the_run_prunes_after_saving_its_own():
    import inspect
    src = inspect.getsource(story.run)
    assert src.index("save(folder, data)") < src.index("gone = prune(folder)")


def test_the_tab_offers_only_the_newest_and_says_why():
    tab = (ROOT / "services/web/src/StoryTab.jsx").read_text(encoding="utf-8")
    assert "(runs || []).filter(hasStory).slice(0, 1)" in tab and "Only the newest" in tab
    api = (ROOT / "services/api/eax/api/platform_tests.py").read_text(encoding="utf-8")
    assert "has no story kept: only the newest story's pictures and video are kept" in api
