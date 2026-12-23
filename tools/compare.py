#!/usr/bin/env python3
"""Score a font against a line of the source scans (CONTRACT.md accuracy rubric).

usage:
  python tools/compare.py --font F.ttf --text T --image IMG --box x0,y0,x1,y1
  python tools/compare.py --line 03-2 [--font F.ttf]
  python tools/compare.py --all [--ids 01,02,03-*]
Options: --features ss01, --erase x0,y0,x1,y1 (repeatable), --no-rotate.

All distances are in SOURCE pixels; masks are compared at 4x.
"""
import argparse
import fnmatch
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import minimize

import shape

ROOT = Path(__file__).resolve().parent.parent
UP = 4                 # mask resolution, times source
DENOISE_SIGMA = 1.0    # in 4x pixels (0.25 source px)
SPECK_AREA = 1.0       # components smaller than this (source px^2) are ignored
HOLE_AREA = 0.5        # holes smaller than this (source px^2) are ignored
MAX_ROT = 1.0
# A font counter with no counter in the source mask is excused as closed by blur
# when the scan's ink level (0 = background, 1 = ink) inside it falls at least
# DIP below the surrounding ink, and ink covers at least CLOSED of it (otherwise
# it is an opening, not a closed counter).
DIP = 0.15
WALL_LEVELS = (0.45, 0.4, 0.35, 0.3)  # see judge_font_hole: counters with a dimmed wall
SPLIT_LEVELS = (0.55, 0.6, 0.65)      # see split_counter
DIP_PERCENTILE = 5     # "lowest level inside", robust to single noisy pixels
CLOSED = 0.5
HOLE_MARGIN = 1.0      # source px around an excused counter left out of distances


# --------------------------------------------------------------------- source

def read_bgr(path):
    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise FileNotFoundError(path)
    if img.ndim == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 4:  # composite over white
        a = img[:, :, 3:4].astype(np.float32) / 255
        return np.round(img[:, :, :3] * a + 255 * (1 - a)).astype(np.uint8)
    return img


INK = json.loads((ROOT / "tools" / "ink.json").read_text("utf-8"))


def analyse_source(image, box, erase=()):
    """Crop, estimate background/ink colours and build the 4x ink mask.

    box = (x0, y0, x1, y1) in image pixels, x1/y1 exclusive. erase rectangles
    (image pixels) are painted with background: intrusions of adjacent lines.
    """
    img = read_bgr(image) if not isinstance(image, np.ndarray) else image
    x0, y0, x1, y1 = [int(v) for v in box]
    if not (0 <= x0 < x1 <= img.shape[1] and 0 <= y0 < y1 <= img.shape[0]):
        raise ValueError(f"box {box} outside image {img.shape[1]}x{img.shape[0]}")
    crop = img[y0:y1, x0:x1].copy()
    px = crop.reshape(-1, 3).astype(np.float32)

    # two-means on RGB, initialised at luminance extremes
    lum = px @ np.float32([0.114, 0.587, 0.299])
    c_bg = px[lum <= np.percentile(lum, 40)].mean(0)
    c_ink = px[lum >= np.percentile(lum, 95)].mean(0)
    for _ in range(20):
        is_ink = ((px - c_ink) ** 2).sum(1) < ((px - c_bg) ** 2).sum(1)
        if is_ink.all() or not is_ink.any():
            break
        c_ink, c_bg = px[is_ink].mean(0), px[~is_ink].mean(0)

    def project(a, lo, hi):
        axis = hi - lo
        return (a.astype(np.float32) - lo) @ axis / max(float(axis @ axis), 1e-6)

    rough = project(crop, c_bg, c_ink) > 0.5
    k = np.ones((3, 3), np.uint8)
    far = cv2.dilate(rough.astype(np.uint8), k, iterations=2) == 0
    core = cv2.erode(rough.astype(np.uint8), k) > 0
    bg = np.median(crop[far], axis=0) if far.sum() > 20 else c_bg
    if core.sum() > 20:
        ink = np.median(crop[core], axis=0)
    else:  # hairline lettering: take the upper part of the ink cluster
        p = project(crop, bg, c_ink)
        ink = np.median(crop[p >= np.percentile(p[rough], 60)], axis=0)
    # Thin blurred strokes never reach the full ink level, so an estimate from
    # this crop alone is too low. Prefer the level measured over the whole picture.
    known = INK.get(Path(image).name) if not isinstance(image, np.ndarray) else None
    if known:
        ink = known["ink"][::-1]
    bg, ink = np.float32(bg), np.float32(ink)

    # flatten slow background variation with a plane fitted to non-ink pixels
    plane = np.zeros(crop.shape[:2], np.float32)
    level = project(crop, bg, ink)
    if far.sum() > 100:
        yy, xx = np.mgrid[0:crop.shape[0], 0:crop.shape[1]]
        A = np.c_[xx[far], yy[far], np.ones(far.sum())]
        coef = np.linalg.lstsq(A, level[far], rcond=None)[0]
        plane = (coef[0] * xx + coef[1] * yy + coef[2]).astype(np.float32)
    level = level - plane

    for ex0, ey0, ex1, ey1 in erase:
        level[max(ey0 - y0, 0):max(ey1 - y0, 0), max(ex0 - x0, 0):max(ex1 - x0, 0)] = 0

    big = cv2.resize(level, None, fx=UP, fy=UP, interpolation=cv2.INTER_LANCZOS4)
    big = cv2.GaussianBlur(big, (0, 0), DENOISE_SIGMA)
    return {"crop": crop, "box": (x0, y0, x1, y1), "bg": bg, "ink": ink,
            "soft": np.clip(big, 0, 1).astype(np.float32), "mask": big > 0.5}


def drop_specks(mask, min_area=SPECK_AREA):
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    keep = stats[:, cv2.CC_STAT_AREA] >= min_area * UP * UP
    keep[0] = False
    return keep[lab], int(n - 1 - keep.sum())


# ------------------------------------------------------------------------ fit

def _matrix(p, anchor):
    """Similarity taking template pixels to 4x crop pixels.

    p = (log scale, centre x, centre y, angle degrees); anchor = template point
    that lands on (centre x, centre y).
    """
    s, a = np.exp(p[0]), np.radians(p[3])
    R = s * np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    t = np.array([p[1], p[2]]) - R @ anchor
    return np.c_[R, t]


def _soft_iou(a, b):
    return float(np.minimum(a, b).sum() / max(np.maximum(a, b).sum(), 1e-6))


def fit_transform(font, glyphs, src_mask, rotate=True):
    """Return (scale, origin, angle): font units -> 4x crop pixels."""
    ys, xs = np.nonzero(src_mask)
    if not len(xs):
        raise ValueError("no ink found in the crop")
    bx0, by0, bx1, by1 = font.bounds(glyphs)
    sw, sh = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    s0 = float(np.sqrt(sw / (bx1 - bx0) * sh / (by1 - by0)))

    # template rendered once at about the expected 4x scale
    pad = 16
    th, tw = int((by1 - by0) * s0) + 2 * pad, int((bx1 - bx0) * s0) + 2 * pad
    torigin = (pad - bx0 * s0, pad + by1 * s0)
    tmpl = font.render(glyphs, s0, torigin, (th, tw), supersample=1)
    tys, txs = np.nonzero(tmpl > 0.5)
    anchor = np.array([(txs.min() + txs.max() + 1) / 2, (tys.min() + tys.max() + 1) / 2])

    # 1. coarse: template matching over scales at reduced resolution
    f = min(1.0, 700.0 / src_mask.shape[1])
    m = max(16, int(0.15 * max(src_mask.shape)))
    target = cv2.resize(src_mask.astype(np.float32), None, fx=f, fy=f,
                        interpolation=cv2.INTER_AREA)
    mf = int(round(m * f))
    target = cv2.copyMakeBorder(target, mf, mf, mf, mf, cv2.BORDER_CONSTANT, value=0)
    base = min(sw / (bx1 - bx0), sh / (by1 - by0)), max(sw / (bx1 - bx0), sh / (by1 - by0))
    scales = np.exp(np.arange(np.log(base[0] * 0.85), np.log(base[1] * 1.15), 0.015))
    scored = []
    for s in scales:
        t = cv2.resize(tmpl, None, fx=s / s0 * f, fy=s / s0 * f, interpolation=cv2.INTER_AREA)
        if t.shape[0] > target.shape[0] or t.shape[1] > target.shape[1]:
            continue
        res = cv2.matchTemplate(target, t, cv2.TM_CCORR_NORMED)
        _, _, _, loc = cv2.minMaxLoc(res)
        win = target[loc[1]:loc[1] + t.shape[0], loc[0]:loc[0] + t.shape[1]]
        # score on the whole target so ink outside the window is penalised
        inter = np.minimum(win, t).sum()
        score = inter / max(target.sum() + t.sum() - inter, 1e-6)
        ratio = s / s0 * f
        c = (np.array(loc) + anchor * ratio - mf) / f
        scored.append((float(score), float(np.log(s / s0)), c[0], c[1]))
    if not scored:  # text far larger than the box: fall back to bbox alignment
        scored = [(0.0, 0.0, (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2)]
    scored.sort(reverse=True)

    # 2. refine: maximise soft IoU, blurred first then sharp
    dsize = (src_mask.shape[1], src_mask.shape[0])
    src = src_mask.astype(np.float32)

    def objective(q, target_img, tmpl_img, p0, free):
        p = p0.copy()
        p[:len(q)] = p0[:len(q)] + q * np.array([0.01, 4.0, 4.0, 0.3])[:len(q)]
        p[3] = np.clip(p[3], -MAX_ROT, MAX_ROT)
        warped = cv2.warpAffine(tmpl_img, _matrix(p, anchor), dsize, flags=cv2.INTER_LINEAR)
        return -_soft_iou(target_img, warped)

    def optimise(p0, sigma, free):
        a = cv2.GaussianBlur(src, (0, 0), sigma) if sigma else src
        b = cv2.GaussianBlur(tmpl, (0, 0), sigma) if sigma else tmpl
        x0 = np.zeros(free)
        simplex = np.vstack([x0, np.eye(free)])
        r = minimize(objective, x0, args=(a, b, p0, free), method="Nelder-Mead",
                     options={"initial_simplex": simplex, "xatol": 0.02,
                              "fatol": 1e-6, "maxiter": 300})
        p = p0.copy()
        p[:free] += r.x * np.array([0.01, 4.0, 4.0, 0.3])[:free]
        p[3] = np.clip(p[3], -MAX_ROT, MAX_ROT)
        return p, -r.fun

    candidates = []
    for _, ls, cx, cy in scored[:3]:
        candidates.append(optimise(np.array([ls, cx, cy, 0.0]), 6.0, 3))
    p = max(candidates, key=lambda c: c[1])[0]
    free = 4 if rotate else 3
    for sigma in (3.0, 1.0, 0, 0):
        p, _ = optimise(p, sigma, free)

    M = _matrix(p, anchor)
    origin4 = M[:, :2] @ np.array(torigin) + M[:, 2]
    return s0 * float(np.exp(p[0])), (float(origin4[0]), float(origin4[1])), float(p[3])


# -------------------------------------------------------------------- metrics

def boundary(mask):
    m = mask.astype(np.uint8)
    inner = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3)),
                      borderType=cv2.BORDER_CONSTANT, borderValue=0)
    return (m > 0) & (inner == 0)


def boundary_distances(a, b, exclude=None):
    """Both directed boundary distance sets, in source pixels. Boundary pixels
    inside `exclude` are not measured."""
    ba, bb = boundary(a), boundary(b)
    if not ba.any() or not bb.any():
        return np.array([np.inf]), np.array([np.inf])
    da = cv2.distanceTransform((~ba).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    db = cv2.distanceTransform((~bb).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    if exclude is None:
        return db[ba] / UP, da[bb] / UP
    return db[ba & ~exclude] / UP, da[bb & ~exclude] / UP


def components(mask, other, box):
    n, lab, stats, cent = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    unmatched = []
    dist = cv2.distanceTransform((~other).astype(np.uint8), cv2.DIST_L2, 5) / UP \
        if other.any() else np.full(other.shape, np.inf)
    for i in range(1, n):
        sel = lab == i
        overlap = float(other[sel].mean())
        if overlap < 0.3:
            x, y, w, h, area = stats[i]
            unmatched.append({
                "bbox": [round(box[0] + x / UP, 1), round(box[1] + y / UP, 1),
                         round(box[0] + (x + w) / UP, 1), round(box[1] + (y + h) / UP, 1)],
                "area_px": round(float(area) / UP ** 2, 1), "overlap": round(overlap, 2),
                "min_distance_px": round(float(dist[sel].min()), 2),
                "touches_crop_edge": bool(x == 0 or y == 0 or x + w == mask.shape[1]
                                          or y + h == mask.shape[0])})
    return n - 1, unmatched


def holes(mask, box):
    """Enclosed background regions >= HOLE_AREA: centroid and 4x mask."""
    inv = (~np.pad(mask, 1)).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(inv, 4)
    outer = lab[0, 0]
    out = []
    for i in range(1, n):
        if i != outer and stats[i, cv2.CC_STAT_AREA] >= HOLE_AREA * UP * UP:
            out.append({"at": [round(box[0] + (cent[i][0] - 1) / UP, 1),
                               round(box[1] + (cent[i][1] - 1) / UP, 1)],
                        "area_px": round(float(stats[i, cv2.CC_STAT_AREA]) / UP ** 2, 2),
                        "mask": lab[1:-1, 1:-1] == i})
    return out


def match_holes(source, font, tol=2.0):
    """One-to-one matching (overlapping, or centroids within tol source px).
    Returns (unmatched source holes, unmatched font holes)."""
    pairs = []
    for i, a in enumerate(source):
        for j, b in enumerate(font):
            d = float(np.hypot(a["at"][0] - b["at"][0], a["at"][1] - b["at"][1]))
            if d <= tol or (a["mask"] & b["mask"]).any():
                pairs.append((d, i, j))
    used_s, used_f = set(), set()
    for _, i, j in sorted(pairs):
        if i not in used_s and j not in used_f:
            used_s.add(i)
            used_f.add(j)
    return ([h for i, h in enumerate(source) if i not in used_s],
            [h for j, h in enumerate(font) if j not in used_f])


def split_counter(hole, source, font, soft):
    """True if `hole` is only a piece of one real counter that noise pinched in
    two at the 50% level: the pieces join at a slightly higher level, and a
    single font counter overlaps both."""
    for f in font:
        if not (f["mask"] & hole["mask"]).any():
            continue
        for other in source:
            if other is hole or not (f["mask"] & other["mask"]).any():
                continue
            for level in SPLIT_LEVELS:
                _, lab = cv2.connectedComponents((soft <= level).astype(np.uint8), connectivity=4)
                if set(np.unique(lab[hole["mask"]])) & set(np.unique(lab[other["mask"]])) - {0}:
                    return True
    return False


def judge_font_hole(hole, soft, src_mask, font_mask):
    """Is an unmatched font counter supported by the scan's grey levels?"""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3 * UP + 1, 3 * UP + 1))
    around = cv2.dilate(hole["mask"].astype(np.uint8), k) > 0
    ring = around & font_mask & src_mask
    if not ring.any():
        ring = around & font_mask
    surround = float(np.median(soft[ring])) if ring.any() else 1.0
    lowest = float(np.percentile(soft[hole["mask"]], DIP_PERCENTILE))
    covered = float(src_mask[hole["mask"]].mean())
    blur = surround - lowest >= DIP and covered >= CLOSED
    if not blur and covered < CLOSED:
        # The scan is open here at the 50% level. If its wall is only a thin stroke
        # dimmed by blur, the same counter is closed at a slightly lower level.
        for level in WALL_LEVELS:
            _, lab = cv2.connectedComponents((soft <= level).astype(np.uint8), connectivity=4)
            inside = lab[hole["mask"] & (soft <= level)]
            if not inside.size:
                continue
            i = np.bincount(inside).argmax()
            edge = np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]
            if i and i not in edge and (lab == i).sum() <= 2 * hole["mask"].sum():
                return {"at": hole["at"], "area_px": hole["area_px"], "wall_level": level,
                        "verdict": "blur_closed_counter"}
    return {"at": hole["at"], "area_px": hole["area_px"],
            "surrounding_level": round(surround, 2), "lowest_level": round(lowest, 2),
            "covered_by_source_ink": round(covered, 2),
            "verdict": "blur_closed_counter" if blur else "unsupported_hole"}


# ----------------------------------------------------------------------- main

def compare(font_path, text, image, box, features=None, erase=(), out_prefix=None,
            rotate=True):
    src = analyse_source(image, box, erase)
    src_mask, specks = drop_specks(src["mask"])
    font = shape.load(font_path)
    glyphs = font.shape(text, features)
    if font.bounds(glyphs) is None:
        raise ValueError("text renders no ink with this font")
    missing = sorted({f"U+{ord(text[g['cluster']]):04X}" for g in glyphs
                      if g["name"] == ".notdef"})
    scale, origin4, angle = fit_transform(font, glyphs, src_mask, rotate)

    H, W = src_mask.shape
    cover = font.render(glyphs, scale, origin4, (H, W), angle, supersample=2)
    font_mask = cover > 0.5

    inter = int((src_mask & font_mask).sum())
    union = int((src_mask | font_mask).sum())
    h_s, h_f = holes(src_mask, src["box"]), holes(font_mask, src["box"])
    lost, extra = match_holes(h_s, h_f)
    lost = [h for h in lost if not split_counter(h, h_s, h_f, src["soft"])]
    judged = [judge_font_hole(h, src["soft"], src_mask, font_mask) for h in extra]
    blur_closed = [j for j in judged if j["verdict"] == "blur_closed_counter"]
    unsupported = [j for j in judged if j["verdict"] == "unsupported_hole"]
    excused = np.zeros(src_mask.shape, np.uint8)
    for h, j in zip(extra, judged):
        if j["verdict"] == "blur_closed_counter":
            excused |= h["mask"].astype(np.uint8)
    if excused.any():
        r_ = int(round(HOLE_MARGIN * UP))
        excused = cv2.dilate(excused, cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, (2 * r_ + 1, 2 * r_ + 1)))
    d_sf, d_fs = boundary_distances(src_mask, font_mask, excused > 0)
    both = np.concatenate([d_sf, d_fs])
    n_s, un_s = components(src_mask, font_mask, src["box"])
    n_f, un_f = components(font_mask, src_mask, src["box"])

    def r(v):
        return None if not np.isfinite(v) else round(float(v), 3)

    x0, y0 = src["box"][:2]
    result = {
        "font": str(font_path), "text": text, "image": str(image), "box": list(src["box"]),
        "features": shape.parse_features(features),
        "glyphs": [g["name"] for g in glyphs], "missing_characters": missing,
        "iou": round(inter / max(union, 1), 4),
        "boundary_mean_px": r(both.mean()), "boundary_p95_px": r(np.percentile(both, 95)),
        "boundary_max_px": r(both.max()),
        "boundary_p95_source_to_font_px": r(np.percentile(d_sf, 95)),
        "boundary_p95_font_to_source_px": r(np.percentile(d_fs, 95)),
        "pass": bool(np.percentile(both, 95) <= 1.0 and not un_s and not un_f and not missing
                     and not lost and not unsupported),
        "transform": {
            "scale_px_per_unit": round(scale / UP, 6),
            "pa_height_px": round(600 * scale / UP, 2),
            "origin_x": round(x0 + origin4[0] / UP, 3),
            "origin_y": round(y0 + origin4[1] / UP, 3),
            "angle_deg_clockwise": round(angle, 3)},
        "colours_rgb": {"background": [int(round(float(v))) for v in src["bg"][::-1]],
                        "ink": [int(round(float(v))) for v in src["ink"][::-1]]},
        "components": {"source": n_s, "font": n_f, "source_specks_ignored": specks,
                       "source_unmatched": un_s, "font_unmatched": un_f},
        "holes": {"source": len(h_s), "font": len(h_f),
                  "source_unmatched_at": [h["at"] for h in lost],
                  "blur_closed": len(blur_closed), "unsupported": len(unsupported),
                  "blur_closed_counter": blur_closed, "unsupported_hole": unsupported},
    }
    if out_prefix:
        write_images(out_prefix, src, src_mask, font_mask, cover)
    return result


def write_images(prefix, src, src_mask, font_mask, cover):
    prefix = Path(prefix)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    ov = np.zeros((*src_mask.shape, 3), np.uint8)
    ov[src_mask & ~font_mask] = (40, 40, 230)     # source only: red (BGR)
    ov[font_mask & ~src_mask] = (40, 210, 40)     # font only: green
    ov[src_mask & font_mask] = (205, 205, 205)    # both: grey
    cv2.imwrite(f"{prefix}_overlay.png", ov)
    h, w = src["crop"].shape[:2]
    a = cv2.resize(cover, (w, h), interpolation=cv2.INTER_AREA)[..., None]
    repro = np.round(src["bg"] * (1 - a) + src["ink"] * a).astype(np.uint8)
    cv2.imwrite(f"{prefix}_repro.png", repro)


def load_lines():
    return json.loads((ROOT / "tools" / "lines.json").read_text("utf-8"))


def merge_features(line_features, features):
    return {**shape.parse_features(line_features), **shape.parse_features(features)}


def run_line(line, font=None, features=None, outdir=None, rotate=True,
             with_default=True):
    """Score one lines.json entry with its features (plus `features`); also
    score without ss02 (the font's default) under the key "default"."""
    outdir = Path(outdir or ROOT / "work" / "compare")
    font = font or ROOT / "fonts" / f"Sathiyam-{line['style'].capitalize()}.ttf"
    if not Path(font).exists():
        return {"id": line["id"], "skipped": f"font not built: {Path(font).name}"}
    feats = merge_features(line.get("features"), features)
    args = (font, line["text"], ROOT / line["image"], line["box"])
    res = compare(*args, feats, line.get("erase", ()), outdir / line["id"], rotate)
    res = {"id": line["id"], "style": line["style"], **res}
    plain = {k: v for k, v in feats.items() if k != "ss02"}
    if with_default and plain != feats:
        f = shape.load(font)
        same = f.shape(line["text"], plain) == f.shape(line["text"], feats)
        other = res if same else compare(*args, plain, line.get("erase", ()),
                                         None, rotate)
        res["default"] = {k: other[k] for k in SCORE_KEYS}
    (outdir / f"{line['id']}.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=1), "utf-8")
    return res


SCORE_KEYS = ("iou", "boundary_mean_px", "boundary_p95_px", "boundary_max_px", "pass",
              "holes")


def hole_counts(h):
    return f"{len(h['source_unmatched_at'])}/{h['blur_closed']}/{h['unsupported']}"


def table(results):
    print(f"{'id':12s}{'IoU':>7s}{'mean':>7s}{'p95':>7s}{'max':>7s}{'comp s/f':>10s}"
          f"{'unm s/f':>9s}{'holes s/f':>11s}{'lost/bc/uns':>13s}  {'result':6s} "
          f"| no ss02:  IoU    p95  result lost/bc/uns")
    for r in results:
        if "iou" not in r:
            print(f"{r['id']:12s}{r.get('skipped') or r.get('error')}")
            continue
        c, h = r["components"], r["holes"]
        num = lambda v: "   inf" if v is None else f"{v:7.2f}"
        comp = f"{c['source']}/{c['font']}"
        unm = f"{len(c['source_unmatched'])}/{len(c['font_unmatched'])}"
        hol = f"{h['source']}/{h['font']}"
        verdict = "PASS" if r["pass"] else "fail"
        d = r.get("default")
        second = "" if d is None else (
            f"| {d['iou']:12.3f}{num(d['boundary_p95_px'])}"
            f"    {'PASS' if d['pass'] else 'fail'} {hole_counts(d['holes']):>11s}")
        if r["missing_characters"]:
            verdict += " (missing " + " ".join(r["missing_characters"]) + ")"
        print(f"{r['id']:12s}{r['iou']:7.3f}{num(r['boundary_mean_px'])}"
              f"{num(r['boundary_p95_px'])}{num(r['boundary_max_px'])}{comp:>10s}"
              f"{unm:>9s}{hol:>11s}{hole_counts(h):>13s}  {verdict:6s} {second}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--ids", help="comma-separated ids/globs from lines.json")
    ap.add_argument("--line", help="one id from lines.json")
    ap.add_argument("--font")
    ap.add_argument("--text")
    ap.add_argument("--image")
    ap.add_argument("--box", help="x0,y0,x1,y1 (x1,y1 exclusive)")
    ap.add_argument("--erase", action="append", default=[])
    ap.add_argument("--features", default="")
    ap.add_argument("--out", help="output prefix (ad hoc) or directory (--all/--line)")
    ap.add_argument("--no-rotate", action="store_true")
    args = ap.parse_args()
    rotate = not args.no_rotate

    if args.all or args.ids or args.line:
        pats = (args.line or args.ids or "*").split(",")
        lines = [l for l in load_lines() if any(fnmatch.fnmatch(l["id"], p) for p in pats)]
        outdir = Path(args.out or ROOT / "work" / "compare")
        outdir.mkdir(parents=True, exist_ok=True)
        results = []
        for line in lines:
            try:
                results.append(run_line(line, args.font, args.features, outdir, rotate))
            except Exception as e:  # keep going; report per line
                results.append({"id": line["id"], "error": f"{type(e).__name__}: {e}"})
        if args.line and results and "iou" in results[0]:
            print(json.dumps(results[0], ensure_ascii=False, indent=1))
        # merge into the existing summary so partial runs do not discard lines
        path = outdir / "summary.json"
        old = json.loads(path.read_text("utf-8")) if path.exists() else []
        merged = {r["id"]: r for r in old}
        merged.update({r["id"]: r for r in results})
        order = [l["id"] for l in load_lines()]
        path.write_text(json.dumps([merged[i] for i in order if i in merged],
                                   ensure_ascii=False, indent=1), "utf-8")
        table(results)
        sys.exit(1 if any("error" in r for r in results) else 0)

    if not (args.font and args.text and args.image and args.box):
        ap.error("need --font --text --image --box, or --line / --all")
    box = [int(v) for v in args.box.split(",")]
    erase = [[int(v) for v in e.split(",")] for e in args.erase]
    res = compare(args.font, args.text, args.image, box, args.features, erase,
                  args.out or ROOT / "work" / "compare" / "adhoc", rotate)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
