"""Спільне читання даних і перехід від декартових координат до пікселів."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image

WIDTH = 960
HEIGHT = 540
ROOT = Path(__file__).resolve().parent
DEFAULT_DATASET = ROOT / "data" / "DS8.txt"
Point = tuple[int, int]


def load_points(path: Path) -> list[Point]:
    """Кожен непорожній рядок має містити два цілих числа x y."""
    points = []
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        fields = line.split()
        if len(fields) != 2:
            raise ValueError(f"Рядок {number}: очікуються два числа x y.")
        try:
            x, y = map(int, fields)
        except ValueError as error:
            raise ValueError(f"Рядок {number}: координати мають бути цілими.") from error
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            raise ValueError(f"Рядок {number}: точка {(x, y)} поза полотном 960x540.")
        points.append((x, y))
    if not points:
        raise ValueError("Датасет не містить точок.")
    return points


def to_pixel(point: tuple[float, float]) -> tuple[int, int]:
    """У Pillow вісь Y напрямлена вниз, у завданні - вгору."""
    x, y = point
    return round(x), HEIGHT - 1 - round(y)


def draw_points(points: list[Point], color=(0, 0, 0)) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), "white")
    pixels = image.load()
    for point in points:
        pixels[to_pixel(point)] = color
    return image


def dataset_stats(path: Path, points: list[Point]) -> dict:
    return {
        "dataset": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "point_count": len(points),
        "unique_point_count": len(set(points)),
        "min_x": min(x for x, _ in points),
        "max_x": max(x for x, _ in points),
        "min_y": min(y for _, y in points),
        "max_y": max(y for _, y in points),
        "canvas_width": WIDTH,
        "canvas_height": HEIGHT,
        "origin": "bottom_left",
    }


def save_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
