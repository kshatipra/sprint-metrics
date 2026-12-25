from datetime import date

import pytest

import metrics
from board import Item, Sprint, read_items, read_sprints

SPRINT = Sprint("S1", date(2026, 3, 2), date(2026, 3, 6))  # Monday to Friday


def day(number):
    return date(2026, 3, number)


def item(points, added=2, started=None, done=None):
    return Item("x", points, "S1", day(added), started and day(started), done and day(done))


def test_sprint_result_separates_later_work():
    items = [item(5, started=2, done=3), item(3), item(2, added=4, started=4, done=5)]
    assert metrics.sprint_result(SPRINT, items) == metrics.SprintResult("S1", planned=8, added_later=2, done=7)


def test_work_finished_after_the_sprint_does_not_count():
    assert metrics.sprint_result(SPRINT, [item(5, started=6, done=9)]).done == 0


def test_burndown_goes_up_when_work_is_added():
    items = [item(5, started=2, done=3), item(2, added=4)]
    assert [points for _, points in metrics.burndown(SPRINT, items)] == [5, 0, 2, 2, 2]


def test_burndown_leaves_out_the_weekend():
    long_sprint = Sprint("S1", day(2), day(13))
    assert len(metrics.burndown(long_sprint, [])) == 10


def test_cycle_time_counts_the_first_day():
    assert metrics.cycle_times([item(1, started=2, done=2), item(1, started=2, done=4), item(1)]) == [1, 3]


def test_percentile():
    assert metrics.percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 85) == 9
    assert metrics.percentile([4], 85) == 4


def test_forecast_uses_the_last_three_sprints():
    results = [metrics.SprintResult("", 0, 0, done) for done in (100, 10, 20, 10)]
    assert metrics.forecast(results, [item(30)]) == metrics.Forecast(30, best=2, worst=3)


def test_no_forecast_when_a_sprint_finished_nothing():
    assert metrics.forecast([metrics.SprintResult("", 5, 0, 0)], [item(5)]) is None


HEADER = "title,points,sprint,added,started,done\n"


@pytest.mark.parametrize("row, message", [
    ("a,1,S9,2026-03-02,,", "unknown sprint"),
    ("a,1,S1,,,", "no 'added' date"),
    ("a,1,S1,2026-03-02,,2026-03-03", "before being started"),
])
def test_mistakes_in_the_file_are_reported(tmp_path, row, message):
    path = tmp_path / "items.csv"
    path.write_text(HEADER + row)
    with pytest.raises(ValueError, match=f"line 2: .*{message}"):
        read_items(path, [SPRINT])


def test_example_files():
    sprints = read_sprints("example/sprints.csv")
    items = read_items("example/items.csv", sprints)
    assert [metrics.sprint_result(sprint, items).done for sprint in sprints] == [19, 15, 8, 19]
