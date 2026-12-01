"""Створити результати лабораторних 2, 3 та 4 для DS8."""

import lab2_points
import lab3_hull
import lab4_voronoi


if __name__ == "__main__":
    lab2 = lab2_points.run()
    lab3 = lab3_hull.run()
    lab4 = lab4_voronoi.run()
    print(f"Lab 2: {lab2['point_count']} points -> results/lab2/points.png")
    print(f"Lab 3: {lab3['hull_vertex_count']} vertices -> results/lab3/hull.png")
    print(f"Lab 4: {lab4['component_count']} components -> results/lab4/voronoi.png")
