---
id: recast
kind: feature
title: "🎬 Recast & Restage — swap the actor, composite, read the camera"
group: Add-ons
setup: [recast]
tier: free
minutes: 15
gpu: heavy
updated: 0.32.2
package: reelnode-recast
needs:
  - "Its own panel: the Recast tab (video-camera icon) in ComfyUI's left sidebar — not inside the REEL/NODE panel"
  - "Recast: ComfyUI's built-in H3 and LTX nodes, ComfyUI-LTXVideo, and the H3 / LTX-2.5 Alpha Gen models (listed in its README)"
  - "Restage: Blender, run from the command line"
summary: "A free, open-source (MIT) slice of REEL/NODE: swap the actor in a clip for your character (MiniMax H3), lift them out with a soft Alpha Gen matte and composite them onto any plate; read the camera moves out of a reference clip and rebuild one as a keyed Blender camera."
keywords: [recast, restage, actor swap, character swap, h3, alpha gen, matte, composite, plate, camera read, camera moves, shot list, blender camera, previs, open source, mit]
steps:
  - do: "Open the Recast tab (video-camera icon) in ComfyUI's left sidebar — its own panel, beside the REEL/NODE one."
  - do: "1 Recast & Composite: drop in a clip and a plate, set the floor line, height and colour match, choose Alpha Gen or your own matte, and ▶ Recast onto plate. To swap the actor first, run the bundled H3 Character Swap workflow and use its render here."
  - do: "2 Camera Read: drop a reference clip and ▶ Read the camera — a shot table with pan, tilt, push, roll, handheld and travel; click a row to copy its prompt line."
  - do: "3 Restage in Blender: copy the command to rebuild a move as a grey-geometry scene with a keyed camera."
  - do: "Open as workflow puts the same graph on the canvas to rewire it."
---
## What it's for
**Putting your character into footage that already works**, and **stealing a camera move you like.** Recast swaps the performer in a clip for your own character, lifts them out with a hair-safe matte and places them on a still or moving plate, feet on the floor line, colour-matched, sound kept. Camera Read turns any reference clip into a shot list of camera moves with prompt lines, and Restage rebuilds a move in Blender for previs or a motion-reference clip.

## How it works
- **The panel** (Recast in ComfyUI's left sidebar) runs everything without wiring nodes: 1 Recast & Composite, 2 Camera Read, 3 Restage in Blender.
- **Nodes** (category ReelNode/Recast, CPU only): RN Recast Composite, RN Alpha → Mask, RN Camera Read, RN Camera Move Prompt. The GPU work runs in ComfyUI's own H3 and LTX nodes.
- **Workflows** in its `workflows/` folder: the H3 Character Swap (step 1, by The_frizzy1, MIT), Alpha Gen + composite (step 2), and Camera Read → Camera Move Prompt.
- **Blender:** `blender/restage.py` turns a small spec (duration, lens, keys) into a `.blend` with a keyed camera and a walking stand-in, plus `camera_keys.json`. `library/camera_moves_cmv.md` holds 39 camera-move cards read from a 456-shot reel.

## With REEL/NODE
Recast is the open slice of REEL/NODE's own tools: inside REEL/NODE, 🧍 Pose (06 Character swap, 07 Composite) and ♫ AV Sync (🔁 Character swap, 🧍 Composite for Stitch) do the same jobs on your story's clips, and Alpha Gen runs in chunks for long clips automatically. Camera Read's prompt lines work in any video model's prompt.

## Free
Everything in Recast is free and open source (MIT). The model weights are not included and keep their own licences (LTX-2.x Community License, MiniMax H3 terms) — see its `THIRD_PARTY_NOTICES.md`.

## Good to know
- On a 16 GB card a 13 s H3 swap at 0.45 MP takes about 18 min; Alpha Gen about 3 min per 121-frame chunk (one pass is 121 frames; sizes must be multiples of 32).
- Camera Read's labels are guides: in fast action, subject motion can read as handheld shake. Camera paths for AI footage are matched to the framing, not measured.
- Camera Read saves its report and CSV shot list in `output/reelnode_recast/`.
