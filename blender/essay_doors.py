# Five doors for the essay "One day late". Each day of delay slides four of them closer to the home.
# blender -b --factory-startup -P doors.py -- <out folder> <frames> <width> <samples> [day ...]
import bpy, sys, math, os
A = sys.argv[sys.argv.index('--') + 1:]
OUT, N, W, SPP = A[0], int(A[1]), int(A[2]), int(A[3]); DAYS = [int(x) for x in A[4:]] or list(range(8))
os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def hexc(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c) + (1,)
def mat(n, col, rough=.5, metal=0, emit=0, coat=0, bump=0, scale=30, stretch=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; c = hexc(col)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .2
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if bump:
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 8
        k = nt.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value = bump; k.inputs['Distance'].default_value = .02
        co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
        if stretch: mp.inputs['Scale'].default_value = stretch
        nt.links.new(co.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
        nt.links.new(t.outputs['Fac'], k.inputs['Height']); nt.links.new(k.outputs['Normal'], b.inputs['Normal'])
    return m
WOOD = dict(rough=.42, coat=.35, bump=.35, scale=9, stretch=(1, 7, .8))
MT = {'permit': mat('permit', '#8c9892', **WOOD), 'license': mat('license', '#2a4a78', **WOOD), 'job': mat('job', '#8a5430', **WOOD), 'pay': mat('pay', '#2f6b50', **WOOD), 'home': mat('home', '#b8372c', **WOOD)}
brass = mat('brass', '#d8ab55', .24, 1); cream = mat('cream', '#efe6d0', .6); floor = mat('floor', '#18211c', .5, bump=.1, scale=60); tick = mat('tick', '#7d9285', .6); mark = mat('mark', '#e0b45c', .5, emit=.5)
roofm = mat('roof', '#2a2f2c', .7, bump=.4, scale=40); glow = mat('glow', '#ffc46b', .5, emit=5)
H, T, D = 2.0, .15, 1.16      # height, thickness, width
def cube(x, y, z, sx, sy, sz, m, par=None, bev=.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(location=False, scale=True)
    b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; o.data.materials.append(m); o.parent = par; return o
FONT = next((bpy.data.fonts.load(f) for f in ('C:/Windows/Fonts/georgia.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf') if os.path.exists(f)), None)
def text(s, x, y, z, size, m, par, rot):
    bpy.ops.object.text_add(location=(x, y, z), rotation=rot); o = bpy.context.object; o.data.body = s; o.data.size = size; o.data.extrude = .004; o.data.space_character = 1.06; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'
    if FONT: o.data.font = FONT
    o.data.materials.append(m); o.parent = par; return o
FACE = (math.radians(90), 0, math.radians(-90))   # letters on the side that looks back at you
def door(name, label):
    """Origin on the front bottom edge, which is where a falling door turns."""
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); m = MT[name]; b = -T
    cube(-T / 2, 0, H / 2, T, D, H, m, e, .02)
    f = b - .012
    if name == 'home':
        cube(f, 0, 1.42, .04, .62, .5, cream, e); cube(f - .012, 0, 1.42, .04, .52, .4, glow, e); cube(f - .026, 0, 1.42, .03, .035, .42, cream, e); cube(f - .026, 0, 1.42, .03, .54, .035, cream, e)
        text(label, b - .01, 0, .86, .2, cream, e, FACE); lo = ((0, .38, .86, .52),)
        bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=1, depth=T * .8, location=(-T / 2, 0, H)); g = bpy.context.object; g.data.materials.append(m); g.parent = e
        for v, q in zip(g.data.vertices, ((-1, -.56, 0), (1, -.56, 0), (-1, .56, 0), (1, .56, 0), (-1, 0, .335), (1, 0, .335))): v.co = (q[0] * T * .4, q[1], q[2])
        for s in (-1, 1):
            r = cube(-T / 2, s * .35, H + .13, .34, .84, .07, roofm, e); r.rotation_euler = (s * math.radians(-31), 0, 0)
    else:
        text(label, b - .012, 0, 1.36, .25 if len(label) < 6 else .19, cream, e, FACE); lo = ((0, 1.36, .9, .74), (-.24, .5, .38, .66), (.24, .5, .38, .66))
    for y, z, w, h in lo:      # raised mouldings
        for dy, dz, a, c in ((0, h / 2, w, .035), (0, -h / 2, w, .035), (w / 2, 0, .035, h), (-w / 2, 0, .035, h)): cube(b - .008, y + dy, z + dz, .03, a, c, m, e, .008)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.055, location=(b - .06, -.47, .93), segments=32, ring_count=16); k = bpy.context.object; k.data.materials.append(brass); k.parent = e
    for p in k.data.polygons: p.use_smooth = True
    return e
S, DAY = 1.02, .2                   # space between doors, and what one day measures on the floor
names = [('permit', 'PERMIT'), ('license', 'LICENSE'), ('job', 'JOB'), ('pay', 'PAY'), ('home', 'HOME')]
E = [door(*n) for n in names]
base = [i * S for i in range(4)]; HOME = base[3] + H + 5 * DAY + T + .1     # five days of room, and a hair
cube(4, 0, -.05, 40, 40, .1, floor, None, .001)
for k in range(0, 9):               # the days, marked on the floor in front of the home
    x = HOME - T - .02 - k * DAY; cube(x, -1.02, .004, .018, .5 if k % 5 == 0 else .28, .008, mark if k == 0 else tick, None, .001)
# --- how they fall: the front one falls freely, the ones behind lean on it
def simulate(day):
    piv = [b + day * DAY for b in base] + [HOME]; th = [0.0] * 5; v = [0.0] * 5; lead = 0; v[0] = .55; dt = 1 / 960; out = []; t = 0; hold = 0
    def corner(i): return (piv[i] + H * math.sin(th[i]) - T * math.cos(th[i]), H * math.cos(th[i]) + T * math.sin(th[i]))
    while t < 6 and hold < .22:
        if lead < 5 and th[lead] < math.pi / 2:
            v[lead] += 9.8 * 1.5 / H * math.sin(th[lead] + .02) * dt; th[lead] = min(math.pi / 2, th[lead] + v[lead] * dt)
            nx = lead + 1
            if nx < 5:
                gap = piv[nx] - T - piv[lead]
                if gap < H and math.sin(th[lead]) * H >= gap: v[nx] = v[lead] * .55; lead = nx
        else: hold += dt
        for i in range(lead - 1, -1, -1):
            x, z = corner(i + 1); a = math.atan2(x - piv[i], max(z, .001))
            if math.hypot(x - piv[i], z) > H: # the tip slides down the back of the next one
                lo, hi = th[i], math.pi / 2
                for _ in range(24):
                    m = (lo + hi) / 2; tx, tz = piv[i] + H * math.sin(m), H * math.cos(m); s, c = math.sin(th[i+1]), math.cos(th[i+1])
                    d = (tx - piv[i+1]) * c - tz * s + T      # distance past the back face
                    if d > 0: hi = m
                    else: lo = m
                a = lo
            th[i] = max(th[i], min(a, math.pi / 2))
        t += dt; out.append(list(th))
    return piv, out
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type != 'CPU') for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as x: print('cpu', x)
sc.render.resolution_x = W; sc.render.resolution_y = int(W * .46); sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = hexc('#0D1210'); w.node_tree.nodes['Background'].inputs[1].default_value = .7
def area(loc, tgt, size, power, col):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = hexc(col)[:3]; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = loc
    from mathutils import Vector; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area((-4, -5, 7), (2.5, 0, .8), 3.2, 900, '#fff1dc'); area((9, -5, 5), (5, 0, .5), 4, 260, '#b9d6c8'); area((3, 6, 4), (3, 0, 1), 5, 240, '#8fb8a4')
from mathutils import Vector
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); sc.camera = cam; c.lens = 47
cam.location = (-3.6, -9.4, 4.7); cam.rotation_euler = (Vector((3.2, .1, .84)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
lamp = bpy.data.lights.new('win', 'POINT'); lamp.energy = 26; lamp.color = (1, .6, .25); lamp.shadow_soft_size = .15; lo = bpy.data.objects.new('win', lamp); sc.collection.objects.link(lo); lo.location = (-.55, 0, 1.4); lo.parent = E[4]
for d in DAYS:
    piv, seq = simulate(d); print('DAY', d, 'seconds', round(len(seq) / 960, 2), 'home falls', seq[-1][4] > .1, flush=True)
    for k in range(N):
        th = [0] * 5 if k == 0 else seq[round((k - 1) / (N - 2) * (len(seq) - 1))] if N > 2 else seq[-1]
        for i, e in enumerate(E): e.location.x = piv[i]; e.rotation_euler = (0, th[i], 0)
        on = max(0, 1 - th[4] * 1.4); glow.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 5 * on; lamp.energy = 26 * on
        sc.render.filepath = f'{OUT}/d{d}_{k:02d}.png'; bpy.ops.render.render(write_still=True)
print('LISTO', flush=True)
