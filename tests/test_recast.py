"""Offline tests: python -m pytest tests (no GPU, no ComfyUI)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from recast import camera_read as CR  # noqa: E402
from recast import composite_core as CC  # noqa: E402


def _subject(n=6, h=120, w=80):
    fg = np.full((n, h, w, 3), 200, np.uint8)
    mt = np.zeros((n, h, w), np.uint8)
    mt[:, 20:110, 30:50] = 255          # a 90 px tall figure, feet at y=110
    return fg, mt


def test_feet_on_floor_and_height():
    fg, mt = _subject()
    plate = np.zeros((1, 400, 600, 3), np.uint8)
    out, rep = CC.composite_frames(fg, mt, plate, x=0.5, floor=0.9, height=0.5, feather=0, tone=0)
    on = out[0, ..., 0] > 100
    ys, xs = np.flatnonzero(on.any(1)), np.flatnonzero(on.any(0))
    assert abs((ys[-1] + 1) - 360) <= 3          # feet on the floor line
    assert abs((ys[-1] + 1 - ys[0]) - 200) <= 4  # 0.5 of the plate height
    assert abs((xs[0] + xs[-1]) / 2 - 300) <= 3  # centred
    assert out.shape == (6, 400, 600, 3) and not rep["clipped"]


def test_plate_untouched_outside_subject():
    fg, mt = _subject()
    plate = np.random.default_rng(0).integers(0, 255, (3, 200, 300, 3), dtype=np.uint8)
    out, _ = CC.composite_frames(fg, mt, plate, feather=0, tone=0, plate_mode="loop")
    assert np.array_equal(out[0, :, :20], plate[0, :, :20])
    assert np.array_equal(out[4, :, :20], plate[1, :, :20])   # looped video plate


def test_empty_matte_errors():
    fg, mt = _subject()
    try:
        CC.composite_frames(fg, mt * 0, np.zeros((1, 50, 50, 3), np.uint8))
    except ValueError as e:
        assert "empty" in str(e)
    else:
        raise AssertionError("expected an error")


def test_labels_and_prompts():
    tags, pan, _ = CR.label_shot({"dx": -200, "dy": 0, "zoom": 1.0, "roll": 0, "parallax": 0.2, "shake": 0}, 480, 270)
    assert tags == ["pan right"] and pan > 0
    assert CR.prompt_for(["push-in"], "the hero").startswith("The camera pushes in slowly toward the hero")
    tags, _, _ = CR.label_shot({"dx": 0, "dy": 0, "zoom": 1.0, "roll": 0, "parallax": 0, "shake": 0}, 480, 270)
    assert tags == ["locked-off"]


def test_camera_read_on_synthetic_pan(tmp_path):
    import cv2
    rng = np.random.default_rng(1)
    world = cv2.GaussianBlur(rng.integers(0, 255, (300, 1400, 3), dtype=np.uint8), (0, 0), 2)
    p = str(tmp_path / "pan.mp4")
    vw = cv2.VideoWriter(p, cv2.VideoWriter_fourcc(*"mp4v"), 30, (480, 270))
    for i in range(60):                       # camera pans right: the world slides left
        x = 100 + i * 8
        vw.write(cv2.resize(world[15:285, x:x + 480], (480, 270)))
    for i in range(45):                       # hard cut to a still frame
        vw.write(np.full((270, 480, 3), (30, 90, 160), np.uint8) + rng.integers(0, 20, (270, 480, 3), dtype=np.uint8))
    vw.release()
    rep = CR.read_clip(p)
    assert len(rep["shots"]) == 2
    assert "pan right" in rep["shots"][0]["label"]
