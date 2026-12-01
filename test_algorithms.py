"""Перевірки геометрії та домовленостей про координати без додаткових бібліотек."""

import tempfile
import unittest
from pathlib import Path

from cg_common import HEIGHT, WIDTH, load_points, to_pixel
from lab3_hull import convex_hull, cross, polygon_area
from lab4_voronoi import centroid, connected_components, voronoi_cells


class GraphicsTests(unittest.TestCase):
    def test_cartesian_origin_and_vertical_axis(self):
        self.assertEqual(to_pixel((0, 0)), (0, 539))
        self.assertEqual(to_pixel((959, 539)), (959, 0))

    def test_input_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.txt"
            for data in ("", "960 0\n", "1 540\n", "1.5 2\n", "1 2 3\n"):
                path.write_text(data, encoding="utf-8")
                with self.subTest(data=data), self.assertRaises(ValueError):
                    load_points(path)
            path.write_text("\ufeff1 2\n\n3 4\n", encoding="utf-8")
            self.assertEqual(load_points(path), [(1, 2), (3, 4)])

    def test_square_hull_discards_interior_duplicate_and_collinear_points(self):
        points = [(0, 0), (2, 0), (2, 2), (0, 2), (1, 0), (1, 1), (0, 0)]
        hull = convex_hull(points)
        self.assertEqual(hull, [(0, 0), (2, 0), (2, 2), (0, 2)])
        self.assertEqual(polygon_area(hull), 4)
        self.assertTrue(all(cross(hull[i - 2], hull[i - 1], hull[i]) > 0
                            for i in range(len(hull))))

    def test_degenerate_hulls(self):
        self.assertEqual(convex_hull([(1, 1)]), [(1, 1)])
        self.assertEqual(convex_hull([(1, 1), (2, 2), (3, 3)]), [(1, 1), (3, 3)])

    def test_connectivity_changes_only_diagonal_contact(self):
        points = [(0, 0), (1, 1), (4, 4)]
        self.assertEqual(len(connected_components(points, 4)), 3)
        self.assertEqual(len(connected_components(points, 8)), 2)
        self.assertEqual(centroid([(0, 0), (2, 2)]), (1.0, 1.0))

    def test_two_site_voronoi_has_exact_bisector(self):
        left, right = voronoi_cells([(100.0, 100.0), (300.0, 100.0)])
        self.assertAlmostEqual(max(x for x, _ in left), 200.0)
        self.assertAlmostEqual(min(x for x, _ in right), 200.0)
        self.assertAlmostEqual(polygon_area(left) + polygon_area(right),
                               (WIDTH - 1) * (HEIGHT - 1))

    def test_single_site_owns_whole_canvas(self):
        cells = voronoi_cells([(100.0, 100.0)])
        self.assertAlmostEqual(polygon_area(cells[0]), (WIDTH - 1) * (HEIGHT - 1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
