import argparse
import csv
from collections import Counter
from pathlib import Path

from .judge import claude_judge
from .score import rank, score_listing


def main():
    p = argparse.ArgumentParser(prog="photo_scorer", description="Rank listings by how much their photos need work.")
    p.add_argument("listings", help="CSV with a 'listing' column and a 'photos' column (a folder)")
    p.add_argument("--out", default="leads.csv")
    p.add_argument("--judge", choices=["none", "claude"], default="none")
    a = p.parse_args()
    source = Path(a.listings)
    with source.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields, listings = reader.fieldnames or [], list(reader)
    if not {"listing", "photos"} <= set(fields):
        p.error("the CSV needs 'listing' and 'photos' columns")
    judge = claude_judge if a.judge == "claude" else None
    rows = []
    for item in listings:
        result = score_listing(source.parent / item["photos"], judge)
        rows.append({**item, "photo_folder": item["photos"], **result})
    rows = rank(rows)
    columns = ["verdict", "points", "why", "photos", "photo_folder"]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, [c for c in fields if c != "photos"] + columns)
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print(f"{r['verdict']:<10} {str(r['points']):>3}  {r['listing']}: {r['why']}")
    print(", ".join(f"{n} {v}" for v, n in Counter(r["verdict"] for r in rows).items()), "->", a.out)


if __name__ == "__main__":
    main()
