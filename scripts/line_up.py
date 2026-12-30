#!/usr/bin/env python3
"""Lay a render over the reference at the same size and show where they differ. Needs Pillow and numpy.

    python line_up.py reference.png render.png out.png --ref 410,300 510,300 --render 370,322 530,322

--ref and --render take the same two points in each picture, x,y in pixels: both pupils for a face, wrist and
fingertip for a hand, neck and ankle for a body. Use the same view of both, such as straight from the front.
out.png holds the reference, the render, and the render with the reference's dark lines drawn over it in red.
"""
import argparse, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); pt = lambda s: np.array([float(v) for v in s.split(",")])
p.add_argument("reference"); p.add_argument("render"); p.add_argument("out"); p.add_argument("--ref", nargs=2, type=pt, required=True); p.add_argument("--render", dest="ren", nargs=2, type=pt, required=True)
p.add_argument("--zoom", type=float, default=3.4, help="picture width as a multiple of the distance between the two points"); p.add_argument("--down", type=float, default=.12, help="how far below the points to centre, as a share of the width"); p.add_argument("--size", type=int, default=900)
a = p.parse_args()


def cut(path, two):
    i = Image.open(path).convert("RGBA"); b = Image.new("RGBA", i.size, (214, 214, 214, 255)); b.alpha_composite(i); m, d = (two[0] + two[1]) / 2, two[1] - two[0]; k = np.linalg.norm(d) * a.zoom / a.size
    if k < 1e-6: raise SystemExit("the two points are the same")
    c, s = (d / np.linalg.norm(d)) if abs(d[0]) > abs(d[1]) else (1., 0.); h = a.size / 2; o = m - k * np.array([c * h - s * h * (1 - 2 * a.down), s * h + c * h * (1 - 2 * a.down)])   # level the points when they sit side by side
    return b.convert("RGB").transform((a.size, a.size), Image.AFFINE, (k * c, -k * s, o[0], k * s, k * c, o[1]), Image.BICUBIC, fillcolor=(214, 214, 214))


def lines(i):
    g = np.asarray(i.convert("L")).astype(float); r = max(2, a.size // 90); soft = np.asarray(i.convert("L").filter(ImageFilter.MedianFilter(2 * (r // 2) + 1)).filter(ImageFilter.GaussianBlur(r))).astype(float); return (soft - g > 16) & (g < 150)


R, N = cut(a.reference, a.ref), cut(a.render, a.ren); o = np.asarray(N).astype(float) * .75 + 60; o[lines(R)] = (225, 0, 30); O = Image.new("RGB", (a.size * 3, a.size)); [O.paste(i, (k * a.size, 0)) for k, i in enumerate((R, N, Image.fromarray(o.clip(0, 255).astype("u1"))))]
d = ImageDraw.Draw(O)
try: font = ImageFont.load_default(size=a.size // 34)
except TypeError: font = ImageFont.load_default()   # Pillow before 10.1
for k, t in enumerate(("reference", "render", "reference lines over render")): d.text((k * a.size + 12, 10), t, fill=(0, 0, 0), font=font)
O.save(a.out); print("saved", a.out)
