"""D1037 (owner, 1 Dec 2026, 07:44: "In the backup and restore ignore documents - C8 x2, C9 x2: project '28 documents
before, 175 after' documents can always be loaded later"): the backup cases compare a project without its documents and
their files; everything else of the project is still compared, and a project that is missing is still a failure."""
from eax.testing import backup_cases as bc


def _fp(documents=28, steps="s1", files="f1", file_count=28):
    return {"core": {"steps": steps, "documents": f"d{documents}", "stakeholders": "k"},
            "counts": {"steps": 3, "documents": documents, "stakeholders": 1},
            "all": {"steps": steps, "documents": f"d{documents}"}, "files": files, "file_count": file_count}


def test_a_different_number_of_documents_is_not_a_difference():
    assert bc.compare_projects(_fp(28, files="f28"), _fp(175, files="f175", file_count=175)) == []
    assert bc.compare_projects(_fp(28), _fp(175), whole=True) == []


def test_everything_else_is_still_compared():
    got = bc.compare_projects(_fp(steps="s1"), _fp(steps="s2"))
    assert got == ["steps: the same count (3), different content"]


def test_a_missing_project_is_still_a_failure():
    assert bc.compare_projects(_fp(), {"missing": True}) == ["the project is missing"]


def test_files_are_compared_only_when_asked():
    assert bc.compare_projects(_fp(files="a"), _fp(files="b")) == []
    assert bc.compare_projects(_fp(files="a"), _fp(files="b"), files=True) == ["the document files differ (28 before, 28 after)"]


def test_the_helper_does_not_compare_files_unless_asked():
    out = bc.compare({"kind": "project", "before": _fp(files="a"), "after": _fp(175, files="b")})
    assert out == {"differences": []}
