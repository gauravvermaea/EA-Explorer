"""D1034, superseded by D1037 (owner, 1 Dec 2026, 07:44: "In the backup and restore ignore documents ... documents can
always be loaded later"): the backup cases no longer wait for a project's repository to be built before fingerprinting it,
since its documents are not compared."""
import inspect

from eax.testing import backup_cases as bc


def test_the_start_no_longer_waits_for_the_documents():
    assert "wait_built" not in inspect.getsource(bc) and not hasattr(bc, "wait_built")
