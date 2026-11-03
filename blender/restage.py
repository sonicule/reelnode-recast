"""Grey-geometry restage of a camera move, built from framing reads of a reference shot.
Part of ReelNode Recast & Restage (MIT). Runs inside Blender 4.2+ / 5.x:

  blender -b -P restage.py -- shot004 [--render]                 built-in example
  blender -b -P restage.py -- --spec examples/my_move.json [--render]

A spec is JSON: dur (s), lens (mm), facing (-1 = walks toward the camera, 1 = away),
walk [[t, speed m/s], ...], keys [[t, [cam_x, cam_dist, cam_z], aim_z, yaw_off_deg], ...],
world "crowd" | "ice", optional src / move / arm_swing / name.
Writes <name>/<name>_restage.blend, <name>/camera_keys.json and (with --render) <name>/frames/####.png"""
import bpy, bmesh, math, json, sys, os
from mathutils import Vector, Matrix

FPS = 30
SHOTS = {
    # t: shot seconds. cam = camera offset from the subject's pelvis-floor point (x right, y forward of subject's facing, z up)
    # aim = height on the subject the frame centre looks at; yaw_off = extra yaw (deg, + = camera turns right)
    "shot004": dict(
        dur=4.9, lens=39.0, src="SHINK shot 4, 0:08.2-0:13.1", move="CAM-M4 Lead Shot + CAM-M5 Crane Up",
        facing=-1,   # subject walks toward -Y, toward the camera
        walk=[(0.0, 1.2)],  # (t, speed m/s) piecewise
        keys=[  # t, cam(x, dist_in_front, z), aim_z, yaw_off
            (0.0, (0.0, 0.9, 0.78), 0.80, 0), (1.2, (0.0, 0.9, 0.80), 0.82, 0),
            (2.0, (0.0, 0.9, 1.06), 1.10, 0), (2.8, (0.0, 0.88, 1.22), 1.26, 0),
            (3.6, (0.0, 0.8, 1.46), 1.52, 0), (4.9, (0.0, 0.75, 1.52), 1.58, 0)],
        world="crowd", arm_swing=0.15),
    "shot434": dict(
        dur=13.5, lens=35.0, src="SHINK shot 434, 21:09.3-21:22.9", move="CAM-M3 Arc Right into CAM-M4 Rear Follow",
        facing=1,
        walk=[(0.0, 0.0), (5.5, 0.0), (6.5, 1.0), (9.0, 1.3), (11.0, 3.2), (12.0, 4.0)],
        keys=[  # cam offset: x right of subject, y = distance BEHIND subject, z height
            (0.0, (0.55, 0.9, 1.55), 1.50, 36), (1.0, (0.45, 0.8, 1.55), 1.50, 12),
            (3.0, (0.25, 0.85, 1.50), 1.48, 5), (5.0, (0.20, 0.85, 1.30), 1.20, 8),
            (6.0, (0.05, 0.90, 1.10), 1.08, 1), (7.0, (0.0, 0.95, 0.85), 0.80, 0),
            (8.0, (0.10, 1.0, 0.80), 0.78, 3), (11.0, (0.10, 1.0, 0.80), 0.80, 2),
            (12.0, (0.10, 1.6, 0.95), 1.00, 3), (13.5, (0.0, 2.1, 1.05), 1.05, 0)],
        world="ice"),
}

def smooth(keys, t, idx):
    """Cosine-eased interpolation between key tuples (value at position idx)."""
    if t <= keys[0][0]: return keys[0][idx]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0]); u = 0.5 - 0.5 * math.cos(math.pi * u)
            va, vb = a[idx], b[idx]
            if isinstance(va, tuple): return tuple(x + (y - x) * u for x, y in zip(va, vb))
            return va + (vb - va) * u
    return keys[-1][idx]

def subject_y(cfg, t, dt=1 / 240):
    """Distance travelled (integrate the piecewise-linear speed curve)."""
    w = cfg["walk"]; y = 0.0; s = 0.0
    def spd(x):
        if x <= w[0][0]: return w[0][1]
        for a, b in zip(w, w[1:]):
            if a[0] <= x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
        return w[-1][1]
    while s < t: y += spd(s) * dt; s += dt
    return y, spd(t)

def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); return m

def prim(kind, name, loc, scale, m, parent=None):
    if kind == "cube": bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    elif kind == "cyl": bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.5, depth=1, location=loc)
    else: bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.5, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m)
    if parent: o.parent = parent
    return o

def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e

def mannequin(name, m, mj):
    """Original plain wooden-style stand-in, 1.70 m. Root at floor between the feet, faces +Y."""
    root = empty(name, (0, 0, 0))
    pelvis = empty(name + "_pelvis", (0, 0, 0.95), root)
    prim("cube", name + "_hips", (0, 0, 0.02), (0.34, 0.2, 0.18), m, pelvis)
    chest = empty(name + "_chest", (0, 0, 0.05), pelvis)
    prim("cube", name + "_torso", (0, 0, 0.25), (0.38, 0.22, 0.40), m, chest)
    prim("cyl", name + "_neck", (0, 0, 0.50), (0.09, 0.09, 0.1), mj, chest)
    prim("sphere", name + "_head", (0, 0.01, 0.62), (0.19, 0.21, 0.23), m, chest)
    prim("cube", name + "_nose", (0, 0.105, 0.61), (0.04, 0.04, 0.05), mj, chest)  # shows facing
    limbs = {}
    for side, x in (("L", -1), ("R", 1)):
        hip = empty(f"{name}_hip{side}", (0.1 * x, 0, -0.06), pelvis)
        prim("cyl", f"{name}_thigh{side}", (0, 0, -0.22), (0.13, 0.13, 0.42), m, hip)
        knee = empty(f"{name}_knee{side}", (0, 0, -0.44), hip)
        prim("sphere", f"{name}_kneeball{side}", (0, 0, 0), (0.12, 0.12, 0.12), mj, knee)
        prim("cyl", f"{name}_shin{side}", (0, 0, -0.21), (0.1, 0.1, 0.4), m, knee)
        prim("cube", f"{name}_foot{side}", (0, 0.06, -0.43), (0.1, 0.24, 0.07), m, knee)
        sh = empty(f"{name}_shoulder{side}", (0.24 * x, 0, 0.41), chest)
        prim("cyl", f"{name}_arm{side}", (0, 0, -0.17), (0.08, 0.08, 0.32), m, sh)
        el = empty(f"{name}_elbow{side}", (0, 0, -0.33), sh)
        prim("cyl", f"{name}_fore{side}", (0, 0, -0.15), (0.07, 0.07, 0.3), m, el)
        prim("sphere", f"{name}_hand{side}", (0, 0, -0.32), (0.09, 0.07, 0.11), mj, el)
        limbs[side] = (hip, knee, sh, el)
    return root, pelvis, limbs

def checker_ground(size, tile, m1, m2, name="Ground"):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=int(size / tile), y_segments=int(size / tile), size=size / 2)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    me.materials.append(m1); me.materials.append(m2)
    for p in me.polygons:
        c = p.center; p.material_index = (int(math.floor(c.x / tile)) + int(math.floor(c.y / tile))) % 2
    return o

def load_spec(path):
    cfg = json.load(open(path, encoding="utf-8"))
    cfg["keys"] = [(k[0], tuple(k[1]), k[2], k[3]) for k in cfg["keys"]]
    cfg["walk"] = [tuple(w) for w in cfg["walk"]]
    cfg.setdefault("src", os.path.basename(path)); cfg.setdefault("move", ""); cfg.setdefault("world", "crowd")
    return cfg

def build(shot, render, cfg=None):
    cfg = cfg or SHOTS[shot]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    n = int(round(cfg["dur"] * FPS)); sc.frame_start, sc.frame_end = 1, n
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    grey, joint = mat("Mannequin", (0.62, 0.62, 0.6)), mat("Joint", (0.35, 0.35, 0.36))
    root, pelvis, limbs = mannequin("RN_Subject", grey, joint)
    if cfg["facing"] < 0: root.rotation_euler.z = math.pi
    # world dressing
    if cfg["world"] == "crowd":
        checker_ground(80, 1.0, mat("G1", (0.36, 0.36, 0.34)), mat("G2", (0.3, 0.3, 0.29)))
        crowd = mat("Crowd", (0.22, 0.23, 0.25)); k = 0
        for row in range(14):
            for side in (-1, 1):
                for j in range(2):
                    x = side * (1.1 + j * 0.9 + (row % 2) * 0.3); y = -row * 1.1 + 2
                    prim("cyl", f"Crowd{k}", (x, y, 0.85), (0.42, 0.3, 1.7), crowd); k += 1
                    prim("sphere", f"CrowdH{k}", (x, y, 1.82), (0.22, 0.22, 0.26), crowd)
        sc.world = bpy.data.worlds.new("W"); sc.world.color = (0.2, 0.21, 0.2)
    else:
        checker_ground(400, 2.0, mat("Ice1", (0.7, 0.74, 0.78)), mat("Ice2", (0.6, 0.65, 0.7)))
        ridge = mat("Ridge", (0.5, 0.54, 0.6))
        for i, (x, y, s) in enumerate([(-60, 150, 40), (30, 170, 55), (90, 140, 35), (-120, 120, 30), (0, 190, 70)]):
            prim("sphere", f"Ridge{i}", (x, y, 0), (s * 2, s * 0.6, s * 0.35), ridge)
        mk = mat("Marker", (0.4, 0.42, 0.46))
        for i in range(40):
            x = ((i * 37) % 23 - 11) * 2.2; y = 6 + i * 4.5
            prim("cube", f"Marker{i}", (x, y, 0.15), (0.3, 0.3, 0.3), mk)
        sc.world = bpy.data.worlds.new("W"); sc.world.color = (0.78, 0.8, 0.83)
    cam_data = bpy.data.cameras.new("RN_ClipCam"); cam_data.lens = cfg["lens"]; cam_data.sensor_width = 36
    cam = bpy.data.objects.new("RN_ClipCam", cam_data); sc.collection.objects.link(cam); sc.camera = cam
    keys_out = []
    for f in range(1, n + 1):
        t = (f - 1) / FPS
        dist, spd = subject_y(cfg, t)
        sy = dist * cfg["facing"]
        root.location = (0, sy, 0); root.keyframe_insert("location", frame=f)
        # simple procedural gait: phase from distance travelled (stride 1.4 m per cycle walking, longer when running)
        stride = 1.4 if spd < 2 else 2.6
        ph = 2 * math.pi * dist / stride; amp = min(1.0, spd / 1.2) * (0.45 if spd < 2 else 0.75)
        for side, sgn in (("L", 1), ("R", -1)):
            hip, knee, sh, el = limbs[side]
            hip.rotation_euler.x = sgn * amp * math.sin(ph)
            knee.rotation_euler.x = -max(0, amp * 1.2 * math.sin(ph + sgn * math.pi / 2 + math.pi / 2))
            sh.rotation_euler.x = -sgn * amp * cfg.get("arm_swing", 0.9) * math.sin(ph)
            el.rotation_euler.x = 0.25 + (0.9 if spd > 2 else 0.1)
            for o in (hip, knee, sh, el): o.keyframe_insert("rotation_euler", frame=f)
        pelvis.location.z = 0.95 + 0.025 * abs(math.sin(ph)) * min(1, spd)
        pelvis.keyframe_insert("location", frame=f)
        off = smooth(cfg["keys"], t, 1); aim_z = smooth(cfg["keys"], t, 2); yaw = smooth(cfg["keys"], t, 3)
        if cfg["facing"] < 0:   # camera in front of the walker (lead): world y = subject y - dist_in_front
            cpos = Vector((off[0], sy - off[1], off[2]))
        else:                   # camera behind the subject
            cpos = Vector((off[0], sy - off[1], off[2]))
        target = Vector((0, sy, aim_z))
        d = (target - cpos).normalized()
        rot = d.to_track_quat("-Z", "Y").to_euler()
        rot.z -= math.radians(yaw)
        cam.location = cpos; cam.rotation_euler = rot
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
        if (f - 1) % 3 == 0 or f == n:
            keys_out.append(dict(frame=f, t=round(t, 3), cam_pos=[round(v, 3) for v in cpos],
                                 cam_rot_deg=[round(math.degrees(v), 2) for v in rot], subject_y=round(sy, 3)))
    os.makedirs(shot, exist_ok=True)
    json.dump(dict(shot=shot, source=cfg["src"], move=cfg["move"], fps=FPS, lens_mm=cfg["lens"], sensor_mm=36,
                   units="metres; subject is a 1.70 m stand-in", how="framing matched by eye at key times + background motion from optical flow; not a metric solve",
                   keys=keys_out), open(f"{shot}/camera_keys.json", "w"), indent=1)
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_shadows = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = os.path.abspath(f"{shot}/frames") + "/"
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f"{shot}/{shot}_restage.blend"))
    if render: bpy.ops.render.render(animation=True)

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    render = "--render" in args
    if "--spec" in args:
        spec = args[args.index("--spec") + 1]
        cfg = load_spec(spec)
        build(cfg.get("name") or os.path.splitext(os.path.basename(spec))[0], render, cfg)
    else:
        build(args[0] if args else "shot004", render)
