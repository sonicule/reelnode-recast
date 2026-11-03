"""Composite a matted subject over a plate. CPU only, numpy + Pillow.

Adapted from REEL/NODE Motion's composite step. The subject is cut out with its matte,
scaled so its tallest pose fills `height` of the plate, its feet placed at (`x`, `floor`),
edges softened by `feather` px and optionally tone-matched to the plate.

    out, report = composite_frames(fg, matte, plate, x=0.5, floor=0.92, height=0.7,
                                   feather=1.5, tone=0.35, plate_mode="loop")

fg     uint8 [n, h, w, 3]   subject frames (e.g. an H3 character-swap render)
matte  uint8 [n, h, w]      0..255 (Alpha Gen soft matte, SAM3 mask, ...)
plate  uint8 [m, H, W, 3]   background: one still (m = 1) or a video
"""
from __future__ import annotations

import math

import numpy as np

PLATE_MODES = ("loop", "hold", "still")


def blur(a, sigma):
    """Separable gaussian on a float [H, W] array."""
    if sigma <= 0:
        return a
    r = max(1, int(math.ceil(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k, mode="valid"), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode="edge"), k, mode="valid"), 1, a)


def subject_box(matte, thr=128):
    """Union bounding box [x0, y0, x1, y1] of the subject over all frames (pixels)."""
    on = matte >= thr
    ys = np.flatnonzero(on.any(axis=(0, 2)))
    xs = np.flatnonzero(on.any(axis=(0, 1)))
    if not len(ys):
        raise ValueError("The matte is empty: nobody found to composite.")
    return [int(xs[0]), int(ys[0]), int(xs[-1]) + 1, int(ys[-1]) + 1]


def plate_index(k, m, mode):
    if m <= 1 or mode == "still":
        return 0
    if mode == "loop":
        return k % m
    return min(k, m - 1)  # hold


def composite_frames(fg, matte, plate, x=0.5, floor=0.92, height=0.7, feather=1.5, tone=0.35, plate_mode="loop"):
    from PIL import Image
    if plate_mode not in PLATE_MODES:
        raise ValueError(f"plate_mode must be one of {PLATE_MODES}")
    fg = np.asarray(fg, np.uint8)
    mt = np.asarray(matte, np.uint8)
    plate = np.asarray(plate, np.uint8)
    if mt.ndim == 4:
        mt = mt[..., 0]
    if plate.ndim == 3:
        plate = plate[None]
    if mt.shape[1:3] != fg.shape[1:3]:
        mt = np.stack([np.asarray(Image.fromarray(m).resize((fg.shape[2], fg.shape[1]), Image.BILINEAR)) for m in mt])
    n = min(len(fg), len(mt))
    fg, mt = fg[:n], mt[:n]
    bx0, by0, bx1, by1 = subject_box(mt)
    m = len(plate)
    PH, PW = plate.shape[1:3]
    s = float(height) * PH / max(1, by1 - by0)
    fw, fh = max(2, int(round(fg.shape[2] * s))), max(2, int(round(fg.shape[1] * s)))
    ox = int(round(x * PW - (bx0 + bx1) / 2 * s))
    oy = int(round(floor * PH - by1 * s))
    X0, Y0 = max(0, ox), max(0, oy)
    X1, Y1 = min(PW, ox + fw), min(PH, oy + fh)
    if X1 <= X0 or Y1 <= Y0:
        raise ValueError("The subject lands outside the plate: check x / floor / height.")
    gain = np.ones(3, np.float32)
    off = np.zeros(3, np.float32)
    if tone > 0:
        sel = mt >= 128
        fpx = fg[sel].astype(np.float32)
        ppx = plate[0][Y0:Y1, X0:X1].reshape(-1, 3).astype(np.float32)
        if len(fpx) > 50 and len(ppx) > 50:
            fm, fs = fpx.mean(0), fpx.std(0) + 1e-3
            pm, ps = ppx.mean(0), ppx.std(0) + 1e-3
            g_full = np.clip(ps / fs, 0.6, 1.6)
            gain = 1 + (g_full - 1) * float(tone)
            off = (pm - fm * g_full) * float(tone)
    out = np.empty((n, PH, PW, 3), np.uint8)
    sig = float(feather) * max(s, 0.5)
    sx0, sy0 = X0 - ox, Y0 - oy
    for i in range(n):
        f = np.asarray(Image.fromarray(fg[i]).resize((fw, fh), Image.LANCZOS), np.float32)
        a = np.asarray(Image.fromarray(mt[i]).resize((fw, fh), Image.BILINEAR), np.float32) / 255.0
        if sig > 0.3:
            a = blur(a, sig)
        f = np.clip(f * gain + off, 0, 255)
        aa = a[sy0:sy0 + (Y1 - Y0), sx0:sx0 + (X1 - X0), None]
        bg = np.array(plate[plate_index(i, m, plate_mode)], np.float32)
        bg[Y0:Y1, X0:X1] = f[sy0:sy0 + (Y1 - Y0), sx0:sx0 + (X1 - X0)] * aa + bg[Y0:Y1, X0:X1] * (1 - aa)
        out[i] = bg.astype(np.uint8)
    report = {"frames": int(n), "size": [PW, PH], "plate_frames": int(m), "scale": round(s, 4),
              "box": [bx0, by0, bx1, by1], "placed": [ox, oy, fw, fh],
              "clipped": bool(ox + bx0 * s < -0.5 or oy + by0 * s < -0.5 or ox + bx1 * s > PW + 0.5 or oy + by1 * s > PH + 0.5),
              "tone_gain": np.round(gain, 3).tolist(), "tone_offset": np.round(off, 1).tolist()}
    return out, report
