# The receipt for the essay "The cheaper fund". The paper is a strip that follows a curve; the print is a picture (receipt.png).
# blender -b --factory-startup -P receipt.py -- <receipt.png> <out.png> <width> <samples>
import bpy, sys, math
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT, W, SPP = A[0], A[1], int(A[2]), int(A[3])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def hexc(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c) + (1,)
def mat(n, col, rough=.5, metal=0, coat=0, emit=0, bump=0, scale=60):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = hexc(col); b.inputs['Emission Strength'].default_value = emit
    if bump:
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; k = nt.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value = bump; k.inputs['Distance'].default_value = .01; nt.links.new(t.outputs['Fac'], k.inputs['Height']); nt.links.new(k.outputs['Normal'], b.inputs['Normal'])
    return m
green = mat('green', '#2f5b49', .38, 0, .5, 0, .15, 90); dark = mat('dark', '#0c100e', .5); brass = mat('brass', '#d8ab55', .25, 1); wood = mat('wood', '#2a1a10', .45, 0, .3, 0, .2, 12); cream = mat('cream', '#e8dfca', .5); lamp = mat('lamp', '#7dffb0', .4, 0, 0, 4)
def cube(x, y, z, sx, sy, sz, m, bev=.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 5; o.data.materials.append(m); return o
cube(0, 0, -.05, 40, 40, .1, wood, .001)
# printer
cube(0, .05, .42, 2.05, 1.75, .84, green, .13); cube(0, .12, .9, 1.9, 1.35, .16, green, .06); cube(0, -.18, .985, 1.5, .1, .035, dark, .012); cube(0, -.29, 1.0, 1.5, .06, .06, brass, .012)
cube(-.62, -.835, .42, .5, .03, .2, cream, .015); cube(.45, -.84, .42, .16, .05, .16, brass, .02); cube(.72, -.84, .42, .1, .04, .1, lamp, .02)
for x in (-.8, .8):
    for y in (-.6, .7): cube(x, y, .02, .22, .22, .06, dark, .02)
# paper: up from the slot, then over the back and down to the desk
pts = []; z = .95; y = -.18
for i in range(60): t = i / 59; pts.append((y - .10 * math.sin(t * math.pi) + .06 * t, z + 2.75 * t))
r = .52; cy, cz = pts[-1][0] + r, pts[-1][1]
for i in range(1, 50): a = math.pi - i / 49 * math.radians(200); pts.append((cy + r * math.cos(a), cz + r * math.sin(a)))
import bmesh
L = [0]
for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
img = bpy.data.images.load(TEX); PW = 1.36; total = PW * img.size[1] / img.size[0]
me = bpy.data.meshes.new('paper'); bm = bmesh.new(); uv = bm.loops.layers.uv.new('uv'); rows = []; NX = 12
for i, (py, pz) in enumerate(pts):
    row = []
    for k in range(NX + 1):
        u = k / NX; cup = .035 * (4 * (u - .5) ** 2) * min(1, L[i] / .6); row.append(bm.verts.new(((u - .5) * PW + .012 * math.sin(L[i] * 2.1), py - cup, pz)))
    rows.append(row)
for i in range(len(rows) - 1):
    for k in range(NX):
        f = bm.faces.new((rows[i][k], rows[i][k+1], rows[i+1][k+1], rows[i+1][k])); f.smooth = True
        for l, (uu, vv) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))): l[uv].uv = (uu / NX, L[vv] / total)
bm.to_mesh(me); paper = bpy.data.objects.new('paper', me); bpy.context.scene.collection.objects.link(paper)
pm = bpy.data.materials.new('print'); pm.use_nodes = True; nt = pm.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.extension = 'EXTEND'; nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .65; me.materials.append(pm)
s = paper.modifiers.new('s', 'SOLIDIFY'); s.thickness = .006
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type != 'CPU') for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as x: print('cpu', x)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = hexc('#0D1210'); w.node_tree.nodes['Background'].inputs[1].default_value = .6
def area(loc, tgt, size, power, col):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = hexc(col)[:3]; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area((-3.2, -4.5, 5), (0, 0, 1.6), 1.8, 420, '#fff1dc'); area((4, 2, 4), (0, 0, 1.5), 2.5, 260, '#9fd1b8'); area((-7, 3, 5), (0, 0, 1), 3, 260, '#e9b45c')
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); sc.camera = cam; c.lens = 58; cam.location = (-1.6, -11.6, 3.0); cam.rotation_euler = (Vector((-1.75, 0, 2.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x = W; sc.render.resolution_y = int(W * .56); sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('LISTO', flush=True)
