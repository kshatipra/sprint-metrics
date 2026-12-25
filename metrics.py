"""The calculations. Nothing here reads files or draws."""

import math
from dataclasses import dataclass
from datetime import date, timedelta
from statistics import median

from board import Item, Sprint


@dataclass(frozen=True)
class SprintResult:
    name: str
    planned: int      # points in the sprint on its first day
    added_later: int  # points that came in after the first day
    done: int         # points finished by the last day


def sprint_result(sprint: Sprint, items: list[Item]) -> SprintResult:
    own = [item for item in items if item.sprint == sprint.name]
    return SprintResult(
        sprint.name,
        planned=sum(item.points for item in own if item.added <= sprint.start),
        added_later=sum(item.points for item in own if item.added > sprint.start),
        done=sum(item.points for item in own if item.done and item.done <= sprint.end),
    )


def working_days(start: date, end: date) -> list[date]:
    days = [start + timedelta(days=n) for n in range((end - start).days + 1)]
    return [day for day in days if day.weekday() < 5]


def burndown(sprint: Sprint, items: list[Item]) -> list[tuple[date, int]]:
    """Points left at the end of each working day. Goes up when work is added."""
    own = [item for item in items if item.sprint == sprint.name]
    return [(day, sum(item.points for item in own
                      if item.added <= day and not (item.done and item.done <= day)))
            for day in working_days(sprint.start, sprint.end)]


def cycle_times(items: list[Item]) -> list[int]:
    """Days from start to done for each finished item. Started and done on one day counts as 1."""
    return sorted((item.done - item.started).days + 1 for item in items if item.done)


def percentile(values: list[int], percent: float) -> int:
    """The smallest value that at least this share of all values does not exceed."""
    return sorted(values)[max(0, math.ceil(len(values) * percent / 100) - 1)]


@dataclass(frozen=True)
class Forecast:
    points_left: int
    best: int   # sprints needed at the best recent speed
    worst: int  # sprints needed at the slowest recent speed


def forecast(results: list[SprintResult], items: list[Item]) -> Forecast | None:
    """How many more sprints the open work takes, from the last three sprints."""
    speeds = [result.done for result in results[-3:]]
    left = sum(item.points for item in items if not item.done)
    if not speeds or min(speeds) == 0:
        return None  # with a speed of zero there is no sensible answer
    return Forecast(left, best=math.ceil(left / max(speeds)), worst=math.ceil(left / min(speeds)))


def summary(sprints: list[Sprint], items: list[Item]) -> str:
    results = [sprint_result(sprint, items) for sprint in sprints]
    lines = ["sprint       planned  added later  done"]
    lines += [f"{r.name:12} {r.planned:7}  {r.added_later:11}  {r.done:4}" for r in results]
    speeds = [r.done for r in results[-3:]]
    if speeds:
        lines += ["", f"velocity (average of the last {len(speeds)}): {sum(speeds) / len(speeds):.1f} points"]
    if times := cycle_times(items):
        lines.append(f"cycle time: half of the items took {median(times):g} days or less, "
                     f"85 % took {percentile(times, 85)} or less")
    if guess := forecast(results, items):
        lines.append(f"forecast: {guess.points_left} points left, "
                     f"about {guess.best} to {guess.worst} more sprints")
    return "\n".join(lines)
