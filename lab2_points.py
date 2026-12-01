"""Лабораторна 2: відображення точок DS8 на полотні 960x540."""

import argparse
from pathlib import Path

from cg_common import DEFAULT_DATASET, ROOT, dataset_stats, draw_points, load_points, save_json


def run(dataset: Path = DEFAULT_DATASET, output: Path = ROOT / "results" / "lab2") -> dict:
    points = load_points(dataset)
    output.mkdir(parents=True, exist_ok=True)
    draw_points(points).save(output / "points.png", format="PNG")
    stats = dataset_stats(dataset, points)
    save_json(output / "stats.json", stats)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "lab2")
    args = parser.parse_args()
    result = run(args.dataset, args.output)
    print(f"Lab 2: {result['point_count']} points; {args.output / 'points.png'}")
