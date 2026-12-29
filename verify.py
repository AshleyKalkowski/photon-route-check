"""Compare three orders on public two-qubit wave-plate targets.

Ashley Kalkowski with Codex. Python standard library only.
Local files by default. Only --fetch uses the network, with no files saved.
"""

import argparse
from decimal import Decimal
import hashlib
from http.client import HTTPException
import json
from pathlib import Path
from urllib.request import urlopen


DATA = (
    "https://raw.githubusercontent.com/RobStarek/mda-tomo/"
    "f31d82a13c5f4cb921f012129da75a71a9af4b00/experiment/two_qubit_experiment/"
)
ORDER = (
    "https://raw.githubusercontent.com/rhosak/tomo-tsp/"
    "71b6a94f7041787b0a216d751c63db7ea8b6bc3e/"
)
# Name, immutable source directory, SHA-256 of the original download.
SOURCES = (
    ("CaseErefv3.json", DATA, "bb7ffe41954e1f513119c18558e1e14e4fe7ef16d73d3af3d351ce3cf4f70e7b"),
    ("CaseEv4test.json", DATA, "1d7bf053a801cf2bfbebc4592e7770066bec028a01e3a81e05d97b806653cffd"),
    ("2q_6s.sol", ORDER, "4ffe89d25d6122163eb4af21c2fc03266ee646ad52b89c5e9811b93b1f71432f"),
)
SIZE = 36


def read_input(source, path, fetch):
    name, directory, expected = source
    if fetch:
        with urlopen(directory + name, timeout=30) as response:
            raw = response.read()
    else:
        raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {name}. Use the original raw download.")
    return raw


def published_order(raw):
    size, *indices = map(int, raw.split())
    if size != SIZE or sorted(indices) != list(range(SIZE)):
        raise ValueError("The order must contain exactly the row indices 0 through 35.")
    return indices


def distance(left, right):
    """Largest absolute movement of any of the four angles, in degrees."""
    return max(abs(x - y) for x, y in zip(left, right))


def nearest(points):
    order = [0]
    unvisited = set(range(1, len(points)))
    while unvisited:
        current = points[order[-1]]
        # The row number resolves exact ties without relying on set iteration.
        chosen = min(unvisited, key=lambda i: (distance(current, points[i]), i))
        unvisited.remove(chosen)
        order.append(chosen)
    return order


def closed_cost(points, order):
    # At i = 0 the predecessor is the last row, so the return counts once.
    return sum(distance(points[order[i - 1]], points[j]) for i, j in enumerate(order))


def check_dataset(raw, count, published):
    obj = json.loads(raw, parse_float=Decimal)
    targets = obj["MTDF"]["MTable"]
    readings = obj["Data"]
    if len(targets) != len(readings) or len(targets) != SIZE * count:
        raise ValueError("The data and target tables must cover every expected block.")
    for i, (target, reading) in enumerate(zip(targets, readings)):
        if target[0] != i or reading[0] != i:
            raise ValueError(f"Mismatched measurement index at row {i}.")

    results = set()
    for start in range(0, len(targets), SIZE):
        rows = targets[start:start + SIZE]
        points = [tuple(row[6:10]) for row in rows]
        if len(set(points)) != SIZE or any(len(p) != 4 for p in points):
            raise ValueError(f"Missing or duplicate targets in the block at row {start}.")
        if any(row[1:6] + row[10:] != rows[0][1:6] + rows[0][10:] for row in rows):
            raise ValueError(f"Other targets vary in the block at row {start}.")
        orders = (range(SIZE), published, nearest(points))
        results.add(tuple(closed_cost(points, order) for order in orders))
    if len(results) != 1:
        raise ValueError("Block scores differ. A single result would be misleading.")
    return results.pop()


def main():
    parser = argparse.ArgumentParser(
        description="Verify closed angular costs on both public two-qubit datasets."
    )
    parser.add_argument("--fetch", action="store_true",
                        help="Read all three pinned public files into memory over HTTPS.")
    parser.add_argument("files", nargs="*", metavar="FILE",
                        help="Local nominal JSON, calibrated JSON and published .sol, in order.")
    args = parser.parse_args()
    if args.fetch and args.files:
        parser.error("Use either --fetch or local files.")
    if args.files and len(args.files) != 3:
        parser.error("Supply all three paths in order, or use --fetch.")
    paths = args.files or [s[0] for s in SOURCES]
    try:
        nominal, calibrated, solution = [
            read_input(source, path, args.fetch) for source, path in zip(SOURCES, paths)
        ]
        order = published_order(solution)
        first = check_dataset(nominal, 38, order)
        second = check_dataset(calibrated, 18, order)
    except (OSError, HTTPException, ValueError) as error:
        parser.exit(1, f"Verification failed. {error}\n")
    print("Modeled degrees per closed block")
    print(f"{'Dataset':<12}{'Ordinary':>18}{'Published':>18}{'Nearest':>18}")
    for label, values in (("Nominal", first), ("Calibrated", second)):
        print(f"{label:<12}" + "".join(f"{value:18.10f}" for value in values))


if __name__ == "__main__":
    main()
