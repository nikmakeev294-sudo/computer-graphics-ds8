"""Лабораторна 4: зв'язані області, їхні центри та діаграма Вороного."""

from __future__ import annotations

import argparse
import colorsys
import csv
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw

from cg_common import (
    DEFAULT_DATASET, HEIGHT, ROOT, WIDTH, dataset_stats, draw_points,
    load_points, save_json, to_pixel,
)


def connected_components(points, connectivity: int = 8) -> list[list[tuple[int, int]]]:
    """Пошук у ширину. Для 8-зв'язності враховуємо також діагоналі."""
    if connectivity not in (4, 8):
        raise ValueError("Зв'язність має дорівнювати 4 або 8.")
    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if connectivity == 8:
        neighbors += [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    remaining = set(points)
    components = []
    # Стабільна нумерація: знизу вгору, зліва направо.
    for start in sorted(remaining, key=lambda p: (p[1], p[0])):
        if start not in remaining:
            continue
        remaining.remove(start)
        queue = deque([start])
        component = []
        while queue:
            x, y = queue.popleft()
            component.append((x, y))
            for dx, dy in neighbors:
                candidate = (x + dx, y + dy)
                if candidate in remaining:
                    remaining.remove(candidate)
                    queue.append(candidate)
        components.append(component)
    return components


def centroid(component) -> tuple[float, float]:
    n = len(component)
    return sum(x for x, _ in component) / n, sum(y for _, y in component) / n


def clip_halfplane(polygon, a: float, b: float, c: float):
    """Відсікти опуклий многокутник півплощиною a*x + b*y <= c."""
    if not polygon:
        return []
    result = []
    previous = polygon[-1]
    previous_value = a * previous[0] + b * previous[1] - c
    for current in polygon:
        value = a * current[0] + b * current[1] - c
        previous_inside = previous_value <= 1e-9
        current_inside = value <= 1e-9
        if current_inside != previous_inside:
            t = previous_value / (previous_value - value)
            result.append((
                previous[0] + t * (current[0] - previous[0]),
                previous[1] + t * (current[1] - previous[1]),
            ))
        if current_inside:
            result.append(current)
        previous = current
        previous_value = value
    return result


def voronoi_cells(sites):
    """Комірка i - перетин півплощин точок, ближчих до i, ніж до j."""
    if len(set(sites)) != len(sites):
        raise ValueError("Є однакові центри областей: діаграма потребує різних генераторів.")
    cells = []
    for i, (px, py) in enumerate(sites):
        polygon = [(0.0, 0.0), (WIDTH - 1.0, 0.0),
                   (WIDTH - 1.0, HEIGHT - 1.0), (0.0, HEIGHT - 1.0)]
        for j, (qx, qy) in enumerate(sites):
            if i == j:
                continue
            # |x-p|^2 <= |x-q|^2 після скорочення квадратів x та y.
            a, b = 2 * (qx - px), 2 * (qy - py)
            c = qx * qx + qy * qy - px * px - py * py
            polygon = clip_halfplane(polygon, a, b, c)
            if not polygon:
                break
        cells.append(polygon)
    return cells


def draw_voronoi(points, sites, cells):
    # 10% чорного на білому тлі: 255 * (1 - 0.1) = 229.5, тобто 230.
    image = draw_points(points, color=(230, 230, 230))
    draw = ImageDraw.Draw(image)
    for polygon in cells:
        if len(polygon) >= 2:
            draw.line([to_pixel(p) for p in polygon + polygon[:1]],
                      fill=(0, 0, 255), width=1)
    for site in sites:
        x, y = to_pixel(site)
        # Координати меж включні: від x-2 до x+2 рівно 5 пікселів.
        draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(220, 0, 0))
    return image


def draw_components(components):
    image = Image.new("RGB", (WIDTH, HEIGHT), "white")
    pixels = image.load()
    for i, component in enumerate(components):
        rgb = colorsys.hsv_to_rgb((i * 0.61803398875) % 1.0, 0.72, 0.80)
        color = tuple(round(channel * 255) for channel in rgb)
        for point in component:
            pixels[to_pixel(point)] = color
    return image


def run(dataset: Path = DEFAULT_DATASET, output: Path = ROOT / "results" / "lab4",
        connectivity: int = 8) -> dict:
    points = load_points(dataset)
    components = connected_components(points, connectivity)
    sites = [centroid(component) for component in components]
    cells = voronoi_cells(sites)
    output.mkdir(parents=True, exist_ok=True)
    draw_voronoi(points, sites, cells).save(output / "voronoi.png", format="PNG")
    draw_components(components).save(output / "components.png", format="PNG")
    with (output / "centroids.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["component_id", "point_count", "centroid_x", "centroid_y"])
        for i, (component, (x, y)) in enumerate(zip(components, sites), 1):
            writer.writerow([i, len(component), f"{x:.12f}", f"{y:.12f}"])
    save_json(output / "cells.json", [
        {"component_id": i, "site": site, "vertices": polygon}
        for i, (site, polygon) in enumerate(zip(sites, cells), 1)
    ])
    stats = dataset_stats(dataset, points)
    stats.update({
        "connectivity": connectivity,
        "component_algorithm": "breadth-first search",
        "voronoi_algorithm": "intersection of bisector half-planes",
        "component_count": len(components),
        "smallest_component": min(map(len, components)),
        "largest_component": max(map(len, components)),
        "centroid_diameter_px": 5,
        "background_points_rgb": [230, 230, 230],
        "clip_rectangle": [0, 0, WIDTH - 1, HEIGHT - 1],
    })
    save_json(output / "stats.json", stats)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", nargs="?", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "lab4")
    parser.add_argument("--connectivity", type=int, choices=(4, 8), default=8)
    args = parser.parse_args()
    result = run(args.dataset, args.output, args.connectivity)
    print(f"Lab 4: {result['component_count']} components; {args.output / 'voronoi.png'}")
