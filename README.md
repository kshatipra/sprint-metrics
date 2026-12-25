# Sprint metrics

Agile teams work in sprints, short periods of usually two weeks. This script reads a sprint board that was exported as CSV and calculates the numbers a team looks at when it plans the next sprint.

Needs Python 3.12 or newer.

```
pip install -r requirements.txt
python main.py example/sprints.csv example/items.csv
```

```
sprint       planned  added later  done
Sprint 1          19            0    19
Sprint 2          13            2    15
Sprint 3          16            0     8
Sprint 4          21            3    19

velocity (average of the last 3): 14.0 points
cycle time: half of the items took 4 days or less, 85 % took 10 or less
forecast: 29 points left, about 2 to 4 more sprints
```

It also draws this picture:

![Burndown of sprint 4, and planned and done points of all sprints](docs/chart.png)

The example is an invented team that builds a booking app for test benches.

## What the numbers mean

- **Points** are the team's own estimate of how big a piece of work is.
- **Burndown** (left chart) shows how much is left each day. The jump on Monday the 20th is a bug fix that was added in the middle of the sprint.
- **Velocity** is how many points the team finishes per sprint.
- **Cycle time** is how many days an item takes from start to done. The 85 % value is useful for promises: most items are faster than that.
- **Forecast** is a range on purpose. It uses the best and the worst of the last three sprints, because a single date would sound more certain than it is.

In sprint 3 only 8 of 16 points were done, since the calendar view took until the Monday after. That is something to talk about in the retrospective: it could have been split into smaller items. The numbers can start this conversation, but they shouldn't be used to compare teams or people.

## Use your own board

Export the board as CSV and rename the columns to match the two files in `example/`. `added` is the day an item was put into the sprint. If a row makes no sense, such as done before started, the script stops and names the line.

## The code

`board.py` reads the files, `metrics.py` calculates, `main.py` prints and draws. Tests: `pytest`

An item that is finished after its sprint has ended doesn't count as done for any sprint, so the velocity is a bit too low then. Public holidays are treated as working days.
