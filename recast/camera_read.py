"""Camera Read: split a clip into shots and measure each shot's camera move. CPU only (OpenCV).

1. Cut split on a small proxy (HSV histogram distance, adaptive threshold, minimum shot length).
2. Motion per shot: tracked features (Lucas-Kanade) + a RANSAC similarity fit per frame pair give
   pan, tilt, zoom and roll; the high-frequency part is shake; the residual spread of the inliers is
   a parallax signal (high = the camera body travelled, low = it only turned or zoomed).
3. Each shot gets a plain label (locked-off, pan, tilt, push-in, pull-out, roll, handheld, travel)
   and a reusable, subject-neutral prompt line for video models.

Labels are guides: in fast action, subject motion can read as shake. Check them by eye.

CLI:  python -m recast.camera_read clip.mp4 [--out shots.csv] [--json shots.json]
"""
from __future__ import annotations

import csv
import json
import math
import sys

import numpy as np

PROXY_W = 480
PROXY_FPS = 15.0


def read_proxy(path, width=PROXY_W, fps=PROXY_FPS, max_frames=None):
    """Grey + colour frames at ~fps, `width` px wide. Returns (gray list, bgr list, times, src_fps, size)."""
    import cv2
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise ValueError(f"Can't open the video {path}")
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    step = max(1, int(round(src_fps / fps)))
    h = int(round(H * width / max(1, W))) // 2 * 2
    grays, bgrs, times = [], [], []
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        if i % step == 0:
            sm = cv2.resize(fr, (width, h), interpolation=cv2.INTER_AREA)
            bgrs.append(sm)
            grays.append(cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY))
            times.append(i / src_fps)
            if max_frames and len(grays) >= max_frames:
                break
        i += 1
    cap.release()
    return grays, bgrs, np.asarray(times), float(src_fps), (W, H)


def find_cuts(bgrs, threshold=0.35, min_len=6, k=3.0):
    """Indices where a new shot starts (always includes 0)."""
    import cv2
    hists = []
    for b in bgrs:
        hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV)
        hh = cv2.calcHist([hsv], [0, 1], None, [32, 16], [0, 180, 0, 256])
        cv2.normalize(hh, hh)
        hists.append(hh)
    d = np.zeros(len(hists))
    for i in range(1, len(hists)):
        d[i] = cv2.compareHist(hists[i - 1], hists[i], cv2.HISTCMP_BHATTACHARYYA)
    cuts = [0]
    for i in range(1, len(d)):
        lo = max(1, i - 12)
        base = np.median(d[lo:i]) if i > lo else 0.0
        if d[i] > threshold and d[i] > k * max(base, 0.03) and i - cuts[-1] >= min_len:
            cuts.append(i)
    if len(cuts) > 1 and len(hists) - cuts[-1] < min_len:   # a stub at the very end joins the last shot
        cuts.pop()
    return cuts, d


def frame_motion(g0, g1):
    """Similarity fit between two grey frames -> (dx, dy, scale, roll_deg, residual_px) or None."""
    import cv2
    p0 = cv2.goodFeaturesToTrack(g0, maxCorners=400, qualityLevel=0.01, minDistance=7, blockSize=7)
    if p0 is None or len(p0) < 12:
        return None
    p1, st, _ = cv2.calcOpticalFlowPyrLK(g0, g1, p0, None, winSize=(21, 21), maxLevel=3)
    if p1 is None:
        return None
    a, b = p0[st == 1], p1[st == 1]
    if len(a) < 12:
        return None
    M, inl = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if M is None:
        return None
    s = math.hypot(M[0, 0], M[1, 0])
    rot = math.degrees(math.atan2(M[1, 0], M[0, 0]))
    inl = inl.ravel().astype(bool)
    pred = a[inl] @ M[:, :2].T + M[:, 2]
    res = float(np.median(np.linalg.norm(b[inl] - pred, axis=1))) if inl.any() else 0.0
    # translation of the frame centre
    cx, cy = g0.shape[1] / 2, g0.shape[0] / 2
    c1 = M[:, :2] @ np.array([cx, cy]) + M[:, 2]
    return float(c1[0] - cx), float(c1[1] - cy), float(s), float(rot), res


def _hf(x, win=5):
    """High-frequency part of a 1-D signal (minus a centred moving average)."""
    x = np.asarray(x, float)
    if len(x) < win:
        return x - x.mean() if len(x) else x
    k = np.ones(win) / win
    return x - np.convolve(np.pad(x, win // 2, mode="edge"), k, mode="valid")[:len(x)]


def label_shot(m, width, height):
    pan = -m["dx"] / width        # image moves left -> camera pans right (+)
    tilt = -m["dy"] / height      # image moves down  -> camera tilts up (+ means up)
    zoom = m["zoom"]
    roll = m["roll"]
    tags = []
    if zoom > 1.08:
        tags.append("push-in")
    elif zoom < 1 / 1.08:
        tags.append("pull-out")
    if abs(pan) > 0.12:
        tags.append("pan right" if pan > 0 else "pan left")
    if abs(tilt) > 0.12:
        tags.append("tilt up" if tilt > 0 else "tilt down")
    if abs(roll) > 4:
        tags.append("roll")
    if m["parallax"] > 0.9 and (tags or zoom > 1.03 or zoom < 0.97):
        tags.append("travel")
    if m["shake"] > 0.0035:
        tags.append("handheld")
    if not tags:
        tags = ["locked-off"]
    return tags, pan, tilt


PROMPTS = {
    "locked-off": "a locked-off camera holds a steady frame on {subject}",
    "push-in": "the camera pushes in slowly toward {subject}",
    "pull-out": "the camera pulls back, revealing more of the scene around {subject}",
    "pan right": "the camera pans right, following {subject}",
    "pan left": "the camera pans left, following {subject}",
    "tilt up": "the camera tilts up from {subject} toward what rises above",
    "tilt down": "the camera tilts down onto {subject}",
    "roll": "the horizon rolls as the camera banks",
    "travel": "the camera travels through the space, foreground sliding past with strong parallax",
    "handheld": "handheld, with a slight organic shake",
}


def prompt_for(tags, subject="{subject}"):
    parts = [PROMPTS[t].format(subject=subject) for t in tags if t in PROMPTS]
    s = "; ".join(parts)
    return (s[0].upper() + s[1:] + ".") if s else ""


def read_clip(path, threshold=0.35, min_shot_sec=0.4, max_frames=None, subject="{subject}"):
    grays, bgrs, times, src_fps, (W, H) = read_proxy(path, max_frames=max_frames)
    if not grays:
        raise ValueError("No frames read.")
    pw, ph = grays[0].shape[1], grays[0].shape[0]
    min_len = max(2, int(round(min_shot_sec * PROXY_FPS)))
    cuts, _ = find_cuts(bgrs, threshold=threshold, min_len=min_len)
    bounds = cuts + [len(grays)]
    shots = []
    for si in range(len(cuts)):
        a, b = bounds[si], bounds[si + 1]
        dxs, dys, ss, rs, res = [], [], [], [], []
        for i in range(a + 1, b):
            r = frame_motion(grays[i - 1], grays[i])
            if r is None:
                continue
            dxs.append(r[0]); dys.append(r[1]); ss.append(r[2]); rs.append(r[3]); res.append(r[4])
        m = {"dx": float(np.sum(dxs)) if dxs else 0.0, "dy": float(np.sum(dys)) if dys else 0.0,
             "zoom": float(np.prod(ss)) if ss else 1.0, "roll": float(np.sum(rs)) if rs else 0.0,
             "parallax": float(np.median(res)) if res else 0.0,
             "shake": float(np.sqrt(np.mean(_hf(dxs) ** 2 + _hf(dys) ** 2)) / pw) if len(dxs) > 3 else 0.0}
        tags, pan, tilt = label_shot(m, pw, ph)
        t0 = float(times[a])
        t1 = float(times[b]) if b < len(times) else float(times[-1] + 1.0 / PROXY_FPS)
        shots.append({"shot": si + 1, "start": round(t0, 2), "end": round(t1, 2), "duration": round(t1 - t0, 2),
                      "label": ", ".join(tags), "pan_widths": round(pan, 3), "tilt_heights": round(tilt, 3),
                      "zoom": round(m["zoom"], 3), "roll_deg": round(m["roll"], 2),
                      "parallax_px": round(m["parallax"], 2), "shake": round(m["shake"], 4),
                      "prompt": prompt_for(tags, subject)})
    return {"file": path, "size": [W, H], "fps": src_fps, "shots": shots,
            "note": "Measured on a 480 px proxy at 15 fps. Labels are guides; check fast action by eye."}


def write_csv(report, path):
    keys = ["shot", "start", "end", "duration", "label", "pan_widths", "tilt_heights", "zoom", "roll_deg",
            "parallax_px", "shake", "prompt"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for s in report["shots"]:
            w.writerow({k: s[k] for k in keys})
    return path


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Read the camera moves in a clip.")
    ap.add_argument("clip")
    ap.add_argument("--out", help="CSV shot list")
    ap.add_argument("--json", help="JSON report")
    ap.add_argument("--threshold", type=float, default=0.35)
    ap.add_argument("--subject", default="{subject}")
    a = ap.parse_args(argv)
    rep = read_clip(a.clip, threshold=a.threshold, subject=a.subject)
    if a.out:
        write_csv(rep, a.out)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
    for s in rep["shots"]:
        print(f"#{s['shot']:>3} {s['start']:>7.2f}-{s['end']:<7.2f} {s['label']:<28} {s['prompt']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
