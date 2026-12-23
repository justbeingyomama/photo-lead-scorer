"""Measure one photo with plain image math. Free, local, and repeatable."""
import numpy as np
from PIL import Image, ImageOps

SIZE = 384  # the limits below were tuned on photos this wide


def load(path):
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")  # phones store rotation as a tag
    img.thumbnail((SIZE, SIZE))
    return img


def measure(img):
    rgb = np.asarray(img, dtype=np.float32)
    gray = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    edges = (gray[:-2, 1:-1] + gray[2:, 1:-1] + gray[1:-1, :-2] + gray[1:-1, 2:] - 4 * gray[1:-1, 1:-1])
    codes = (rgb // 32).astype(int) @ np.array([64, 8, 1])
    red, blue = rgb[..., 0].mean(), rgb[..., 2].mean()
    return {
        "portrait": img.height > img.width,
        "sharpness": float(edges.var()),
        "brightness": float(gray.mean()),
        "blown_out": float((gray >= 250).mean()),
        "crushed": float((gray <= 8).mean()),
        "contrast": float(gray.std()),
        "one_colour": float(np.bincount(codes.ravel()).max() / codes.size),
        "orange_cast": float((red - blue) / max(red + blue, 1)),
    }


def problems(m):
    """[(points, reason)] for one photo, or None if it is a placeholder card."""
    if m["contrast"] < 10 or m["one_colour"] > 0.60:
        return None
    rules = [
        (m["portrait"], 35, "taken upright"),
        (m["sharpness"] < 60, 25, "blurry"),
        (60 <= m["sharpness"] < 120, 10, "slightly soft"),
        (m["brightness"] < 85, 20, "dark"),
        (85 <= m["brightness"] < 105, 8, "a little dark"),
        (m["blown_out"] > 0.06, 15, "blown-out highlights"),
        (m["crushed"] > 0.08, 10, "lost shadow detail"),
        (m["orange_cast"] > 0.18, 10, "strong orange cast"),
        (m["contrast"] < 45, 10, "flat"),
    ]
    return [(points, reason) for hit, points, reason in rules if hit]
