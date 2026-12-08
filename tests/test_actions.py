import pytest

from actions import ACTIONS, action_context


@pytest.mark.parametrize(("hvi", "canopy", "median"), [(None, 10, 20), (5, None, 20), (5, 10, None)])
def test_missing_values_cannot_trigger_a_priority_signal(hvi, canopy, median):
    assert "unavailable" in action_context(hvi, canopy, median)


def test_context_uses_the_existing_strict_below_median_rule():
    assert "below the NYC reference median" in action_context(4, 19.66, 19.67)
    assert "below the NYC reference median" not in action_context(5, 19.67, 19.67)
    assert "below the NYC reference median" not in action_context(3, 5, 19.67)


def test_every_action_has_prerequisites_people_and_an_official_source():
    assert len(ACTIONS) == 4
    for title, description, checks, people, label, url in ACTIONS:
        assert all((title, description, checks, people, label))
        assert url.startswith("https://") and ("nyc.gov/" in url or "nycgovparks.org/" in url)
