"""D1388: the pop-up sweep opens the run's drawn view (the self-test of 1 Jan 2027 skipped its pop-ups twice as "the page
did not open": the sweep waited for EA Explorer's header, and a drawn view is its own full-screen page, D411)."""

import inspect

from eax.testing import ui_popups as P


def test_a_drawn_views_own_page_counts_as_open():
    assert "drawn-full" in P.OPENED_JS and "EA Explorer" in P.OPENED_JS
    src = inspect.getsource(P)
    assert 'wait_for_selector("text=EA Explorer"' not in src
    assert src.count("opened_page(page)") >= 2


def test_it_waits_with_the_pages_own_check():
    calls = []

    class Page:
        def wait_for_function(self, js, timeout):
            calls.append((js, timeout))
    P.opened_page(Page(), timeout=5)
    assert calls == [(P.OPENED_JS, 5)]
