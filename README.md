# ReelNode Recast & Restage

**Recast a performance, put it on any plate, and restage the camera move in Blender. Open source, open weights, on your own GPU.**

Built for Comfy's **#OpenSourceHiggsfield** challenge by the makers of [REEL/NODE](#about-reelnode), a ComfyUI extension for cinematic pictures and sound that also drives Blender and Unreal Engine 5. Everything in this repo is MIT-licensed.

It does two jobs that Higgsfield sells as separate apps:

1. **Recast & Composite.** Swap the actor in a clip for your own character (MiniMax H3). Lift the new actor out with a soft, hair-safe matte (**LTX-2.5 Alpha Gen IC-LoRA**). Composite them onto any still or moving plate with feet on the floor line, scaled, feathered and colour-matched. The soundtrack is kept.
2. **Camera Read & Restage.** Read the camera moves out of any reference clip: shots, pan, tilt, push, roll, handheld and travel, each with a ready prompt line. Then rebuild a move as a grey-geometry Blender scene with a keyed camera, ready for previs, a motion-reference clip or a starting camera in Blender or UE5.

![Recast: H3 swap render composited onto a plate](docs/media/composite_swap.png)

### The Recast panel
Open the **Recast** tab in ComfyUI's left sidebar. You can do everything without wiring nodes:
- drop in a clip and a plate, set the floor line, height and colour match, and press **▶ Recast onto plate**;
- either make the matte with LTX-2.5 Alpha Gen, or use one you already have;
- read a reference clip's camera moves into a shot table and click a row to copy its prompt;
- copy the Blender restage commands.

**Open as workflow** drops the same graph onto the canvas so you can rewire it.

<img src="docs/media/recast_panel.png" width="360" alt="Recast panel">

Restages: [`docs/media/shot004_restage.mp4`](docs/media/shot004_restage.mp4) (lead shot + crane up) · [`docs/media/shot434_restage.mp4`](docs/media/shot434_restage.mp4) (arc into a rear follow)

---

## Nodes (category `ReelNode/Recast`)

| Node | What it does |
|---|---|
| **RN Recast Composite** | subject `IMAGE` + matte `MASK` + plate `IMAGE` → composite `IMAGE` + report. Settings: `x`, `floor` (feet line), `height` (tallest pose ÷ plate height), `feather`, `tone`, and `plate_mode` (loop / hold / still for video plates). Pixels outside the matte stay exactly as the plate. |
| **RN Alpha → Mask** | Turns a matte rendered as pictures (the Alpha Gen output, or any black-and-white matte video) into a `MASK`, with black and white points. |
| **RN Camera Read** | A video path → JSON report, one prompt line per shot, and a CSV shot list (saved under `output/reelnode_recast/`). |
| **RN Camera Move Prompt** | Picks one shot from the report and joins its camera line to your scene text, ready for LTX, Seedance, Wan or H3. |

The panel's routes are `/reelnode_recast/*`. The nodes are CPU only; the GPU work happens in the standard LTX and H3 nodes in the workflows below.

## Workflows (`workflows/`)

| File | What it does |
|---|---|
| `third_party/h3_character_swap_v1.1.0.json` | **Step 1, recast.** A video + a character picture → the same performance with your character, music kept. MiniMax H3 turbo + the character-swap LoRA, 12 GB+. By The_frizzy1, MIT (licence alongside). |
| `recast_alphagen_composite_api.json` | **Step 2, lift and place.** Subject clip → LTX-2.5 + **Alpha Gen IC-LoRA** soft matte → **RN Recast Composite** onto your plate → MP4 with the subject's sound. It also saves the matte as its own video. |
| `camera_read_api.json` | **Camera Read** → **Camera Move Prompt**. |

Drag a JSON file onto ComfyUI to load it. Then set the file names in **LoadVideo** / **LoadImage** and the model names in the loaders to match your files.

**Alpha Gen notes:**
- One pass covers 121 frames (8n+1, about 5 s at 24 fps). For longer clips, run it again with `ImageFromBatch.batch_index` moved on by 105 and crossfade the 16-frame overlaps. REEL/NODE does that automatically.
- The size must be a multiple of 32: 480×832 for portrait, 832×480 for landscape.

### Models
| Model | Folder |
|---|---|
| `ltx-2.5-22b-distilled-transformer-comfy-int8-convrot` (or bf16) | `diffusion_models` |
| `ltx-2.5-22b-ic-lora-alpha-gen-0.9` | `loras` |
| `ltx-2.5-video-vae-bf16`, `ltx-2.5-audio-vae-bf16` | `vae` |
| `gemma4-12b-with-proj-ltx-2.5` (int8 or bf16) | `text_encoders` |
| `minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16` + `h3_character_swap_pro4500_1000` (step 1) | as in the H3 workflow's note |

Needs a current ComfyUI with its built-in LTX and H3 nodes and [ComfyUI-LTXVideo](https://github.com/Lightricks/ComfyUI-LTXVideo).

**Tested on a 16 GB card:**
- 13 s H3 swap at 0.45 MP: about 18 min.
- Alpha Gen: about 3 min per 121-frame chunk.

## Blender restage (`blender/`)

```
blender -b -P blender/restage.py -- shot004 --render
blender -b -P blender/restage.py -- --spec blender/examples/shot434_spec.json --render
```

A spec is a small JSON file:
- `dur` (seconds), `lens` (mm);
- `facing` (−1 = the subject walks toward the camera);
- `walk` (`[t, speed]` pairs);
- `keys` (`[t, [cam_x, cam_distance, cam_z], aim_height, yaw_offset]`);
- `world` (`crowd` or `ice`).

The script writes:
- a `.blend` with `RN_ClipCam` keyed on every frame and a 1.70 m walking stand-in;
- `camera_keys.json`;
- with `--render`, Workbench frames.

To reuse a move, swap `RN_Subject` for your own character. Camera paths for AI-generated footage are **framing-matched, not metric**: COLMAP can't solve shots with no consistent 3D, so each camera is fitted to the subject's framing and checked against the measured background motion.

`library/camera_moves_cmv.md` has 39 subject-neutral camera-move cards plus 4 signature takes, read from a 456-shot reel and checked by eye. Each card has a prompt, timing, sound and lighting notes, and the measured motion.

## REEL/NODE guide page
`guide/features/recast.md` is this pack's page in REEL/NODE's 📖 Guide (REEL/NODE reads it from here; without REEL/NODE it's just a file). Since 1.1.1.

## Install

```
cd ComfyUI/custom_nodes
git clone https://github.com/sonicule/reelnode-recast
pip install -r reelnode-recast/requirements.txt
```

Restart ComfyUI. To run the tests (no GPU, no ComfyUI): `cd reelnode-recast/tests && python -m pytest`.

Camera Read on its own: `python -m recast.camera_read clip.mp4 --out shots.csv`.

## How it's different
- **Graph-native.** These are ComfyUI nodes and workflows, not a separate web app, so you can rewire every step.
- **Real 3D at the end.** Camera moves become Blender scenes you can edit, not just text.
- **Plate-respecting composite.** It keeps the feet on the floor line, keeps untouched plate pixels identical, and keeps the sound.

## Limits (honest)
- Camera Read labels are guides. In fast action, subject motion can read as handheld shake.
- One Alpha Gen pass is 121 frames; longer clips need chunks (see above).
- H3 and LTX weights keep their own licences (below).

## Licences
- **This repo:** MIT (see `LICENSE`).
- **Third-party workflow:** `workflows/third_party/h3_character_swap_v1.1.0.json` is MIT, © The_frizzy1.
- **Model weights aren't included** and each keeps its own licence:
  - LTX-2.x Community License for LTX-2.5 and its IC-LoRAs (free, including commercial use, for entities under $10M yearly revenue);
  - the MiniMax H3 terms for H3.
- See `THIRD_PARTY_NOTICES.md`.

## About REEL/NODE
REEL/NODE is a ComfyUI extension for cinematic pictures, video and sound:
- story canvas, boards and timeline;
- Prompt Library;
- Pose and mocap;
- AV Sync;
- a Blender Bridge and Unreal Engine 5 plugin;
- motion-graphics loops.

This repo is a free, open slice of its Pose / AV Sync and camera tools.
