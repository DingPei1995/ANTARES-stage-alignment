"""Evaluation of the edge-based riser corners (edge_fit.py) for the memo of 2026-12-12 (riser_edges).

1. synthetic photo of the tests (corners known): rough corners ±15 px, blur and noise;
2. the gating plate photo of the tests (tests/data): rough corners ±15 px, and one click per edge;
3. photos of the owner (photos/): mounted in the chamber seen from the front, gating plate tilted, gating plate from
   above (as a two-corner photo: top edge + the two side edges), and the two standard plates (left column, middle and
   bottom) of a photo through a plastic box (the other three plates there are not standard); rough guides ±20 px.

A "success" is all corners within 2 px of the corners found from the reference guides. Writes results.md here.
Usage:  python docs/reports/src/riser_edges_2026-12-12/evaluate.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image as PILImage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]  # docs/reports/src/<topic>/ -> repository root (parents[4] of this file)
sys.path[:0] = [str(HERE), str(ROOT / "src"), str(ROOT / "tests")]

from edge_fit import Image, blur, corners_from_clicks, corners_from_rough, intersect, refine_edge  # noqa: E402

rng = np.random.default_rng(0)
lines = ["# Results", ""]


def say(text=""):
    print(text)
    lines.append(text)


def load(path):
    return np.asarray(PILImage.open(path).convert("RGB"))


def trials(img, ref, rough, jitter, n, **kw):
    ok, devs = 0, []
    for _ in range(n):
        try:
            c, _ = corners_from_rough(img, rough + rng.uniform(-jitter, jitter, rough.shape), **kw)
            d = np.linalg.norm(c - ref, axis=1)
        except ValueError:
            d = np.full(len(ref), np.inf)
        ok += bool(np.all(d < 2))
        devs.append(d)
    devs = np.array(devs)
    return ok / n, np.median(devs[np.isfinite(devs).all(axis=1)], axis=0)


def synthetic():
    from test_photo import PHOTO_CORNERS, synthetic_photo
    say("## 1. Synthetic photo (corners known, about 52 px/mm), rough corners ±15 px, 20 trials")
    say("")
    say("| blur σ (px) | noise σ (grey levels) | corner error RMS (px) | max (px) |")
    say("|---|---|---|---|")
    truth = np.array(PHOTO_CORNERS) - 0.5  # synthetic_photo samples pixel (x, y) at x + 0.5: centres at integers here
    base, _ = synthetic_photo()
    for sb, noise in ((0, 0), (2, 5), (4, 10), (6, 20)):
        rgb = base.astype(float)
        if sb:
            rgb = np.stack([blur(rgb[..., k], sb) for k in range(3)], -1)
        img = Image(np.clip(rgb + rng.normal(0, noise, rgb.shape), 0, 255))
        d = np.array([np.linalg.norm(corners_from_rough(img, truth + rng.uniform(-15, 15, (4, 2)))[0] - truth, axis=1)
                      for _ in range(20)])
        say(f"| {sb} | {noise} | {np.sqrt((d ** 2).mean()):.2f} | {d.max():.2f} |")
    say("")


def test_photo():
    say("## 2. Gating plate photo of the tests (800 x 850 px, oblique)")
    say("")
    hand = np.array([(207.5, 212.0), (543.5, 298.0), (466.5, 624.0), (128.0, 542.0)])  # clicked by hand
    img = Image(load(ROOT / "tests" / "data" / "gating_plate_photo.jpg"))
    ref, info = corners_from_rough(img, hand)
    say(f"- from the hand-clicked corners: moved by {', '.join(f'{x:.1f}' for x in np.linalg.norm(ref - hand, axis=1))}"
        f" px; edge fit rms {', '.join(f'{r:.2f}' for r, _ in info)} px")
    rate, med = trials(img, ref, hand, 15, 100)
    say(f"- rough corners ±15 px: {rate:.0%} succeed; median deviation {', '.join(f'{x:.2f}' for x in med)} px")
    ok = 0
    for _ in range(40):
        clicks = []
        for i in range(4):
            a, b = ref[i], ref[(i + 1) % 4]
            u = (b - a) / np.linalg.norm(b - a)
            clicks.append(a + (b - a) * rng.uniform(0.2, 0.8) + np.array([-u[1], u[0]]) * rng.uniform(-6, 6))
        try:
            c, _ = corners_from_clicks(img, clicks)
            ok += bool(np.all(np.linalg.norm(c - ref, axis=1) < 2))
        except ValueError:
            pass
    say(f"- one click per edge (anywhere in its middle 60 %, ±6 px across): {ok / 40:.0%} succeed")
    say("")


OWNER = {  # rough guides read by eye (photo pixels): (file, corners of the riser front face)
    "mounted_front": ("mounted_front", [(550, 424), (918, 424), (918, 946), (550, 946)]),
    "gating_tilted": ("gating_tilted", [(520, 1053), (1040, 1150), (953, 1646), (439, 1548)]),
    "box, middle left": ("standard_box", [(275, 985), (455, 980), (458, 1112), (285, 1122)]),
    "box, bottom left": ("standard_box", [(293, 1342), (470, 1338), (472, 1468), (305, 1470)]),
}


def owner_photos():
    say("## 3. Photos of the owner, rough guides ±20 px, 30 trials")
    say("")
    say("| photo | edge fit rms (px) | success | median deviation (px) |")
    say("|---|---|---|---|")
    for name, (file, rough) in OWNER.items():
        img = Image(load(HERE / "photos" / f"{file}.jpg"))
        rough = np.array(rough, float)
        ref, info = corners_from_rough(img, rough)
        rate, med = trials(img, ref, rough, 20, 30)
        say(f"| {name} | {', '.join(f'{r:.2f}' for r, _ in info)} | {rate:.0%} | {', '.join(f'{x:.2f}' for x in med)} |")
        figure(img_rgb=load(HERE / "photos" / f"{file}.jpg"), corners=ref, rough=rough,
               name=name.replace(", ", "_").replace(" ", "_"))
    # two-corner photo: the top edge and the two side edges only
    img = Image(load(HERE / "photos" / "gating_above.jpg"))
    tl, tr, bl, br = (np.array(p, float) for p in ((507, 1335), (1023, 1338), (504, 1604), (1020, 1604)))
    inside = (tl + tr + bl + br) / 4

    def two(tl, tr, bl, br):
        top = refine_edge(img, tl, tr, inside=inside)[:2]
        left = refine_edge(img, bl, tl, inside=inside)[:2]
        right = refine_edge(img, tr, br, inside=inside)[:2]
        return np.array([intersect(left, top), intersect(top, right)])

    ref = two(tl, tr, bl, br)
    ok, devs = 0, []
    for _ in range(30):
        try:
            d = np.linalg.norm(two(*(p + rng.uniform(-20, 20, 2) for p in (tl, tr, bl, br))) - ref, axis=1)
        except ValueError:
            d = np.full(2, np.inf)
        ok += bool(np.all(d < 2))
        devs.append(d)
    devs = np.array(devs)
    med = np.median(devs[np.isfinite(devs).all(axis=1)], axis=0)
    say(f"| gating_above (two corners: top + side edges) | – | {ok / 30:.0%} | {', '.join(f'{x:.2f}' for x in med)} |")
    say("")


def figure(img_rgb, corners, rough, name):
    """The fitted outline (green) and the rough guide (red), cropped around the riser, and the four corners zoomed."""
    from PIL import ImageDraw
    im = PILImage.fromarray(img_rgb)
    d = ImageDraw.Draw(im)
    d.line([tuple(p) for p in rough] + [tuple(rough[0])], fill=(255, 0, 0), width=1)
    d.line([tuple(p) for p in corners] + [tuple(corners[0])], fill=(0, 255, 0), width=1)
    x0, y0 = corners.min(axis=0) - 60
    x1, y1 = corners.max(axis=0) + 60
    crop = im.crop((int(x0), int(y0), int(x1), int(y1)))
    crop = crop.resize((480, int(480 * crop.height / crop.width)))
    tiles = [im.crop((int(x) - 30, int(y) - 30, int(x) + 30, int(y) + 30)).resize((180, 180), PILImage.NEAREST)
             for x, y in corners]
    out = PILImage.new("RGB", (480 + 360, max(crop.height, 360)), "white")
    out.paste(crop, (0, 0))
    for i, t in enumerate(tiles):
        out.paste(t, (480 + 180 * (i % 2), 180 * (i // 2)))
    (HERE / "figures").mkdir(exist_ok=True)
    out.save(HERE / "figures" / f"{name}.png")


if __name__ == "__main__":
    synthetic()
    test_photo()
    owner_photos()
    (HERE / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
