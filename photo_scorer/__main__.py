import argparse
import csv
import sys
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
    taken = {"verdict", "points", "why", "photo_folder"} & set(fields)
    if taken:
        p.error("rename these columns, the tool writes its own: " + ", ".join(sorted(taken)))
    blank = [str(i) for i, item in enumerate(listings, 2) if not (item["photos"] or "").strip()]
    if blank:
        p.error("no photo folder on line " + ", ".join(blank))
    judge = claude_judge if a.judge == "claude" else None
    rows, stopped = [], None
    for item in listings:
        try:
            result = score_listing(source.parent / item["photos"], judge)
        except Exception as error:  # keep the results already paid for, then fail loudly below
            stopped = f"Stopped at {item['listing']}: {error}"
            break
        rows.append({**item, "photo_folder": item["photos"], **result})
    rows = rank(rows)
    columns = ["verdict", "points", "why", "photos", "photo_folder"]
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, [c for c in fields if c != "photos"] + columns)
        writer.writeheader()
        for r in rows:  # stop a spreadsheet from running listing text as a formula
            writer.writerow({k: "'" + v if isinstance(v, str) and v.startswith(("=", "@")) else v
                             for k, v in r.items() if k in writer.fieldnames})
    for r in rows:
        print(f"{r['verdict']:<10} {str(r['points']):>3}  {r['listing']}: {r['why']}")
    print(", ".join(f"{n} {v}" for v, n in Counter(r["verdict"] for r in rows).items()), "->", a.out)
    if stopped:
        sys.exit(f"{stopped}\nSaved {len(rows)} of {len(listings)} listings.")


if __name__ == "__main__":
    main()
