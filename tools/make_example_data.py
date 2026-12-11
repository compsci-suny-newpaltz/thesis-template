#!/usr/bin/env python3
"""Writes the sample data behind the example charts of the template.

    python3 tools/make_example_data.py

The numbers are made up. They only show the form in which a chart reads its
data: one CSV file per chart in data/, one row per point, a header row with
plain column names. Delete this program and the files it writes once the
charts read your own results.

It writes
    data/example-scaling.csv    running time of two algorithms against input size
    data/example-training.csv   mean and standard deviation of a loss per epoch
    data/example-scatter.csv    processing time against input size, with noise
    data/example-rings.csv      two classes of points, one inside the other
    data/example-clusters.csv   three groups of points in the plane
and prints the numbers that the captions and alt texts of the charts quote:
the straight line fitted to the third file, the radii of the two classes
in the fourth, and the middle of each group in the fifth.
"""
from __future__ import annotations

import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SEED = 20261211


def write(name: str, header: list[str], rows: list[list[float]]) -> None:
    DATA.mkdir(exist_ok=True)
    with open(DATA / name, "w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)
    print(f"wrote data/{name} ({len(rows)} rows)")


def scaling() -> None:
    """Algorithm A grows as n log n, algorithm B as n squared; they cross near n = 5,000."""
    rows = []
    for n in (1_000, 2_000, 5_000, 10_000, 20_000, 50_000, 100_000, 200_000, 500_000, 1_000_000):
        a = 2e-7 * n * math.log2(n)
        b = 5e-10 * n * n
        rows.append([n, f"{a:.4g}", f"{b:.4g}"])
    write("example-scaling.csv", ["n", "algorithm_a", "algorithm_b"], rows)


def training() -> None:
    """Training and validation loss: mean and standard deviation of five runs."""
    rows = []
    for epoch in range(0, 31, 2):
        train = 0.25 + 2.0 * math.exp(-epoch / 5)
        train_sd = 0.04 + 0.16 * math.exp(-epoch / 8)
        val = 0.50 + 1.9 * math.exp(-epoch / 6) + 0.0012 * max(0, epoch - 16) ** 2
        val_sd = 0.06 + 0.18 * math.exp(-epoch / 8)
        rows.append([epoch, f"{train:.3f}", f"{train_sd:.3f}", f"{val:.3f}", f"{val_sd:.3f}"])
    write("example-training.csv", ["epoch", "train_mean", "train_sd", "val_mean", "val_sd"], rows)


def scatter() -> None:
    """Points around a straight line, and the least-squares line through them."""
    rng = random.Random(SEED)
    xs = sorted(round(rng.uniform(2, 50), 1) for _ in range(24))
    ys = [round(2.1 * x + 3.4 + rng.gauss(0, 6), 1) for x in xs]
    write("example-scatter.csv", ["size_mb", "time_s"], [[x, y] for x, y in zip(xs, ys)])
    n = len(xs)
    mean_x, mean_y = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mean_x) ** 2 for x in xs)
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = mean_y - slope * mean_x
    ss_res = sum((y - (slope * x + intercept)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - mean_y) ** 2 for y in ys)
    print(f"least-squares line of example-scatter.csv: time = {slope:.2f} * size + {intercept:.2f},"
          f" R squared = {1 - ss_res / ss_tot:.3f}, {n} points")


def rings() -> None:
    """An inner class around the origin and an outer class on a ring around it."""
    rng = random.Random(SEED + 1)
    rows = []
    radii = {"inner": [], "outer": []}
    for index in range(10):
        radius, angle = rng.uniform(0.15, 0.9), rng.uniform(0, 2 * math.pi)
        rows.append([f"{radius * math.cos(angle):.2f}", f"{radius * math.sin(angle):.2f}", "inner"])
    for index in range(12):
        radius = rng.uniform(1.9, 2.2)
        angle = 2 * math.pi * (index + rng.uniform(-0.3, 0.3)) / 12
        rows.append([f"{radius * math.cos(angle):.2f}", f"{radius * math.sin(angle):.2f}", "outer"])
    write("example-rings.csv", ["x1", "x2", "class"], rows)
    for x1, x2, name in rows:
        radii[name].append(math.hypot(float(x1), float(x2)))
    for name, values in radii.items():
        print(f"example-rings.csv, class {name}: {len(values)} points, distance from the origin"
              f" {min(values):.2f} to {max(values):.2f}, squared {min(values) ** 2:.2f} to {max(values) ** 2:.2f}")


def clusters() -> None:
    """Three groups of points, each scattered around its own middle."""
    rng = random.Random(SEED + 2)
    rows = []
    for name, (center_x, center_y) in (("A", (2.2, 6.0)), ("B", (6.2, 6.4)), ("C", (4.6, 2.4))):
        points = [(round(rng.gauss(center_x, 0.75), 2), round(rng.gauss(center_y, 0.75), 2))
                  for _ in range(14)]
        rows += [[x, y, name] for x, y in points]
        mean_x = sum(x for x, _ in points) / len(points)
        mean_y = sum(y for _, y in points) / len(points)
        print(f"example-clusters.csv, group {name}: {len(points)} points, middle ({mean_x:.2f}, {mean_y:.2f})")
    write("example-clusters.csv", ["x", "y", "class"], rows)


if __name__ == "__main__":
    scaling()
    training()
    scatter()
    rings()
    clusters()
