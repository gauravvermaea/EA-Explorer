"""D1388: the backup and restore test waits, before a backup, for the files Documents is still storing (the self-test of
1 Jan 2027, S7: B2 was taken while the test's document's file was still being stored, so the document restored with no
file and answered "still storing this file" for the whole 30-minute wait)."""

import inspect

from eax.testing import backup_restore as BR


def test_a_document_with_no_stored_file_is_waited_for():
    files = {1: {"file_id": 9}, 2: {"file_id": None}, 3: {}}
    assert BR.storing([1, 2, 3], latest=lambda d: files[d]) == ["2 document files being stored by Documents"]
    assert BR.storing([1], latest=lambda d: files[d]) == []
    assert BR.storing([], latest=lambda d: files[d]) == []


def test_documents_not_answering_is_not_waited_for():
    def gone(d):
        raise RuntimeError("Documents did not answer")
    assert BR.storing([1, 2], latest=gone) == []


def test_busy_asks_about_the_recent_documents():
    src = inspect.getsource(BR.busy)
    assert "out += storing(recent)" in src and "modified_at > now() - interval '2 hours'" in src
