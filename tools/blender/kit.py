"""Small modelling helpers. Positions use Godot's axes: x right, y up, z toward the viewer.

Vertex color carries data for the line shader, not a visible color:
  R  0 = drawn as bare lines, 0.5 = bare lines that never fade, 1 = solid fill
  G  part number / 16. A line is drawn wherever the part number changes.
  B  glow: how much light the surface gives off by itself
"""
import math
import bpy, bmesh
from mathutils import Matrix, Vector

LINES, ALWAYS, SOLID = 0.0, 0.5, 1.0


def to_blender(p):
    return Vector((p[0], -p[2], p[1]))


class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.layer = self.bm.loops.layers.float_color.new("data")
        self.part = 0

    def _paint(self, faces, kind, glow, part, smooth):
        if part is None:
            self.part = (self.part + 5) % 16      # neighbors get clearly different numbers
            part = self.part
        for f in faces:
            f.smooth = smooth
            for loop in f.loops:
                loop[self.layer] = (kind, part / 16.0, glow, 1.0)

    def _new(self, geom, at, turn, kind, glow, part, smooth):
        verts = [g for g in geom if isinstance(g, bmesh.types.BMVert)]
        rx, ry, rz = (math.radians(a) for a in turn)      # Godot's x, y, z
        spin = Matrix.Rotation(ry, 4, "Z") @ Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(-rz, 4, "Y")
        bmesh.ops.transform(self.bm, matrix=Matrix.Translation(to_blender(at)) @ spin, verts=verts)
        self._paint({f for v in verts for f in v.link_faces}, kind, glow, part, smooth)
        return verts

    def box(self, at, size, turn=(0, 0, 0), kind=LINES, glow=0.0, part=None):
        """`at` is the middle of the box."""
        geom = bmesh.ops.create_cube(self.bm, size=1.0)["verts"]
        bmesh.ops.scale(self.bm, vec=(size[0], size[2], size[1]), verts=geom)
        return self._new(geom, at, turn, kind, glow, part, False)

    def tube(self, at, r1, r2, height, sides=16, turn=(0, 0, 0), kind=LINES, glow=0.0, part=None):
        geom = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=sides, radius1=max(r1, 1e-4),
            radius2=max(r2, 1e-4), depth=height)["verts"]
        verts = self._new(geom, at, turn, kind, glow, part, True)
        for f in {f for v in verts for f in v.link_faces}:
            if len(f.verts) > 4 or sides <= 6:
                f.smooth = False
        return verts

    def ball(self, at, radius, squash=(1, 1, 1), kind=LINES, glow=0.0, part=None, detail=3):
        geom = bmesh.ops.create_icosphere(self.bm, subdivisions=detail, radius=radius)["verts"]
        bmesh.ops.scale(self.bm, vec=(squash[0], squash[2], squash[1]), verts=geom)
        return self._new(geom, at, (0, 0, 0), kind, glow, part, True)

    def poly(self, points, thick, kind=LINES, glow=0.0, part=None):
        """A flat outline given as 3D points, thickened along its own normal."""
        face = self.bm.faces.new([self.bm.verts.new(to_blender(p)) for p in points])
        face.normal_update()
        offset = face.normal * thick
        out = bmesh.ops.extrude_face_region(self.bm, geom=[face])["geom"]
        verts = [g for g in out if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(self.bm, vec=offset, verts=verts)
        self._paint({f for v in list(verts) + list(face.verts if face.is_valid else []) for f in v.link_faces},
            kind, glow, part, False)

    def finish(self, name):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        mesh.color_attributes.active_color = mesh.color_attributes["data"]
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj


def blocker(name, at, size):
    """An unseen box the player bumps into (Godot turns "-colonly" into collision)."""
    b = Builder()
    b.box(at, size)
    obj = b.finish(name + "-colonly")
    obj.display_type = "WIRE"
    return obj


def export(path, **more):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_normals=True,
        export_vertex_color="ACTIVE", export_active_vertex_color_when_no_material=True, **more)
