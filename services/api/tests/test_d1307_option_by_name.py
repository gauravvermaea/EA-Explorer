"""D1307: a drop-down step picks the model named, not one whose name begins the same.

The full test of 27 Dec 2026 (owner, 18:18: "isnt this fixed"; "fix it"): "model copies", step 47, "Delete the model" stayed
disabled. The Delete wizard had been run on "<copy> metamodel": D1289 matched the whole choice exactly, but each choice ends
with the model's kind ("<name> (Enterprise model)"), so it never matched and the step fell back to the start of the name.
What can be abused: nothing; a test step only, which now cannot run a wizard on another model than the one it names.
"""
from __future__ import annotations

from eax.testing import ui_flows as F

COPY = "self_test_90374204e04d copy super-admin"
OPTS = ["Choose a model…", f"{COPY} metamodel (Metamodel)", f"{COPY} (Enterprise model)", f"{COPY} split (Enterprise model)"]


def test_the_name_before_its_kind_wins_over_a_longer_name_listed_first():
    assert F.option_named(OPTS, COPY) == f"{COPY} (Enterprise model)"


def test_the_case_and_spaces_do_not_matter():
    assert F.option_named(OPTS, f"  {COPY.upper()} ") == f"{COPY} (Enterprise model)"


def test_an_exact_choice_first():
    assert F.option_named(["Application", "Application Component"], "Application") == "Application"
    assert F.option_named(["Application Component", "Application"], "Application") == "Application"


def test_a_version_label_before_the_kind():
    opts = [f"{COPY} metamodel v1 (Metamodel)", f"{COPY} v2 (Enterprise model)"]
    assert F.option_named(opts, COPY) == f"{COPY} v2 (Enterprise model)"


def test_archived_or_frozen_after_the_kind():
    opts = [f"{COPY} metamodel (Metamodel, archived)", f"{COPY} (Enterprise model, archived)"]
    assert F.option_named(opts, COPY) == f"{COPY} (Enterprise model, archived)"


def test_the_start_of_a_name_only_when_nothing_better():
    assert F.option_named(["Claims Platform (Application)"], "Claims") == "Claims Platform (Application)"
    assert F.option_named(["Billing (Application)"], "Claims") is None


def test_the_split_is_not_taken_for_the_copy():
    assert F.option_named([f"{COPY} split (Enterprise model)", f"{COPY} (Enterprise model)"], COPY) == f"{COPY} (Enterprise model)"


def test_the_step_uses_it():
    import inspect
    assert "option_named(opts, s[\"option\"])" in inspect.getsource(F)
