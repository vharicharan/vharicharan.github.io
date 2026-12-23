#!/usr/bin/env python3
"""Shape text with HarfBuzz and rasterise it with FreeType.

Library:
    font = load(path)
    glyphs = font.shape(text, features)          # names, clusters, positions
    path = font.outline(glyphs)                  # fontTools RecordingPen, font units
    img = font.render(glyphs, scale, origin, size, angle, supersample)
CLI:
    python tools/shape.py FONT.ttf "text" [--features ss01] [--png out.png]

Coordinates: scale is pixels per font unit; origin is the image position (y
down) of the text origin on the baseline; angle is in degrees, clockwise on
screen. Pixel (0,0) covers the square [0,1)x[0,1).
"""
import argparse
import math
from functools import lru_cache

import cv2
import freetype
import numpy as np
import uharfbuzz as hb
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


def parse_features(spec):
    """'ss01,kern=0' -> {'ss01': True, 'kern': 0}; dicts pass through."""
    if not spec:
        return {}
    if isinstance(spec, dict):
        return spec
    if not isinstance(spec, str):
        spec = ",".join(spec)
    out = {}
    for item in filter(None, (s.strip() for s in spec.split(","))):
        tag, _, value = item.partition("=")
        out[tag] = int(value) if value else True
    return out


class Font:
    def __init__(self, path):
        self.path = str(path)
        blob = hb.Blob.from_file_path(self.path)
        self.hbfont = hb.Font(hb.Face(blob))
        self.tt = TTFont(self.path)
        self.upem = self.tt["head"].unitsPerEm
        self.order = self.tt.getGlyphOrder()
        self.face = freetype.Face(self.path)

    def shape(self, text, features=None):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, parse_features(features))
        out, x = [], 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append({"name": self.order[info.codepoint], "gid": info.codepoint,
                        "cluster": info.cluster, "x": x + pos.x_offset,
                        "y": pos.y_offset, "advance": pos.x_advance})
            x += pos.x_advance
        return out

    def outline(self, glyphs):
        pen = RecordingPen()
        glyphset = self.tt.getGlyphSet()
        for g in glyphs:
            glyphset[g["name"]].draw(TransformPen(pen, (1, 0, 0, 1, g["x"], g["y"])))
        return pen

    def bounds(self, glyphs):
        """Ink bounds (xMin, yMin, xMax, yMax) in font units, or None."""
        glyf = self.tt["glyf"]
        box = None
        for g in glyphs:
            gl = glyf[g["name"]]
            if not getattr(gl, "numberOfContours", 0):
                continue
            b = (gl.xMin + g["x"], gl.yMin + g["y"], gl.xMax + g["x"], gl.yMax + g["y"])
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]),
                                         max(box[2], b[2]), max(box[3], b[3]))
        return box

    def render(self, glyphs, scale, origin, size, angle=0.0, supersample=4):
        """Antialiased coverage image (float32 0..1) of shape size=(h, w)."""
        h, w = size
        ss = supersample
        H, W = h * ss, w * ss
        canvas = np.zeros((H, W), np.uint8)
        S = scale * ss
        cos, sin = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        # Load unscaled outlines at a large ppem, then let FreeType scale them.
        ppem = 1000
        k = S * self.upem / ppem
        # y-up matrix; a clockwise screen rotation is negative in y-up space.
        matrix = freetype.Matrix(int(round(k * cos * 0x10000)), int(round(k * sin * 0x10000)),
                                 int(round(-k * sin * 0x10000)), int(round(k * cos * 0x10000)))
        self.face.set_pixel_sizes(0, ppem)
        flags = freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_NO_BITMAP
        for g in glyphs:
            ux, uy = g["x"] * S, -g["y"] * S
            px = origin[0] * ss + cos * ux - sin * uy
            py = origin[1] * ss + sin * ux + cos * uy
            ix, iy = math.floor(px), math.floor(py)
            delta = freetype.Vector(int(round((px - ix) * 64)), int(round(-(py - iy) * 64)))
            self.face.set_transform(matrix, delta)
            self.face.load_glyph(g["gid"], flags | freetype.FT_LOAD_RENDER)
            slot = self.face.glyph
            bm = slot.bitmap
            if not bm.width or not bm.rows:
                continue
            arr = np.array(bm.buffer, np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width]
            x0, y0 = ix + slot.bitmap_left, iy - slot.bitmap_top
            cx0, cy0 = max(x0, 0), max(y0, 0)
            cx1, cy1 = min(x0 + bm.width, W), min(y0 + bm.rows, H)
            if cx1 <= cx0 or cy1 <= cy0:
                continue
            region = canvas[cy0:cy1, cx0:cx1]
            np.maximum(region, arr[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0], out=region)
        img = canvas.astype(np.float32) / 255.0
        if ss > 1:
            img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        return img


@lru_cache(maxsize=8)
def _load(path, mtime):
    return Font(path)


def load(path):
    import os
    return _load(str(path), os.path.getmtime(path))


def render_text(font_path, text, scale=0.1, features=None, pad=8):
    """Convenience: tight antialiased image of a string."""
    font = load(font_path)
    glyphs = font.shape(text, features)
    box = font.bounds(glyphs) or (0, 0, 1, 1)
    w = int(math.ceil((box[2] - box[0]) * scale)) + 2 * pad
    h = int(math.ceil((box[3] - box[1]) * scale)) + 2 * pad
    origin = (pad - box[0] * scale, pad + box[3] * scale)
    return font.render(glyphs, scale, origin, (h, w)), glyphs


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("font")
    ap.add_argument("text")
    ap.add_argument("--features", default="")
    ap.add_argument("--positions", action="store_true")
    ap.add_argument("--png")
    ap.add_argument("--px", type=float, default=100, help="pixels per 1000 units for --png")
    args = ap.parse_args()
    font = load(args.font)
    glyphs = font.shape(args.text, args.features)
    print(" ".join(g["name"] for g in glyphs))
    if args.positions:
        for g in glyphs:
            print(f"{g['name']:30s} x={g['x']} y={g['y']} adv={g['advance']} cl={g['cluster']}")
    if args.png:
        img, _ = render_text(args.font, args.text, args.px / font.upem, args.features)
        cv2.imwrite(args.png, np.round(255 * (1 - img)).astype(np.uint8))


if __name__ == "__main__":
    main()
