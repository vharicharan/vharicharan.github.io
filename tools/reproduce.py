"""Re-set every source picture in the built fonts, at the picture's own pixel size,
on its own measured background colour and in its own ink colour.

    python tools/reproduce.py [--summary work/compare/summary.json] [--out work/reproduction]

Uses the per-line transforms measured by `compare.py --all`; run that first.
Writes <image>_font.png (lettering only: no artwork, rules or paper texture)
and <image>_compare.png (scan above, font below).
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

import shape


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--summary", default="work/compare/summary.json")
    ap.add_argument("--out", default="work/reproduction")
    a = ap.parse_args()
    data = json.loads(Path(a.summary).read_text())
    data = data if isinstance(data, list) else data["lines"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ink_levels = json.loads((Path(__file__).parent / "ink.json").read_text())
    images = {}
    for r in data:
        images.setdefault(r["image"], []).append(r)
    for path, lines in images.items():
        scan = cv2.imread(path)
        h, w = scan.shape[:2]
        bg = np.array(ink_levels[Path(path).name]["background"][::-1])
        page = np.tile(bg.astype(np.float32), (h, w, 1))
        for l in lines:
            font = shape.load(l["font"])
            t = l["transform"]
            cover = font.render(font.shape(l["text"], l["features"]), t["scale_px_per_unit"],
                                (t["origin_x"], t["origin_y"]), (h, w),
                                t["angle_deg_clockwise"], supersample=8)[..., None]
            ink = np.array(l["colours_rgb"]["ink"][::-1], np.float32)
            page = page * (1 - cover) + ink * cover
        page = np.round(page).astype(np.uint8)
        stem = Path(path).stem
        cv2.imwrite(str(out / f"{stem}_font.png"), page)
        axis = 1 if h > w else 0
        cv2.imwrite(str(out / f"{stem}_compare.png"), np.concatenate([scan, page], axis))
        print(stem, f"{w}x{h}", len(lines), "lines")


if __name__ == "__main__":
    main()
