"""RoboBuddy S3 hero renders: KiCad boards (GLB) + SolidCraft mockup parts.

Inputs in the folder of this script (BUILD, default: here):
  robobuddy-s3.glb        kicad-cli pcb export glb --user-origin 100x100mm --include-tracks --include-pads
                          --include-zones --include-silkscreen --include-soldermask   (KICAD10_3DMODEL_DIR set)
  robobuddy-s3-tof.glb, robobuddy-s3-linie.glb   same, --user-origin 0x0mm
  proxies.json            boxes for parts without a KiCad 3D model (ESP, USB-C, ...), from the F.Fab outlines
  face.png                the face on the round display
SolidCraft exports (GLB) in SC: mockup_teile.glb (Unterteil, servos, display from
cad/MF26-RoboBuddy-S3-Mockup.sc), rad.glb (MF26-Roboter-Rad2), drag.glb (MF26-Roboter-Dragwheel2).

blender -b --python scene.py -- OUTDIR WIDTH SAMPLES iso iso_hinten vorne oben unten
then compose.py puts each transparent render on a light background.
Units: metres, CAD frame (x front->rear, y left->right, z up)."""
import bpy, bmesh, sys, json, math, os
from mathutils import Vector, Matrix

HERE = os.environ.get('BUILD', os.path.dirname(os.path.abspath(__file__)))
SC = os.environ.get('SC', HERE)
args = sys.argv[sys.argv.index('--') + 1:]
OUT, W, SAMPLES, VIEWS = args[0], int(args[1]), int(args[2]), args[3:]
mm = 0.001

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(os.path.basename(path), None)
    scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    return root, [o for o in new if o.type == 'MESH']


def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector([min(p[i] for p in pts) for i in range(3)]),
            Vector([max(p[i] for p in pts) for i in range(3)]))


def mat(name, rgb, rough=0.5, metal=0.0, emit=None, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = 3.0
    return m


def paint(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)


# ---------------------------------------------------------------- boards
board, board_objs = import_glb(f'{HERE}/robobuddy-s3.glb')
board.matrix_world = Matrix.Translation((0, 0, 14.5 * mm)) @ Matrix.Rotation(math.radians(90), 4, 'Z')
bpy.context.view_layer.update()

# proxies for parts without a KiCad 3D model
COL = {'black': mat('ic', (0.02, 0.02, 0.02), 0.4), 'metal': mat('metal', (0.6, 0.6, 0.62), 0.35, 1.0),
       'beige': mat('jst', (0.75, 0.65, 0.45), 0.6), 'led': mat('led', (0.95, 0.95, 0.95), 0.2, emit=(1, 0.3, 0.8)),
       'esp_pcb': mat('esp_pcb', (0.02, 0.03, 0.06), 0.4)}
proxy_objs = []


def prism(name, corners, z0, h, m):
    bm = bmesh.new()
    vs = [bm.verts.new((x * mm, y * mm, z0)) for x, y in corners]
    f = bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, h), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    paint(o, m)
    proxy_objs.append(o)
    return o


def shrink(c, k):
    cx = sum(p[0] for p in c) / 4
    cy = sum(p[1] for p in c) / 4
    return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in c]


TOP = 16.1 * mm
for p in json.load(open(f'{HERE}/proxies.json')):
    c, h, col, ref = p['corners'], p['h'] * mm, p['col'], p['ref']
    if col == 'esp':
        prism('U4_pcb', c, TOP, 0.8 * mm, COL['esp_pcb'])
        # shield: everything but the last 5 mm at the antenna end (max x)
        xs = sorted({round(x, 2) for x, _ in c})
        cut = max(xs) - 5.2
        sc = [(min(x, cut) if x > cut else x + 0.3, y) for x, y in c]
        sc = [(x, y + (0.3 if y < 32.5 else -0.3)) for x, y in sc]
        prism('U4_shield', sc, TOP + 0.8 * mm, 1.6 * mm, COL['metal'])
    elif ref in ('SW2', 'SW3'):
        prism(ref, c, TOP, h, COL['metal'])
        cx = sum(x for x, _ in c) / 4
        cy = sum(y for _, y in c) / 4
        bpy.ops.mesh.primitive_cylinder_add(radius=1.3 * mm, depth=0.6 * mm, location=(cx * mm, cy * mm, TOP + h + 0.3 * mm))
        k = bpy.context.object
        paint(k, COL['black'])
        proxy_objs.append(k)
    elif ref == 'SW1':
        prism(ref, c, TOP, h, COL['metal'])
        prism('SW1_knob', shrink(c, 0.3), TOP + h, 1.2 * mm, COL['black'])
    else:
        prism(ref, c, TOP, h, COL[col])

# daughterboards: ToF in the three sockets
def socket_top(pin1, pin5):
    mid = Vector(((pin1[0] + pin5[0]) / 2 * mm, (pin1[1] + pin5[1]) / 2 * mm))
    z = TOP
    for o in board_objs:
        lo, hi = bbox([o])
        if lo.x - 0.2 * mm < mid.x < hi.x + 0.2 * mm and lo.y - 0.2 * mm < mid.y < hi.y + 0.2 * mm and hi.z - lo.z < 12 * mm:
            z = max(z, hi.z)
    return z


probe_root, probe = import_glb(f'{HERE}/robobuddy-s3-tof.glb')
bpy.context.view_layer.update()
pz = [(o.matrix_world @ v.co) for o in probe for v in o.data.vertices]
pz = [p for p in pz if p.y < -11.0 * mm]
PIN_Z = (min(p.z for p in pz) + max(p.z for p in pz)) / 2
print('ToF pins: z %.2f..%.2f mm, reach %.2f mm' % (min(p.z for p in pz) / mm, max(p.z for p in pz) / mm, -min(p.y for p in pz) / mm))
bpy.data.objects.remove(probe_root)
for o in probe:
    bpy.data.objects.remove(o)

for name, p1, p5 in (('vorne', (6.90, 11.04), (6.90, 5.96)), ('links', (37.97, 6.85), (42.05, 9.87)),
                     ('rechts', (42.05, 50.13), (37.97, 53.15))):
    root, objs = import_glb(f'{HERE}/robobuddy-s3-tof.glb')
    r = Vector((p5[0] - p1[0], p5[1] - p1[1], 0)).normalized()
    up = Vector((0, 0, 1))
    n = r.cross(up)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = r[i], up[i], n[i]
    local_pin1 = Vector((1.21 * mm, -10.0 * mm, PIN_Z))
    world_pin1 = Vector((p1[0] * mm, p1[1] * mm, socket_top(p1, p5) + 0.3 * mm))
    M.translation = world_pin1 - M.to_3x3() @ local_pin1
    root.matrix_world = M
    bpy.context.view_layer.update()
    lo_, hi_ = bbox(objs)
    print('ToF', name, 'socket top %.2f' % (socket_top(p1, p5) / mm), [round(v / mm, 1) for v in lo_], [round(v / mm, 1) for v in hi_])

root, linie = import_glb(f'{HERE}/robobuddy-s3-linie.glb')
root.matrix_world = Matrix.Translation((1 * mm, 17 * mm, -9.2 * mm)) @ Matrix.Rotation(math.radians(90), 4, 'Z')

# ---------------------------------------------------------------- mechanics
root, parts = import_glb(f'{SC}/mockup_teile.glb')
WHITE = mat('pla_weiss', (0.88, 0.88, 0.86), 0.45)
ORANGE = mat('pla_orange', (0.75, 0.08, 0.0), 0.45)
SERVO = mat('servo', (0.02, 0.07, 0.4), 0.35)
BLACK = mat('schwarz', (0.015, 0.015, 0.015), 0.35)
RUBBER = mat('gummi', (0.02, 0.02, 0.02), 0.8)
GOLD = mat('gold', (1.0, 0.75, 0.3), 0.25, 1.0)
GLASS = mat('lcd', (0.01, 0.01, 0.015), 0.05)
for o in parts:
    n = o.name
    if n.startswith('Unterteil'):
        paint(o, WHITE)
    elif n.startswith('Servo'):
        paint(o, SERVO)
    elif n.startswith(('Rad', 'Schleifrad')):
        o.hide_render = o.hide_viewport = True
    elif n.startswith('Pin'):
        paint(o, GOLD)
    elif n.startswith(('Stiftleiste', 'Platine')):
        paint(o, BLACK)
    elif n.startswith('LCD'):
        paint(o, GLASS)
    elif n.startswith('Abstandshalter'):
        paint(o, WHITE)

for side, y, rot in (('links', -1.0, 90), ('rechts', 61.0, -90)):
    r, objs = import_glb(f'{SC}/rad.glb')
    for o in objs:
        paint(o, ORANGE)
    r.matrix_world = Matrix.Translation((15.5 * mm, y * mm, 7.3 * mm)) @ Matrix.Rotation(math.radians(rot), 4, 'X')
    bpy.ops.mesh.primitive_torus_add(major_radius=19.5 * mm, minor_radius=1.0 * mm, major_segments=96, minor_segments=16)
    t = bpy.context.object
    t.matrix_world = r.matrix_world @ Matrix.Translation((0, 0, 2.5 * mm))
    paint(t, RUBBER)

r, objs = import_glb(f'{SC}/drag.glb')
bpy.context.view_layer.update()
vs = [v.co for v in objs[0].data.vertices]
lo = [v for v in vs if v.z < 1 * mm]
hi = [v for v in vs if v.z > 19 * mm]
ball_low = max(Vector((v.x, v.y)).length for v in lo) < max(Vector((v.x, v.y)).length for v in hi)
for o in objs:
    paint(o, WHITE)
if ball_low:
    r.matrix_world = Matrix.Translation((58.5 * mm, 30 * mm, -12.0 * mm))
else:
    r.matrix_world = Matrix.Translation((58.5 * mm, 30 * mm, 8.0 * mm)) @ Matrix.Rotation(math.pi, 4, 'X')

# robot face on the round display (front face of the LCD at x = 1.6)
img = bpy.data.images.load(f'{HERE}/face.png')
fm = bpy.data.materials.new('gesicht')
fm.use_nodes = True
nt = fm.node_tree
nt.nodes.clear()
tex = nt.nodes.new('ShaderNodeTexImage')
tex.image = img
em = nt.nodes.new('ShaderNodeEmission')
em.inputs['Strength'].default_value = 2.5
tr = nt.nodes.new('ShaderNodeBsdfTransparent')
mix = nt.nodes.new('ShaderNodeMixShader')
outn = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(tex.outputs['Color'], em.inputs['Color'])
nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
nt.links.new(tr.outputs[0], mix.inputs[1])
nt.links.new(em.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], outn.inputs['Surface'])
fm.blend_method = 'BLEND' if hasattr(fm, 'blend_method') else None
bm = bmesh.new()
uv = bm.loops.layers.uv.new()
c = Vector((1.55 * mm, 30 * mm, 42.1 * mm))
s = 34 * mm
right, upv = Vector((0, -1, 0)), Vector((0, 0, 1))
quad = [(0, 0), (1, 0), (1, 1), (0, 1)]
vs = [bm.verts.new(c + (u - 0.5) * s * right + (v - 0.5) * s * upv) for u, v in quad]
f = bm.faces.new(vs)
for loop, (u, v) in zip(f.loops, quad):
    loop[uv].uv = (u, v)
me = bpy.data.meshes.new('gesicht')
bm.to_mesh(me)
face = bpy.data.objects.new('gesicht', me)
scene.collection.objects.link(face)
paint(face, fm)

# solder mask: KiCad's is a thin translucent green, JLC's is darker and opaque
for m in bpy.data.materials:
    b = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
    if b and b.inputs['Alpha'].default_value < 0.9:
        c = b.inputs['Base Color'].default_value
        if abs(c[0] - 0.08) < 0.03 and abs(c[1] - 0.2) < 0.03:
            b.inputs['Base Color'].default_value = (0.012, 0.13, 0.04, 1)
            b.inputs['Alpha'].default_value = 0.94
            b.inputs['Roughness'].default_value = 0.3

# ---------------------------------------------------------------- stage
FLOOR_Z = -13.2 * mm
bpy.ops.mesh.primitive_plane_add(size=3, location=(0.03, 0.03, FLOOR_Z))
floor = bpy.context.object
floor.is_shadow_catcher = True

world = bpy.data.worlds.new('w')
scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.95, 0.96, 1.0, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35


def area(loc, size, power, target=(0.03, 0.03, 0.015)):
    l = bpy.data.lights.new('l', 'AREA')
    l.size = size
    l.energy = power
    o = bpy.data.objects.new('l', l)
    o.location = loc
    scene.collection.objects.link(o)
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


area((-0.15, -0.15, 0.25), 0.25, 8)
area((0.25, 0.2, 0.2), 0.3, 3)
area((0.0, 0.25, 0.05), 0.2, 1.5)

target = bpy.data.objects.new('ziel', None)
scene.collection.objects.link(target)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam)
scene.camera = cam
tc = cam.constraints.new('TRACK_TO')
tc.target = target
tc.track_axis = 'TRACK_NEGATIVE_Z'
tc.up_axis = 'UP_Y'

scene.render.engine = 'CYCLES'
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'HIP'
    prefs.get_devices()
    if any(d.type != 'CPU' for d in prefs.devices):
        for d in prefs.devices:
            d.use = True
        scene.cycles.device = 'GPU'
except Exception as e:
    print('GPU', e)
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Punchy'
scene.render.resolution_x = W
scene.render.resolution_y = int(W * 0.66)
scene.render.film_transparent = True

mech = [o for o in parts] + [o for o in bpy.data.objects if o.name.startswith(('Rad', 'Torus', 'Dragwheel'))] + [face]

VIEWS_DEF = {
    # name: camera location, target, lens, ortho_scale (None = perspective)
    'iso': ((-0.115, -0.095, 0.115), (0.031, 0.030, 0.018), 60, None),
    'iso_hinten': ((0.17, 0.11, 0.12), (0.032, 0.030, 0.014), 50, None),
    'vorne': ((-0.20, 0.030, 0.045), (0.03, 0.030, 0.022), 70, None),
    'oben': ((0.033, 0.030, 0.3), (0.033, 0.030, 0.0), None, 0.12),
    'unten': ((-0.08, -0.10, -0.11), (0.032, 0.030, 0.004), 42, None),
}
for v in VIEWS:
    loc, tgt, lens, ortho = VIEWS_DEF[v]
    cam.location = loc
    target.location = tgt
    if ortho:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
        tc.up_axis = 'UP_Y'
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens
    cam.data.clip_start = 0.001
    tc.mute = v == 'oben'
    if v == 'oben':
        cam.rotation_euler = (0, 0, math.radians(90))     # front of the robot at the top
    floor.hide_render = v == 'unten'
    scene.render.filepath = f'{OUT}/render_{v}.png'
    bpy.ops.render.render(write_still=True)
    print('fertig', v)
