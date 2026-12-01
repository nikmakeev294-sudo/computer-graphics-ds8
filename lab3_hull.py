"""Лабораторна 3: опукла оболонка методом монотонного ланцюга Ендрю."""

import argparse
import math
from pathlib import Path

from PIL import ImageDraw

from cg_common import (
    DEFAULT_DATASET, ROOT, Point, dataset_stats, draw_points, load_points,
    save_json, to_pixel,
)


def cross(a: Point, b: Point, c: Point) -> int:
    """Додатний результат означає лівий поворот у декартовій системі."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def convex_hull(points: list[Point]) -> list[Point]:
    ordered = sorted(set(points))
    if len(ordered) <= 1:
        return ordered
    lower = []
    for point in ordered:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(ordered):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    # Кінці ланцюгів збігаються; кожну вершину записуємо лише один раз.
    return lower[:-1] + upper[:-1]


def polygon_area(vertices) -> float:
    if len(vertices) < 3:
        return 0.0
    return abs(sum(
        a[0] * b[1] - a[1] * b[0]
        for a, b in zip(vertices, vertices[1:] + vertices[:1])
    )) / 2


def run(dataset: Path = DEFAULT_DATASET, output: Path = ROOT / "results" / "lab3") -> dict:
    points = load_points(dataset)
    hull = convex_hull(points)
    output.mkdir(parents=True, exist_ok=True)
    (output / "hull_points.txt").write_text(
        "".join(f"{x} {y}\n" for x, y in hull), encoding="utf-8"
    )
    image = draw_points(points)
    draw = ImageDraw.Draw(image)
    if len(hull) > 1:
        closed = hull + hull[:1] if len(hull) > 2 else hull
        draw.line([to_pixel(p) for p in closed], fill=(0, 0, 255), width=2)
    else:
        draw.point(to_pixel(hull[0]), fill=(0, 0, 255))
    image.save(output / "hull.png", format="PNG")
    perimeter = sum(
        math.dist(a, b) for a, b in zip(hull, hull[1:] + hull[:1])
    ) if len(hull) > 1 else 0.0
    stats = dataset_stats(dataset, points)
    stats.update({
        "algorithm": "Andrew monotone chain",
        "hull_vertex_count": len(hull),
        "hull_area": polygon_area(hull),
        "hull_perimeter": perimeter,
        "vertex_order": "counterclockwise; first vertex is lexicographically smallest",
        "collinear_boundary_points": "only endpoints retained",
    })
    save_json(output / "stats.json", stats)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "lab3")
    args = parser.parse_args()
    result = run(args.dataset, args.output)
    print(f"Lab 3: {result['hull_vertex_count']} hull vertices; {args.output / 'hull.png'}")
