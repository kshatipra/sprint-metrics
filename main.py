"""python main.py example/sprints.csv example/items.csv"""

import argparse

import matplotlib

matplotlib.use("Agg")  # draw into a file, no window needed
import matplotlib.pyplot as plt  # noqa: E402

import metrics  # noqa: E402
from board import read_items, read_sprints  # noqa: E402


def draw(sprints, items, path: str) -> None:
    """Burndown of the last sprint on the left, planned and done points on the right."""
    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    last = sprints[-1]
    days, points = zip(*metrics.burndown(last, items))
    labels = [f"{day:%a} {day.day}" for day in days]
    left.plot(labels, [points[0] * (1 - n / (len(days) - 1)) for n in range(len(days))],
              color="#999999", linestyle="--", label="even pace")
    left.plot(labels, points, color="#1f5fa8", marker="o", label="points left")
    left.set(title=f"Burndown {last.name}", ylim=(0, None))
    left.tick_params(axis="x", labelsize=8)
    left.legend(frameon=False)

    results = [metrics.sprint_result(sprint, items) for sprint in sprints]
    places = range(len(results))
    right.bar([p - 0.2 for p in places], [r.planned for r in results], 0.38, color="#c3cbd6", label="planned")
    right.bar([p + 0.2 for p in places], [r.done for r in results], 0.38, color="#1f5fa8", label="done")
    right.set(title="Points per sprint", xticks=list(places), xticklabels=[r.name for r in results])
    right.set_ylim(0, 1.25 * max(max(r.planned, r.done, 1) for r in results))
    right.legend(frameon=False, loc="upper center", ncols=2)
    for axes in (left, right):
        axes.yaxis.get_major_locator().set_params(integer=True)
        axes.spines[["top", "right"]].set_visible(False)
    figure.savefig(path, dpi=130)


def main() -> None:
    parser = argparse.ArgumentParser(description="Numbers and charts from a sprint board export.")
    parser.add_argument("sprints")
    parser.add_argument("items")
    parser.add_argument("--chart", default="sprints.png", help="where to save the picture")
    arguments = parser.parse_args()
    try:
        sprints = read_sprints(arguments.sprints)
        items = read_items(arguments.items, sprints)
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"cannot read the board: {error}")
    if not sprints:
        raise SystemExit("there are no sprints in this file")
    print(metrics.summary(sprints, items))
    draw(sprints, items, arguments.chart)
    print(f"\nchart saved as {arguments.chart}")


if __name__ == "__main__":
    main()
