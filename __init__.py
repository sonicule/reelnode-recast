"""ReelNode Recast & Restage: open-source ComfyUI nodes and panel from REEL/NODE.

Recast a performance with a new character (H3 swap), lift it out with LTX Alpha Gen,
composite it onto any plate, read camera moves from reference clips and restage them in Blender.
The "Recast" sidebar tab (web/) drives all of it without wiring nodes by hand.
"""
from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

__version__ = "1.1.0"
WEB_DIRECTORY = "./web"

try:
    from . import server as _server
    _server.register()
except Exception as _e:  # outside ComfyUI (tests) or an old server
    print(f"[ReelNode Recast] panel routes not registered: {_e}")

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
