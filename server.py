"""HTTP routes for the Recast panel (registered on ComfyUI's PromptServer)."""
from __future__ import annotations

import asyncio
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WORKFLOWS = {
    "alphagen_composite": "recast_alphagen_composite_api.json",
    "camera_read": "camera_read_api.json",
}


def _input_path(name):
    import folder_paths
    name = os.path.normpath(str(name)).lstrip("\\/")
    base = os.path.realpath(folder_paths.get_input_directory())
    p = os.path.realpath(os.path.join(base, name))
    if not p.startswith(base + os.sep) or not os.path.isfile(p):
        raise ValueError(f"Not found in the input folder: {name}")
    return p


def register():
    from aiohttp import web
    from server import PromptServer
    from .recast import camera_read as CR

    routes = PromptServer.instance.routes

    @routes.get("/reelnode_recast/workflow/{name}")
    async def workflow(request):
        fn = WORKFLOWS.get(request.match_info["name"])
        if not fn:
            return web.json_response({"error": "unknown workflow"}, status=404)
        with open(os.path.join(HERE, "workflows", fn), encoding="utf-8") as f:
            return web.json_response(json.load(f))

    @routes.get("/reelnode_recast/examples")
    async def examples(request):
        d = os.path.join(HERE, "blender", "examples")
        specs = sorted(f for f in os.listdir(d) if f.endswith("_spec.json"))
        return web.json_response({"restage_script": os.path.join(HERE, "blender", "restage.py"),
                                  "specs": [os.path.join(d, f) for f in specs]})

    @routes.post("/reelnode_recast/camera_read")
    async def camera_read(request):
        try:
            body = await request.json()
            path = _input_path(body.get("file", ""))
            subject = body.get("subject") or "{subject}"
            thr = float(body.get("threshold", 0.35))
            rep = await asyncio.get_running_loop().run_in_executor(
                None, lambda: CR.read_clip(path, threshold=thr, subject=subject))
            return web.json_response(rep)
        except Exception as e:  # plain-words error back to the panel
            return web.json_response({"error": str(e)}, status=400)
