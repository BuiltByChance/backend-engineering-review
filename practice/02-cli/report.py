import re
import sys
from collections import defaultdict
from pathlib import Path

def report(path):
    totals = defaultdict(int)
    with Path(path).open(encoding="utf-8") as source:
        if source.readline().rstrip("\n") != "book_id\tquantity":
            raise ValueError("header")
        for number, line in enumerate(source, 2):
            row = re.fullmatch(r"([1-9][0-9]{0,7})\t([0-9]{1,6})", line.rstrip("\n"))
            if not row:
                raise ValueError(f"bad row {number}")
            key, qty = map(int, row.groups())
            totals[key] += qty
    return totals

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python report.py FILE")
    for key, value in sorted(report(sys.argv[1]).items()):
        print(key, value, sep="\t")
