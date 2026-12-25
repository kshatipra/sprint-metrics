"""Reads the board export: one file with the sprints, one with the work items."""

import csv
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Sprint:
    name: str
    start: date
    end: date  # the last day, included


@dataclass(frozen=True)
class Item:
    title: str
    points: int
    sprint: str          # empty if it is still in the backlog
    added: date | None   # when it was put into the sprint
    started: date | None
    done: date | None


def _day(text: str) -> date | None:
    return date.fromisoformat(text) if text else None


def read_sprints(path: str) -> list[Sprint]:
    with open(path, newline="", encoding="utf-8") as file:
        sprints = [Sprint(row["name"], date.fromisoformat(row["start"]), date.fromisoformat(row["end"]))
                   for row in csv.DictReader(file)]
    return sorted(sprints, key=lambda sprint: sprint.start)


def read_items(path: str, sprints: list[Sprint]) -> list[Item]:
    names = {sprint.name for sprint in sprints}
    items = []
    with open(path, newline="", encoding="utf-8") as file:
        # Line 1 is the header, so the items start in line 2.
        for line, row in enumerate(csv.DictReader(file), start=2):
            item = Item(row["title"], int(row["points"]), row["sprint"],
                        _day(row["added"]), _day(row["started"]), _day(row["done"]))
            if item.sprint and item.sprint not in names:
                raise ValueError(f"line {line}: unknown sprint {item.sprint!r}")
            if item.sprint and item.added is None:
                raise ValueError(f"line {line}: is in a sprint but has no 'added' date")
            if item.done and (item.started is None or item.done < item.started):
                raise ValueError(f"line {line}: done without or before being started")
            items.append(item)
    return items
