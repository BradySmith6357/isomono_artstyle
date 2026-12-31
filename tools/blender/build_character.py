"""Builds the little worker: one skinned mesh on the CC0 motion library's own skeleton.

    Blender -b --python-exit-code 1 -P tools/blender/build_character.py

Because the bones are the library's, every clip in UAL1_Standard.glb plays on it as is.
Writes art/character.blend and assets/models/character.glb.
To reshape by hand, edit art/character.blend and run export_character.py.
"""
import math, os, sys
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import *
ROOT = os.path.dirname(os.path.dirname(HERE))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets", "motion", "UAL1_Standard.glb"))
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
for o in list(bpy.data.objects):
    if o is not rig:
        bpy.data.objects.remove(o)
rig.animation_data_clear()
for action in list(bpy.data.actions):
    bpy.data.actions.remove(action)
for bone in rig.pose.bones:
    bone.matrix_basis.identity()
    bone.custom_shape = None
rig.location = (0, 0, 0)
bones = rig.data.bones
def head(name):
    return rig.matrix_world @ bones[name].head_local
HEADS = {n: head(n) for n in ("pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head")}
print({k: tuple(round(c, 3) for c in v) for k, v in HEADS.items()})

bm = bmesh.new()
layer = bm.loops.layers.float_color.new("data")
weights = []           # per vertex: {bone: weight}


def add_vert(co, w):
    weights.append(w)
    return bm.verts.new(co)


def paint(faces, part, smooth=True, kind=SOLID):
    for f in faces:
        f.smooth = smooth
        for loop in f.loops:
            loop[layer] = (kind, part / 16.0, 0.0, 1.0)


def sweep(rings, part, sides=14, forward=Vector((0, -1, 0))):
    """A closed tube through rings of (center, width, depth, weights)."""
    loops = []
    for i, (c, rw, rd, w) in enumerate(rings):
        a = rings[max(i - 1, 0)][0]; b = rings[min(i + 1, len(rings) - 1)][0]
        axis = (b - a).normalized()
        front = (forward - axis * forward.dot(axis)).normalized()
        side = axis.cross(front)
        loops.append([add_vert(c + side * math.cos(t) * rw + front * math.sin(t) * rd, w)
            for t in (math.tau * k / sides for k in range(sides))])
    faces = []
    for one, two in zip(loops, loops[1:]):
        for k in range(sides):
            faces.append(bm.faces.new((one[k], one[(k + 1) % sides], two[(k + 1) % sides], two[k])))
    faces += [bm.faces.new(loops[0][::-1]), bm.faces.new(loops[-1])]
    paint(faces, part)


def dome(c, radius, scale, bone, part, low=-1.0, rings=12, sides=24):
    """A ball, or its top part when `low` is above -1."""
    pts = []
    for i in range(rings + 1):
        t = math.asin(low) + (math.pi / 2 - math.asin(low)) * i / rings
        pts.append((max(math.cos(t), 0.02) * radius, math.sin(t) * radius))
    loops = [[add_vert(c + Vector((math.cos(math.tau * k / sides) * r * scale[0],
        math.sin(math.tau * k / sides) * r * scale[1], h * scale[2])), {bone: 1.0}) for k in range(sides)] for r, h in pts]
    faces = []
    for one, two in zip(loops, loops[1:]):
        for k in range(sides):
            faces.append(bm.faces.new((one[k], one[(k + 1) % sides], two[(k + 1) % sides], two[k])))
    faces += [bm.faces.new(loops[0][::-1]), bm.faces.new(loops[-1])]
    paint(faces, part)


def block(c, size, bone, part, kind=SOLID):
    x, y, z = (s / 2 for s in size)
    v = [add_vert(c + Vector((sx * x, sy * y, sz * z)), {bone: 1.0}) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    paint([bm.faces.new([v[i] for i in f]) for f in
        ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))], part, False, kind)


def limb(upper, lower, end, radii, part, stop=1.0, start_bone=None):
    """Two bones as one skin, the weights blending smoothly across the joint."""
    a, b, c = head(upper), head(lower), head(end)
    c = b + (c - b) * stop
    rings = []
    for i in range(6):
        t = i / 5
        w = max(0.0, (t - 0.7) / 0.6)
        weight = {upper: 1 - w, lower: w}
        if start_bone and i == 0:
            weight = {upper: 0.6, start_bone: 0.4}
        rings.append((a.lerp(b, t), *(radii[0] + (radii[1] - radii[0]) * t,) * 2, weight))
    for i in range(1, 6):
        t = i / 5
        w = max(0.0, (0.3 - t) / 0.6)
        rings.append((b.lerp(c, t), *(radii[1] + (radii[2] - radii[1]) * t,) * 2, {upper: w, lower: 1 - w}))
    sweep(rings, part)


V = Vector
p, s1, s2, s3, n1, hd = (HEADS[k] for k in ("pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head"))
# Body: a stout jacket from hips to collar.
sweep([(p + V((0, 0, -0.13)), 0.10, 0.10, {"pelvis": 1}), (p + V((0, 0, -0.07)), 0.19, 0.16, {"pelvis": 1}),
    (p + V((0, 0, 0.04)), 0.205, 0.165, {"pelvis": .8, "spine_01": .2}), (s1, 0.20, 0.16, {"pelvis": .4, "spine_01": .6}),
    (s2, 0.205, 0.165, {"spine_01": .4, "spine_02": .6}), (s3, 0.21, 0.165, {"spine_02": .4, "spine_03": .6}),
    (s3.lerp(n1, .55), 0.19, 0.15, {"spine_03": 1}), (s3.lerp(n1, .9), 0.12, 0.11, {"spine_03": 1}),
    (n1 + V((0, 0, .05)), 0.07, 0.07, {"neck_01": 1})], 1, 20)
for s, o in (("l", 1), ("r", 9)):
    limb("upperarm_" + s, "lowerarm_" + s, "hand_" + s, (0.085, 0.072, 0.066), 3 + o - (o == 9) * 8, 0.95, "clavicle_" + s)
    h0, h1 = head("hand_" + s), head("middle_02_" + s)
    sweep([(h0.lerp(h1, t), r, r * 0.8, {"hand_" + s: 1}) for t, r in ((-0.1, .045), (.1, .075), (.55, .088), (.95, .07), (1.1, .03))], 12)
    limb("thigh_" + s, "calf_" + s, "foot_" + s, (0.108, 0.092, 0.085), 6, 0.86, "pelvis")
    an, ball_ = head("foot_" + s), head("ball_" + s)
    # Boots: a cuff and a rounded toe that bends at the ball of the foot.
    sweep([(an + V((0, .01, .13)), .10, .10, {"calf_" + s: 1}), (an + V((0, .01, .03)), .10, .105, {"foot_" + s: 1}),
        (an + V((0, 0, -.04)), .098, .11, {"foot_" + s: 1})], 11)
    toe = V((ball_.x, ball_.y, 0))
    sweep([(V((an.x, an.y + .10, .07)), .06, .05, {"foot_" + s: 1}), (V((an.x, an.y + .05, .075)), .092, .073, {"foot_" + s: 1}),
        (V((an.x, an.y - .05, .078)), .098, .076, {"foot_" + s: 1}), (toe + V((0, 0, .072)), .102, .07, {"foot_" + s: .5, "ball_" + s: .5}),
        (toe + V((0, -.07, .062)), .09, .058, {"ball_" + s: 1}), (toe + V((0, -.12, .05)), .045, .03, {"ball_" + s: 1})], 11, 14, V((0, 0, 1)))
# A big round head, a lamp helmet over it, and dark eyes.
skull = hd + V((0, -0.01, 0.21))
dome(skull, 0.26, (1, 1, .95), "Head", 13)
dome(skull + V((0, .06, .12)), 0.262, (1, 1.0, .80), "Head", 4, 0.0)
for x in (-.095, .095):
    block(skull + V((x, -.225, .005)), (.066, .08, .14), "Head", 2, LINES)
block(skull + V((0, -.165, .235)), (.10, .08, .09), "Head", 10)
# Backpack, so he reads from behind too.
block(s3 + V((0, .235, .0)), (.30, .15, .34), "spine_03", 14)
block(s3 + V((0, .235, .19)), (.33, .18, .07), "spine_03", 7)

bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
mesh = bpy.data.meshes.new("Worker")
bm.to_mesh(mesh)
bm.free()
mesh.color_attributes.active_color = mesh.color_attributes["data"]
body = bpy.data.objects.new("Worker", mesh)
bpy.context.scene.collection.objects.link(body)
for i, w in enumerate(weights):
    total = sum(w.values())
    for bone, amount in w.items():
        if amount > 0:
            group = body.vertex_groups.get(bone) or body.vertex_groups.new(name=bone)
            group.add([i], amount / total, "REPLACE")
body.parent = rig
body.modifiers.new("Armature", "ARMATURE").object = rig

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "art", "character.blend"), check_existing=False)
export(os.path.join(ROOT, "assets", "models", "character.glb"), export_skins=True, export_animations=False)
print("CHARACTER done", len(mesh.vertices), "vertices", len(mesh.polygons), "faces")
