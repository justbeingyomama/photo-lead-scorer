"""Turn photo measurements into one verdict per listing."""
from collections import Counter
from pathlib import Path

from .measure import load, measure, problems

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
CANNOT_READ = {".heic", ".heif", ".tif", ".tiff", ".avif"}
WEAK = 40       # average points at which the measurements are trusted on their own
CONFIDENT = 0.75
ORDER = {"no photos": 0, "weak": 1, "mixed": 2, "unclear": 3, "good": 4}


def spread(items, count):
    """Pick photos across the whole set, always with the first and the last."""
    if len(items) <= count:
        return list(items)
    return [items[round(i * (len(items) - 1) / (count - 1))] for i in range(count)]


def score_listing(folder, judge=None, sample=6):
    folder = Path(folder)
    if not folder.is_dir():
        raise FileNotFoundError(f"photo folder not found: {folder}")
    photos = sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTENSIONS and not p.name.startswith("."))
    result = {"photos": len(photos), "points": "", "why": ""}
    picked = spread(photos, sample)
    unread = sum(p.suffix.lower() in CANNOT_READ for p in folder.iterdir())
    found = []
    for path in picked:
        try:
            found.append((path, problems(measure(load(path)))))
        except OSError:  # Pillow's error for a damaged image
            unread += 1
    real = [(p, f) for p, f in found if f is not None]
    if not real and unread:
        # An unreadable photo is not a missing photo, so this must not look like a hot lead.
        return {**result, "verdict": "unclear", "why": f"{unread} photo(s) could not be read"}
    if not real:
        return {**result, "verdict": "no photos", "why": "placeholder cards only" if photos else "no photos"}

    points = sum(min(100, sum(pts for pts, _ in f)) for _, f in real) / len(real)
    counts = Counter(reason for _, f in real for _, reason in f)
    why = ", ".join(f"{reason} ({n} of {len(real)})" for reason, n in counts.most_common(3))
    result.update(points=round(points), why=why)
    if points >= WEAK:
        return {**result, "verdict": "weak"}
    if judge is None:
        # Measurements catch bad photos. They cannot prove that photos are good.
        return {**result, "verdict": "unclear", "why": why or "no clear problems found"}
    view = judge([p for p, _ in real])
    verdict = view["verdict"]
    if verdict == "weak" and view["confidence"] < CONFIDENT:
        verdict = "mixed"
    return {**result, "verdict": verdict, "why": view["reason"]}


def rank(rows):
    return sorted(rows, key=lambda r: (ORDER[r["verdict"]], -(r["points"] or 0)))
