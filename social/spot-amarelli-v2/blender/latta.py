"""Latta Amarelli in 3D (Blender come modulo Python).

Uso:  python3 latta.py <label.png> <out.png> [scena] [stato] [apertura]
  scena:    tre_quarti (default) | frontale | packshot
  stato:    nuova | consumata (default)
  apertura: angolo del coperchio in gradi (0 = chiusa)

Unità: 1 = 1 cm. Latta 6 x 4,5 x 1,5 cm, coperchio a cerniera sul lato lungo posteriore.
"""
import sys, math, bpy, bmesh
from mathutils import Vector

LABEL, OUT = sys.argv[1], sys.argv[2]
SCENA = sys.argv[3] if len(sys.argv) > 3 else "tre_quarti"
STATO = sys.argv[4] if len(sys.argv) > 4 else "consumata"
APRI = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
ANIM = len(sys.argv) > 6 and sys.argv[6] == "anim"   # coperchio che si apre in 3 s (72 fotogrammi)
WEAR = 1.0 if STATO == "consumata" else 0.0

W, D, R = 6.0, 4.5, 0.72          # larghezza, profondità, raggio angoli
H_BODY, H_LID, LID_OVER = 1.95, 0.72, 0.09

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c] + [1]

def rrect(w, d, r, n=14):
    pts = []
    for cx, cy, a0 in ((w/2-r, d/2-r, 0), (-w/2+r, d/2-r, 90), (-w/2+r, -d/2+r, 180), (w/2-r, -d/2+r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def prism(name, w, d, r, z0, z1, top=True, bottom=True, bevel=0.0, shell=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    p = rrect(w, d, r)
    lo = [bm.verts.new((x, y, z0)) for x, y in p]
    hi = [bm.verts.new((x, y, z1)) for x, y in p]
    n = len(p)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i+1) % n], hi[(i+1) % n], hi[i]))
    if top: bm.faces.new(hi)
    if bottom: bm.faces.new(list(reversed(lo)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            x, y, _ = l.vert.co
            l[uv].uv = ((x + w/2) / w, (y + d/2) / d)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    if shell:
        m = ob.modifiers.new("shell", "SOLIDIFY"); m.thickness = shell; m.offset = -1; m.material_offset = 1
    if bevel:
        m = ob.modifiers.new("bev", "BEVEL"); m.width = bevel; m.segments = 8
        m.limit_method = "ANGLE"; m.angle_limit = math.radians(50); m.harden_normals = True
    for poly in me.polygons: poly.use_smooth = True
    return ob

# ---------- materiali ----------
def nodes(mat):
    mat.use_nodes = True; nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    return nt, nt.nodes, nt.links

def paint_material(name, base_socket_builder, wear=True):
    """Vernice su latta: base colore + usura sugli spigoli che scopre il metallo."""
    mat = bpy.data.materials.new(name); nt, N, L = nodes(mat)
    out = N.new("ShaderNodeOutputMaterial")
    paint = N.new("ShaderNodeBsdfPrincipled")
    paint.inputs["Roughness"].default_value = 0.52 if STATO == "consumata" else 0.36
    paint.inputs["Coat Weight"].default_value = 0.0
    paint.inputs["Specular IOR Level"].default_value = 0.25
    paint.inputs["Coat Roughness"].default_value = 0.22
    base_socket_builder(nt, N, L, paint.inputs["Base Color"])
    metal = N.new("ShaderNodeBsdfPrincipled")
    metal.inputs["Base Color"].default_value = srgb("#cfc8bc")
    metal.inputs["Metallic"].default_value = 0.75
    metal.inputs["Roughness"].default_value = 0.5
    # maschera spigoli: differenza tra normale arrotondata e normale vera
    # maschera bordo: vicinanza al perimetro del coperchio (in cm, dalle UV planari)
    uvn = N.new("ShaderNodeUVMap"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(uvn.outputs["UV"], sp.inputs[0])
    def axis(sock, size):
        a = N.new("ShaderNodeMath"); a.operation = "SUBTRACT"; a.inputs[1].default_value = 0.5; L.new(sock, a.inputs[0])
        b = N.new("ShaderNodeMath"); b.operation = "ABSOLUTE"; L.new(a.outputs[0], b.inputs[0])
        c = N.new("ShaderNodeMath"); c.operation = "MULTIPLY_ADD"; c.inputs[1].default_value = size; c.inputs[2].default_value = -(size/2 - 0.32)
        L.new(b.outputs[0], c.inputs[0]); return c
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    L.new(axis(sp.outputs["X"], W).outputs[0], mx.inputs[0]); L.new(axis(sp.outputs["Y"], D).outputs[0], mx.inputs[1])
    edge = N.new("ShaderNodeMath"); edge.operation = "MULTIPLY"; edge.inputs[1].default_value = 1/0.32; edge.use_clamp = True
    L.new(mx.outputs[0], edge.inputs[0])
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 35; noise.inputs["Detail"].default_value = 12
    noise.inputs["Roughness"].default_value = 0.7
    mix = N.new("ShaderNodeMath"); mix.operation = "MULTIPLY"
    L.new(edge.outputs[0], mix.inputs[0]); L.new(noise.outputs["Fac"], mix.inputs[1])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.47 - 0.10 * WEAR
    ramp.color_ramp.elements[1].position = 0.50 - 0.10 * WEAR
    L.new(mix.outputs[0], ramp.inputs["Fac"])
    amt = N.new("ShaderNodeMath"); amt.operation = "MULTIPLY"; amt.inputs[1].default_value = min(1, WEAR * 1.2) if wear else 0.0
    L.new(ramp.outputs["Color"], amt.inputs[0])
    sh = N.new("ShaderNodeMixShader")
    L.new(amt.outputs[0], sh.inputs["Fac"]); L.new(paint.outputs[0], sh.inputs[1]); L.new(metal.outputs[0], sh.inputs[2])
    # leggera buccia d'arancia della vernice
    bn = N.new("ShaderNodeTexNoise"); bn.inputs["Scale"].default_value = 180
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.04
    L.new(bn.outputs["Fac"], bump.inputs["Height"])
    L.new(bump.outputs["Normal"], paint.inputs["Normal"])
    L.new(sh.outputs[0], out.inputs["Surface"])
    return mat

def label_base(nt, N, L, sock):
    tex = N.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(LABEL)
    tex.extension = "EXTEND"; tex.interpolation = "Cubic"
    L.new(tex.outputs["Color"], sock)

RED, GOLD = srgb("#b42a1c"), srgb("#c99a3c")

def band_base(lines):
    """Rosso con filetti oro a quote z date (coordinate oggetto)."""
    def build(nt, N, L, sock):
        tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
        L.new(tc.outputs["Object"], sep.inputs[0])
        acc = None
        for z, th in lines:
            d = N.new("ShaderNodeMath"); d.operation = "SUBTRACT"; d.inputs[1].default_value = z
            L.new(sep.outputs["Z"], d.inputs[0])
            a = N.new("ShaderNodeMath"); a.operation = "ABSOLUTE"; L.new(d.outputs[0], a.inputs[0])
            lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = th
            L.new(a.outputs[0], lt.inputs[0])
            if acc is None: acc = lt
            else:
                mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
                L.new(acc.outputs[0], mx.inputs[0]); L.new(lt.outputs[0], mx.inputs[1]); acc = mx
        mixc = N.new("ShaderNodeMix"); mixc.data_type = "RGBA"
        mixc.inputs[6].default_value = RED; mixc.inputs[7].default_value = GOLD
        L.new(acc.outputs[0], mixc.inputs["Factor"])
        L.new(mixc.outputs[2], sock)
    return build

def solid(hexc, rough=0.5, metal=0.0):
    mat = bpy.data.materials.new(hexc); nt, N, L = nodes(mat)
    out = N.new("ShaderNodeOutputMaterial"); b = N.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = srgb(hexc); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    L.new(b.outputs[0], out.inputs["Surface"]); return mat

# ---------- geometria ----------
body = prism("corpo", W - 0.06, D - 0.06, R - 0.03, 0.0, H_BODY, top=False, bevel=0.06, shell=0.03)
body.data.materials.append(paint_material("corpo", band_base([(0.55, 0.012), (0.60, 0.006)]), wear=False))
TINPLATE = solid("#d6c9a8", 0.28, 1.0)
body.data.materials.append(TINPLATE)
inside = prism("fondo_interno", W - 0.16, D - 0.16, R - 0.08, 0.05, 0.06, bevel=0)
inside.data.materials.append(solid("#b9b2a6", 0.35, 1.0))

lid_side = prism("coperchio_bordo", W + 2*LID_OVER, D + 2*LID_OVER, R + LID_OVER,
                 H_BODY - H_LID + 0.10, H_BODY + 0.10, top=False, bottom=False, bevel=0.0, shell=0.03)
lid_side.data.materials.append(paint_material("coperchio_bordo", band_base([(-99, 0.001)]), wear=False))
lid_side.data.materials.append(TINPLATE)
lid_top = prism("coperchio_top", W + 2*LID_OVER, D + 2*LID_OVER, R + LID_OVER,
                H_BODY - 0.02, H_BODY + 0.10, bevel=0.2)
lid_top.data.materials.append(paint_material("coperchio_top", label_base))
seam = prism("fuga", W + 0.03, D + 0.03, R + 0.015, H_BODY - H_LID + 0.04, H_BODY - H_LID + 0.10, top=False, bottom=False)
seam.data.materials.append(solid("#1c120d", 0.6))
seam.hide_render = APRI > 0
lid_in = prism("coperchio_interno", W + 0.06, D + 0.06, R + 0.03, H_BODY - 0.035, H_BODY - 0.03, bevel=0)
lid_in.data.materials.append(solid("#c8bfa8", 0.3, 1.0))

# coperchio: imperniato sul bordo posteriore
pivot = bpy.data.objects.new("cerniera", None); sc.collection.objects.link(pivot)
pivot.location = (0, D/2 + LID_OVER, H_BODY + 0.10)
for o in (lid_side, lid_top, lid_in):
    o.parent = pivot; o.location = (0, -(D/2 + LID_OVER), -(H_BODY + 0.10))
pivot.rotation_euler = (-math.radians(APRI), 0, 0)
if APRI > 0 or ANIM:   # pastiglie di liquirizia: cuscinetti lucidi, su due strati ordinati
    import random; random.seed(7)
    mat = bpy.data.materials.new("liquirizia"); nt, N, L = nodes(mat)
    o_ = N.new("ShaderNodeOutputMaterial"); b_ = N.new("ShaderNodeBsdfPrincipled")
    b_.inputs["Base Color"].default_value = srgb("#140c0a"); b_.inputs["Roughness"].default_value = 0.22
    b_.inputs["Coat Weight"].default_value = 0.6; b_.inputs["Coat Roughness"].default_value = 0.08
    nn = N.new("ShaderNodeTexNoise"); nn.inputs["Scale"].default_value = 90; bb = N.new("ShaderNodeBump"); bb.inputs["Strength"].default_value = 0.15
    L.new(nn.outputs["Fac"], bb.inputs["Height"]); L.new(bb.outputs["Normal"], b_.inputs["Normal"]); L.new(b_.outputs[0], o_.inputs["Surface"])
    PAST = []
    def pastiglia(x, y, z):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
        p = bpy.context.active_object; p.scale = (0.7, 0.62, 0.42)
        m = p.modifiers.new("b", "BEVEL"); m.width = 0.2; m.segments = 6; m.limit_method = "NONE"
        p.modifiers.new("s", "SUBSURF").levels = 2
        p.rotation_euler = (random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), random.uniform(-0.25, 0.25))
        p.data.materials.append(mat); bpy.ops.object.shade_smooth(); PAST.append(p)
    nx, ny = 7, 6
    for layer in range(3):
        for i in range(nx - layer):
            for j in range(ny - layer):
                x = -W/2 + 0.62 + (i + 0.5 * layer) * (W - 1.24) / (nx - 1) + random.uniform(-0.06, 0.06)
                y = -D/2 + 0.6 + (j + 0.5 * layer) * (D - 1.2) / (ny - 1) + random.uniform(-0.06, 0.06)
                if layer == 2 and random.random() < 0.45: continue
                pastiglia(x, y, 0.3 + layer * 0.34 + random.uniform(0, 0.05))

tin = bpy.data.objects.new("latta", None); sc.collection.objects.link(tin)
for o in (body, inside, pivot, seam) + tuple(globals().get("PAST", [])): o.parent = tin

# ---------- set: carta, luci, camera ----------
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
paper = bpy.context.active_object
pm = bpy.data.materials.new("carta"); nt, N, L = nodes(pm)
out = N.new("ShaderNodeOutputMaterial"); b = N.new("ShaderNodeBsdfPrincipled")
b.inputs["Roughness"].default_value = 0.85
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.2; nz.inputs["Detail"].default_value = 8
rp = N.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = srgb("#d9c7a8"); rp.color_ramp.elements[1].color = srgb("#efe3cd")
L.new(nz.outputs["Fac"], rp.inputs["Fac"]); L.new(rp.outputs["Color"], b.inputs["Base Color"])
fz = N.new("ShaderNodeTexNoise"); fz.inputs["Scale"].default_value = 40; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25
vz = N.new("ShaderNodeTexVoronoi"); vz.inputs["Scale"].default_value = 0.35; vz.feature = "DISTANCE_TO_EDGE"
vb = N.new("ShaderNodeBump"); vb.inputs["Strength"].default_value = 0.35; vb.inputs["Distance"].default_value = 0.4
L.new(vz.outputs["Distance"], vb.inputs["Height"]); L.new(vb.outputs["Normal"], bp.inputs["Normal"])
L.new(fz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"])
L.new(b.outputs[0], out.inputs["Surface"]); paper.data.materials.append(pm)

def area(name, loc, size, energy, color="#fff1dc"):
    d = bpy.data.lights.new(name, "AREA"); d.size = size; d.energy = energy; d.color = srgb(color)[:3]
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.6)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area("key", (-16, 2, 9), 10, 2600)
area("fill", (14, -14, 6), 16, 700, "#ffe6c9")
area("rim", (2, 24, 2.5) if SCENA != "packshot" else (0, 14, 14), 5, 500 if SCENA != "packshot" else 900, "#fff4e6")
if SCENA == "packshot": area("top", (0, -2.5, 13), 4, 260, "#fff1dc")   # luce dall'alto sulla liquirizia
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = srgb("#3a2f27"); world.node_tree.nodes["Background"].inputs[1].default_value = 0.35

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 5.6
if SCENA == "frontale":
    cam.location = (0, -15, 13); cam_d.lens = 85; sc.render.resolution_x, sc.render.resolution_y = 1600, 1200
    tin.rotation_euler = (0, 0, 0)
elif SCENA == "packshot":
    cam.location = (0, -25, 15); cam_d.lens = 55; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    tin.rotation_euler = (0, 0, 0)
else:  # come la foto di riferimento
    cam.location = (-1.8, -9.5, 13.5); cam_d.lens = 64; sc.render.resolution_x, sc.render.resolution_y = 1000, 1060
    tin.rotation_euler = (0, 0, math.radians(17)); tin.location = (0.2, 0.4, 0)
target = Vector((0, 0.9, 1.9)) if SCENA == "packshot" else Vector((0, 0, 0.7))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_d.dof.focus_distance = (target - cam.location).length

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 128
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = 0.0
sc.render.image_settings.file_format = "PNG"
if ANIM:
    sc.cycles.samples = 40
    sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, 72
    pivot.rotation_euler = (0, 0, 0); pivot.keyframe_insert("rotation_euler", frame=12)
    pivot.rotation_euler = (-math.radians(APRI or 100), 0, 0); pivot.keyframe_insert("rotation_euler", frame=60)
    c0 = cam.location.copy(); cam.keyframe_insert("location", frame=1)
    cam.location = c0 + (target - c0) * 0.10; cam.keyframe_insert("location", frame=72)
    # il punto mirato sale col coperchio, così resta tutto in quadro
    t0, t1 = Vector((0, 0.2, 1.3)), Vector((0, 1.0, 2.8))
    def target_at(f):
        k = min(max((f - 12) / 48, 0), 1); k = k * k * (3 - 2 * k)
        return t0.lerp(t1, k)
    import os
    first = int(sys.argv[7]) if len(sys.argv) > 7 else 1
    frames = [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else range(first, 73)
    if os.environ.get("QUICK"): sc.render.resolution_percentage = 40; sc.cycles.samples = 8
    for f in frames:
        sc.frame_set(f); target = target_at(f)
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam_d.dof.focus_distance = (target - cam.location).length
        sc.render.filepath = f"{OUT}/f{f:03d}.png"
        print("cam", f, tuple(round(v,2) for v in cam.location), tuple(round(v,2) for v in body.matrix_world.translation), tuple(round(v,2) for v in tin.scale), flush=True)
        if os.environ.get("DRY"): continue
        bpy.ops.render.render(write_still=True); print("frame", f, flush=True)
else:
    sc.render.filepath = OUT
    bpy.ops.render.render(write_still=True)
print("ok", OUT)
