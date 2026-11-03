"""ComfyUI nodes for ReelNode Recast & Restage."""
from __future__ import annotations

import json
import os

import numpy as np

from .recast import camera_read as CR
from .recast import composite_core as CC

CAT = "ReelNode/Recast"


def _to_u8(t):
    a = t.detach().cpu().numpy() if hasattr(t, "detach") else np.asarray(t)
    return (np.clip(a, 0, 1) * 255.0 + 0.5).astype(np.uint8)


def _to_image(a):
    import torch
    return torch.from_numpy(a.astype(np.float32) / 255.0)


class RNRecastComposite:
    """Put a matted subject (e.g. an H3 character-swap render) onto a plate: feet on the floor line,
    scaled to the plate, feathered and tone-matched."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "subject": ("IMAGE",),
            "matte": ("MASK",),
            "plate": ("IMAGE",),
            "x": ("FLOAT", {"default": 0.5, "min": -0.5, "max": 1.5, "step": 0.01,
                            "tooltip": "Where the subject's centre sits across the plate (0 = left edge, 1 = right edge)."}),
            "floor": ("FLOAT", {"default": 0.92, "min": 0.0, "max": 1.5, "step": 0.01,
                                "tooltip": "Floor line: where the subject's feet land (0 = top, 1 = bottom)."}),
            "height": ("FLOAT", {"default": 0.7, "min": 0.05, "max": 3.0, "step": 0.01,
                                 "tooltip": "The subject's tallest pose as a fraction of the plate height."}),
            "feather": ("FLOAT", {"default": 1.5, "min": 0.0, "max": 20.0, "step": 0.1}),
            "tone": ("FLOAT", {"default": 0.35, "min": 0.0, "max": 1.0, "step": 0.05,
                               "tooltip": "How much to match the subject's colour to the plate."}),
            "plate_mode": (list(CC.PLATE_MODES), {"default": "loop",
                           "tooltip": "A video plate shorter than the subject: loop it, hold its last frame, or use its first frame only."}),
        }}

    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("images", "report")
    FUNCTION = "run"
    CATEGORY = CAT

    def run(self, subject, matte, plate, x, floor, height, feather, tone, plate_mode):
        fg = _to_u8(subject)
        mt = _to_u8(matte)
        if mt.ndim == 2:
            mt = mt[None]
        if len(mt) == 1 and len(fg) > 1:
            mt = np.repeat(mt, len(fg), axis=0)
        out, rep = CC.composite_frames(fg, mt, _to_u8(plate), x=x, floor=floor, height=height, feather=feather,
                                       tone=tone, plate_mode=plate_mode)
        return (_to_image(out), json.dumps(rep, indent=1))


class RNAlphaToMask:
    """Turn a matte rendered as images (LTX Alpha Gen output, any black/white matte video) into a MASK."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "images": ("IMAGE",),
            "black_point": ("FLOAT", {"default": 0.02, "min": 0.0, "max": 0.5, "step": 0.01}),
            "white_point": ("FLOAT", {"default": 0.98, "min": 0.5, "max": 1.0, "step": 0.01}),
            "invert": ("BOOLEAN", {"default": False}),
        }}

    RETURN_TYPES = ("MASK",)
    FUNCTION = "run"
    CATEGORY = CAT

    def run(self, images, black_point, white_point, invert):
        import torch
        y = images[..., 0] * 0.299 + images[..., 1] * 0.587 + images[..., 2] * 0.114
        y = torch.clamp((y - black_point) / max(1e-4, white_point - black_point), 0, 1)
        return (1 - y if invert else y,)


class RNCameraRead:
    """Split a clip into shots and read each shot's camera move (pan, tilt, push, roll, handheld, travel),
    with a reusable prompt line per shot."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "video_path": ("STRING", {"default": "", "tooltip": "Full path, or a file name in ComfyUI's input folder."}),
            "cut_threshold": ("FLOAT", {"default": 0.35, "min": 0.05, "max": 1.0, "step": 0.01}),
            "min_shot_sec": ("FLOAT", {"default": 0.4, "min": 0.1, "max": 10.0, "step": 0.1}),
            "subject": ("STRING", {"default": "{subject}", "tooltip": "Words used for the subject in the prompt lines."}),
            "save_csv": ("BOOLEAN", {"default": True}),
        }}

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("report_json", "prompts", "csv_path")
    FUNCTION = "run"
    CATEGORY = CAT
    OUTPUT_NODE = True

    def run(self, video_path, cut_threshold, min_shot_sec, subject, save_csv):
        path = video_path.strip().strip('"')
        if path and not os.path.isabs(path):
            try:
                import folder_paths
                cand = os.path.join(folder_paths.get_input_directory(), path)
                if os.path.isfile(cand):
                    path = cand
            except Exception:
                pass
        if not os.path.isfile(path):
            raise ValueError(f"Video not found: {video_path}")
        rep = CR.read_clip(path, threshold=cut_threshold, min_shot_sec=min_shot_sec, subject=subject)
        csv_path = ""
        if save_csv:
            try:
                import folder_paths
                od = os.path.join(folder_paths.get_output_directory(), "reelnode_recast")
            except Exception:
                od = os.path.dirname(path)
            os.makedirs(od, exist_ok=True)
            csv_path = CR.write_csv(rep, os.path.join(od, os.path.splitext(os.path.basename(path))[0] + "_shots.csv"))
        prompts = "\n".join(f"Shot {s['shot']} ({s['start']}-{s['end']} s, {s['label']}): {s['prompt']}" for s in rep["shots"])
        return {"ui": {"text": [prompts]}, "result": (json.dumps(rep, indent=1), prompts, csv_path)}


class RNCameraMovePrompt:
    """Pick one shot from a Camera Read report and get its prompt line, ready to join a scene prompt."""

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "report_json": ("STRING", {"forceInput": True}),
            "shot": ("INT", {"default": 1, "min": 1, "max": 9999}),
            "subject": ("STRING", {"default": "the subject"}),
            "scene": ("STRING", {"default": "", "multiline": True, "tooltip": "Optional scene text placed before the camera line."}),
        }}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("prompt",)
    FUNCTION = "run"
    CATEGORY = CAT

    def run(self, report_json, shot, subject, scene):
        rep = json.loads(report_json)
        shots = rep.get("shots") or []
        if not shots:
            raise ValueError("The report has no shots.")
        s = shots[min(shot, len(shots)) - 1]
        line = CR.prompt_for([t.strip() for t in s["label"].split(",")], subject)
        return ((scene.strip() + " " + line).strip(),)


NODE_CLASS_MAPPINGS = {
    "RNRecastComposite": RNRecastComposite,
    "RNAlphaToMask": RNAlphaToMask,
    "RNCameraRead": RNCameraRead,
    "RNCameraMovePrompt": RNCameraMovePrompt,
}
NODE_DISPLAY_NAME_MAPPINGS = {
    "RNRecastComposite": "RN Recast Composite",
    "RNAlphaToMask": "RN Alpha → Mask",
    "RNCameraRead": "RN Camera Read",
    "RNCameraMovePrompt": "RN Camera Move Prompt",
}
