"""
degrade.py - make a page image look like it arrived by fax.

    python cases/tools/degrade.py in.png out.png [--seed 7]

Steps: grayscale, small rotation (skew), downsample to fax resolution and back, slight blur,
1-bit threshold with speckle noise, a few faint horizontal streaks, and a fax header line.
Deterministic for a given seed, so a rebuild produces the same image.
"""

import argparse
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


def flatten(im):
    """For phone photos: crop to the sheet of paper and even out shadows, as a page fed through a fax would be.
    Typed renders (already flat and white) pass through unchanged apart from the crop."""
    small = im.resize((max(1, im.width // 8), max(1, im.height // 8)))
    px = small.load()
    w, h = small.size
    paper = lambda v: v > 140  # noqa: E731
    rows = [y for y in range(h) if sum(paper(px[x, y]) for x in range(w)) > 0.55 * w]
    cols = [x for x in range(w) if sum(paper(px[x, y]) for y in range(h)) > 0.55 * h]
    if rows and cols:
        im = im.crop((cols[0] * 8, rows[0] * 8, (cols[-1] + 1) * 8, (rows[-1] + 1) * 8))
    # divide by a heavily blurred copy (the lighting) so shadows become white paper again
    bg = im.resize((max(1, im.width // 16), max(1, im.height // 16))).filter(ImageFilter.GaussianBlur(6))
    bg = bg.resize(im.size, Image.BILINEAR)
    import numpy as np

    arr = np.asarray(im, dtype=np.float32) / np.maximum(np.asarray(bg, dtype=np.float32), 1.0) * 255.0
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return ImageOps.autocontrast(out, cutoff=1)


def fax(img, seed=0, header=None):
    rnd = random.Random(seed)
    im = flatten(ImageOps.exif_transpose(img).convert("L"))
    # fit to a letter-shaped page at about 200 dpi (1700 px wide)
    scale = min(1700 / im.width, 2200 / im.height)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    page = Image.new("L", (1700, 2200), 255)
    page.paste(im, ((1700 - im.width) // 2, (2200 - im.height) // 2))
    im = page.rotate(rnd.uniform(-1.4, 1.4), resample=Image.BICUBIC, fillcolor=255, expand=False)
    # fax resolution: ~ 100 x 200 dpi, then back up
    im = im.resize((850, 1100), Image.BILINEAR).resize((1700, 2200), Image.NEAREST)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    px = im.load()
    w, h = im.size
    thr = rnd.randint(165, 185)
    for y in range(h):
        for x in range(w):
            v = px[x, y] + rnd.randint(-16, 16)
            px[x, y] = 0 if v < thr else 255
    d = ImageDraw.Draw(im)
    for _ in range(rnd.randint(250, 450)):  # speckles
        x, y = rnd.randrange(w), rnd.randrange(h)
        d.point((x, y), fill=0)
    for _ in range(rnd.randint(2, 4)):  # faint streaks
        y = rnd.randrange(150, h - 50)
        for x in range(0, w, rnd.randint(2, 4)):
            if rnd.random() < 0.6:
                d.point((x, y), fill=0)
    if header:
        d.rectangle((0, 0, w, 40), fill=255)
        try:
            font = ImageFont.load_default(size=22)
        except TypeError:  # Pillow < 10.1
            font = ImageFont.load_default()
        d.text((24, 10), header, fill=0, font=font)
    return im.convert("RGB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--header", default=None)
    a = ap.parse_args()
    fax(Image.open(a.src), a.seed, a.header).save(a.dst)
