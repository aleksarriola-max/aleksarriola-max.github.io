# The Vault: one safe-deposit box per project, each with a small object from that project inside.
# blender -b --factory-startup -P vault.py -- <out folder> <frames> <width> <samples> [slug ...]
# Each object function returns a function of t (0 to 1) that moves it. At t=0 it is exactly where it was built, so loops are seamless.
# VAULT_MODE=open (door opens) | loop (object moves) | both | wall (one wide picture of the whole wall)
import bpy, sys, math, random, os
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]
OUT, N, WPX, SPP = A[0], int(A[1]), int(A[2]), int(A[3]); ONLY = A[4:]
R = math.radians; TAU = 2 * math.pi; MODE = os.environ.get('VAULT_MODE', 'both')
sin = lambda t: math.sin(TAU * t); cos = lambda t: math.cos(TAU * t); wave = lambda t: .5 - .5 * math.cos(TAU * t)   # wave: 0, 1, 0

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c) + (1,)
MATS = {}
def mat(name, col='#888888', rough=.5, metal=0, emit=0, trans=0, coat=0, bump=0, scale=60, sheen=0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    c = hexc(col); b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if trans: b.inputs['Transmission Weight'].default_value = trans
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .15
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if bump:
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 6
        k = nt.nodes.new('ShaderNodeBump'); k.inputs['Strength'].default_value = bump; k.inputs['Distance'].default_value = .01
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], t.inputs['Vector'])
        nt.links.new(t.outputs['Fac'], k.inputs['Height']); nt.links.new(k.outputs['Normal'], b.inputs['Normal'])
    MATS[name] = m; return m
def M():
    mat('enamel', '#35594a', .3, 0, coat=.6, bump=.12, scale=26); mat('frame', '#1c2923', .45, .2, bump=.1, scale=40)
    mat('velvet', '#1c3529', .97, bump=.3, scale=220); mat('brass', '#d2a24a', .25, 1)
    mat('steel', '#aab4ad', .3, 1); mat('dark', '#0b0f0d', .6); mat('cream', '#efe6d0', .6); mat('paper', '#f6f0df', .8)
    mat('red', '#b5342c', .4, coat=.4); mat('blue', '#234a8c', .4, coat=.3); mat('navy', '#16243f', .5); mat('wood', '#7b4a2a', .55, bump=.3, scale=14)
    mat('yarn', '#5b3fc4', .9, sheen=.8, bump=.5, scale=300); mat('wool', '#f0dcc2', .95, sheen=.7, bump=.6, scale=160); mat('woolred', '#b8492f', .95, sheen=.7, bump=.6, scale=160); mat('woolgreen', '#3f7f66', .95, sheen=.7, bump=.6, scale=160)
    mat('glow', '#ffc978', .5, emit=6); mat('greenglow', '#7dffb0', .5, emit=1.6); mat('redglow', '#ff4b3a', .5, emit=9)
    mat('glass', '#ffffff', .02, trans=1); mat('amber', '#e58a2c', .03, trans=.92); mat('sea', '#1d7f8f', .12, coat=.8, bump=.5, scale=18); mat('sand', '#e2c58d', .9, bump=.4, scale=80)
    mat('leaf', '#3d8a4a', .7); mat('stone', '#8d918a', .9, bump=.6, scale=22); mat('rubber', '#141414', .8); mat('burgundy', '#6d1f33', .55, bump=.35, scale=120)
    mat('yellow', '#e3b23c', .45, coat=.3); mat('teal', '#2f8f86', .5, coat=.3); mat('ink', '#24352c', .7); mat('tan', '#b9793f', .85, bump=.3, scale=70)

COL = None
def add(o, m=None, smooth=False, bevel=0, seg=3):
    if m: o.data.materials.clear(); o.data.materials.append(MATS[m])
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
    if smooth and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
    for c in list(o.users_collection): c.objects.unlink(o)
    COL.objects.link(o); return o
def box(x, y, z, sx, sy, sz, m, bevel=.006, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return add(o, m, bevel=bevel)
def cyl(x, y, z, r, h, m, rot=(0, 0, 0), r2=None, bevel=0, v=48, smooth=True):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v, location=(x, y, z), rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, vertices=v, location=(x, y, z), rotation=rot)
    o = add(bpy.context.object, m, bevel=bevel)
    if smooth:
        for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def ball(x, y, z, r, m, s=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=40, ring_count=22, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = s; return add(o, m, smooth=True)
def ring(x, y, z, r, t, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=64, minor_segments=12, location=(x, y, z), rotation=rot); return add(bpy.context.object, m, smooth=True)
def line(pts, t, m, cyc=False, kind='NURBS'):
    c = bpy.data.curves.new('l', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = t; c.bevel_resolution = 4; c.use_fill_caps = True
    s = c.splines.new(kind); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    if kind == 'NURBS': s.order_u = 3; s.use_endpoint_u = not cyc
    s.use_cyclic_u = cyc; o = bpy.data.objects.new('l', c); COL.objects.link(o); c.materials.append(MATS[m]); return o
def text(s, x, y, z, size, m, rot=(R(90), 0, 0), ext=.004, align='CENTER'):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = ext; c.align_x = align; c.align_y = 'CENTER'
    if FONT: c.font = FONT
    o = bpy.data.objects.new('t', c); o.location = (x, y, z); o.rotation_euler = rot; COL.objects.link(o); c.materials.append(MATS[m]); return o
def group(objs, loc=(0, 0, 0), rot=(0, 0, 0), s=1):
    e = bpy.data.objects.new('g', None); COL.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = rot; e.scale = (s, s, s); return e
def since(f):
    a = set(COL.objects); f(); return [o for o in COL.objects if o not in a]

# ── the objects. Floor is z=0, they fit in about .66 wide × .72 high × .6 deep; -y faces you ──
def lifeline():
    random.seed(4)
    for i in range(26):
        a = random.uniform(0, 6.3); d = random.uniform(0, .27); s = random.uniform(.05, .13)
        box(math.cos(a) * d, math.sin(a) * d * .7, s * .4 + (.27 - d) * .32, s * 1.5, s, s * .7, random.choice(['stone', 'stone', 'cream', 'steel']), .004, (random.uniform(-.6, .6), random.uniform(-.6, .6), random.uniform(0, 3)))
    P = [(-.36, 0), (-.18, 0), (-.13, .04), (-.09, 0), (-.05, 0), (-.02, .17), (.03, -.1), (.07, .03), (.11, 0), (.36, 0)]
    line([(x, -.26, .3 + z) for x, z in P], .009, 'greenglow', kind='POLY')
    def sat():
        box(0, 0, 0, .1, .1, .12, 'brass', .008); cyl(0, -.07, 0, .035, .03, 'steel', (R(90), 0, 0), r2=.055)
        for s in (-1, 1):
            cyl(s * .08, 0, 0, .006, .07, 'steel', (0, R(90), 0)); box(s * .2, 0, 0, .17, .008, .1, 'blue', .003)
            for k in range(3): box(s * (.14 + k * .06), -.006, 0, .004, .004, .1, 'steel', 0)
    g = group(since(sat), (.1, .02, .6), (R(-12), R(-16), R(-16)), .95); b = ball(-.36, -.262, .3, .022, 'greenglow')
    def go(t):
        g.location.z = .6 + .02 * sin(t); g.rotation_euler.z = R(-16) + R(9) * sin(t); x = -.36 + .72 * t
        for (a, p), (c, q) in zip(P, P[1:]):
            if a <= x <= c: b.location = (x, -.262, .3 + p + (q - p) * (x - a) / (c - a))
        b.scale = [min(1, 12 * t, 12 * (1 - t))] * 3
    return go
def pitmind():
    def car():
        box(0, 0, .075, .13, .5, .06, 'red', .025); box(0, .2, .1, .1, .22, .1, 'red', .03); box(0, -.27, .06, .07, .16, .035, 'red', .015)
        box(0, -.34, .035, .3, .07, .012, 'cream', .004); box(0, .33, .19, .26, .07, .012, 'cream', .004)
        for s in (-1, 1):
            box(s * .13, .33, .16, .01, .09, .09, 'red', .003); box(s * .15, -.34, .05, .01, .08, .045, 'red', .003); box(s * .1, .06, .075, .09, .24, .055, 'red', .02)
            for y, r in ((-.2, .068), (.23, .076)):
                cyl(s * .185, y, r, r, .085, 'rubber', (0, R(90), 0), bevel=.012); cyl(s * .23, y, r, r * .5, .006, 'yellow', (0, R(90), 0)); cyl(s * .1, y, r, .008, .14, 'steel', (0, R(90), 0))
        ball(0, .03, .15, .042, 'yellow'); ring(0, .02, .14, .07, .009, 'dark', (R(12), 0, 0)); box(0, .12, .19, .035, .06, .07, 'dark', .01); text('63', 0, -.27, .0785, .055, 'cream', (0, 0, 0), .001)
    g = group(since(car), (.05, .04, .044), (0, 0, R(38)), .84)
    box(0, .05, .02, .66, .6, .04, 'dark', .01); dash = [box(-.3 + i * .12, -.25, .043, .06, .04, .004, 'cream', 0) for i in range(6)]
    cyl(.03, .3, .5, .11, .02, 'yellow', (R(90), 0, 0), bevel=.003); text('63', .03, .285, .5, .12, 'dark', ext=.003)
    def go(t):
        for i, d in enumerate(dash): d.location.x = -.36 + ((i * .12 + .06 - .48 * t) % .72); d.scale.x = min(1, max(.01, (d.location.x + .36) / .05), max(.01, (.36 - d.location.x) / .05))
        g.location.z = .044 + .006 * abs(math.sin(TAU * 4 * t)); g.rotation_euler.z = R(38) + R(2.5) * sin(t); g.location.x = .05 + .02 * sin(t)
    return go
def vuelta():
    random.seed(2); y0 = (0, 0, 0); n0 = set(COL.objects); ball(*y0, .135, 'yarn')
    for i in range(34):
        q = Matrix.Rotation(random.uniform(0, 3.14), 3, 'X') @ Matrix.Rotation(random.uniform(0, 3.14), 3, 'Y') @ Matrix.Rotation(random.uniform(0, 3.14), 3, 'Z')
        line([tuple(Vector(y0) + q @ Vector((math.cos(k / 24 * 6.283) * .14, math.sin(k / 24 * 6.283) * .14, random.uniform(-.004, .004)))) for k in range(24)], .0085, 'yarn', True)
    ya = group([o for o in COL.objects if o not in n0], (-.13, -.12, .15))
    box(.1, .12, .18, .36, .24, .34, 'woolgreen', .035); box(.1, .125, .335, .225, .2, .225, 'woolgreen', .02, (0, R(45), 0))
    for s in (-1, 1): box(.1 + s * .115, .12, .43, .3, .31, .05, 'woolred', .022, (0, R(s * 42), 0))
    box(.1, .0, .14, .1, .03, .2, 'wool', .015); win = [box(.1 + s * .11, -.005, .28, .07, .03, .08, 'glow', .01) for s in (-1, 1)]
    line([(-.13, -.25, .13), (-.02, -.28, .05), (.08, -.25, .02), (.17, -.12, .06), (.22, -.03, .16), (.21, -.02, .3), (.17, -.02, .4)], .009, 'yarn')
    def go(t):
        ya.rotation_euler = (0, R(26) * sin(t), R(8) * sin(t)); ya.location.x = -.13 + .045 * sin(t); ya.scale.z = 1 - .04 * wave(2 * t)
        for k, w in enumerate(win): w.scale.z = 1 - .85 * max(0, 1 - abs(t - .5) * 14)
    return go
def faro():
    random.seed(3)
    for i in range(12): ball(random.uniform(-.24, .24), random.uniform(-.12, .16), .02, random.uniform(.06, .11), 'stone', (1.2, 1, .7), (random.random(), 0, random.random() * 3))
    for i in range(5):
        r = .125 - i * .013; cyl(0, 0, .12 + i * .085, r, .086, ('cream', 'navy')[i % 2], r2=r - .013)
    cyl(0, 0, .505, .1, .018, 'navy', bevel=.004); cyl(0, 0, .555, .05, .085, 'glass'); ball(0, 0, .555, .034, 'glow'); cyl(0, 0, .63, .072, .07, 'red', r2=.008)
    for k in range(10): a = k * .628; cyl(math.cos(a) * .09, math.sin(a) * .09, .535, .003, .045, 'steel')
    ring(0, 0, .558, .09, .003, 'steel'); box(0, -.115, .13, .045, .02, .08, 'wood', .005)
    o = cyl(.21, 0, 0, .02, .42, 'beam', (0, R(90), 0), r2=.11); o.visible_shadow = False; import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[q for q in bm.faces if len(q.verts) > 4], context='FACES'); bm.to_mesh(o.data); g = group([o], (0, 0, .56), (0, 0, R(-24)))
    l = bpy.data.lights.new('spot', 'SPOT'); l.energy = 9; l.color = (1, .82, .5); l.spot_size = R(40); l.shadow_soft_size = .02; q = bpy.data.objects.new('spot', l); q.rotation_euler = (0, R(-90), 0); q.location = (.1, 0, 0); COL.objects.link(q); q.parent = g
    def go(t): g.rotation_euler.z = R(-24) - TAU * t
    return go
def llegue():
    D = []
    def row():
        for i, (c, a) in enumerate((('teal', 0), ('yellow', 10), ('red', 27), ('blue', 52))):
            def door():
                box(0, 0, .22, .05, .25, .44, c, .008)
                for z in (.12, .31): box(-.027, 0, z, .008, .16, .13, 'cream', .005); box(-.032, 0, z, .008, .12, .09, c, .004)
                ball(-.04, -.095, .215, .017, 'brass')
            D.append((group(since(door), (.27 - i * .165, 0, .0), (0, R(-a), 0), 1), a, i))
        box(0, 0, -.008, .74, .34, .02, 'cream', .005)
    group(since(row), (.03, .06, .02), (0, 0, R(47)), .92)
    def go(t):   # they stand up one by one, then the last one falls again
        for g, a, i in D: g.rotation_euler.y = -R(a) * (1 - ease(min(1, max(0, (t - .08 - .07 * (3 - i)) / .2))) + ease(min(1, max(0, (t - .62 - .06 * i) / .16))) ** 2)
    return go
def perfume():
    n0 = set(COL.objects); box(0, 0, .19, .32, .18, .34, 'glass', .035); box(0, 0, .155, .262, .125, .24, 'amber', .025)
    cyl(0, 0, .385, .055, .05, 'brass', bevel=.006); cyl(0, 0, .47, .075, .13, 'brass', bevel=.014); ring(0, 0, .41, .058, .006, 'brass')
    box(0, -.094, .17, .17, .004, .12, 'paper', .002); ring(0, -.098, .17, .04, .0025, 'burgundy', (R(90), 0, 0)); text('No 1', 0, -.098, .17, .034, 'burgundy', ext=.001); g = group([o for o in COL.objects if o not in n0]); random.seed(5); mist = [(ball(-.09, 0, .47, .0065, 'mist'), random.random(), random.uniform(-.1, .12), random.uniform(-.07, .07)) for k in range(60)]
    box(.24, .14, .2, .2, .02, .34, 'burgundy', .008, (R(-12), 0, R(-14))); ring(.236, .11, .22, .05, .004, 'brass', (R(78), 0, R(-14)))
    def go(t):
        g.rotation_euler.z = R(7) * sin(t)
        for q, d, z, y in mist: p = (t - .1 - .12 * d) / .7; on = 0 < p < 1; q.location = (-.08 - .24 * (1 - (1 - p) ** 2) * (.6 + .4 * d), y * p, .47 + z * p) if on else (0, .1, .2); q.scale = [(.5 + p) * (1 - p) * 1.6 if on else .001] * 3
    go(0); return go
def performance():
    box(.08, .12, .25, .34, .035, .46, 'burgundy', .012, (R(-13), 0, R(-9))); g = (R(77), 0, R(-9))
    ring(.093, .075, .29, .085, .006, 'brass', g); ring(.093, .075, .29, .05, .004, 'brass', (R(77), R(90), R(-9))); text('PASSPORT', .087, .052, .13, .05, 'brass', g, .002)
    box(-.05, -.16, .012, .42, .24, .02, 'paper', .004, (0, 0, R(8))); ring(.03, -.17, .025, .06, .005, 'red', (0, 0, 0)); text('OK', .03, -.17, .025, .05, 'red', (0, 0, R(14)), .002)
    g = group([cyl(0, 0, .06, .06, .06, 'dark', bevel=.006), cyl(0, 0, .15, .03, .13, 'wood', r2=.02), ball(0, 0, .235, .046, 'wood')], (-.2, -.12, 0))
    import bmesh
    me = bpy.data.meshes.new('ball'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.1)
    bm.edges.ensure_lookup_table(); L = bm.edges[0].calc_length(); bmesh.ops.bevel(bm, geom=list(bm.verts), offset=L / 3, offset_type='OFFSET', segments=1, affect='VERTICES')
    for f in bm.faces: f.material_index = 1 if len(f.verts) == 5 else 0
    bmesh.ops.triangulate(bm, faces=list(bm.faces)); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=3, use_grid_fill=True)
    for v in bm.verts: v.co = v.co.normalized() * .098
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('ball', me); COL.objects.link(o); [me.materials.append(MATS[k]) for k in ('paper', 'dark')]
    for p in me.polygons: p.use_smooth = True
    o.location = (.27, -.19, .1); o.rotation_euler = (.5, .35, .2)
    def go(t):
        k = abs(math.sin(TAU * t)); o.location.z = .1 + .16 * k; o.rotation_euler.z = .2 + TAU * t
        u = ease(min(1, max(0, (t - .05) / .3))) - ease(min(1, max(0, (t - .62) / .3))); g.location = (-.2 + .2 * u, -.12 - .03 * u, .14 * math.sin(math.pi * u) - (.03 if u > .98 else 0) + (.03 if u > .98 else 0) + .012 * u)
    return go

def nightdesk():
    box(0, .02, .02, .66, .5, .04, 'wood', .01); cyl(.16, .1, .05, .085, .025, 'brass', bevel=.006); line([(.16, .1, .06), (.19, .13, .22), (.15, .13, .38), (.04, .08, .47), (-.05, .02, .47)], .011, 'brass')
    cyl(-.075, .0, .42, .13, .12, 'enamel', (0, R(16), 0), r2=.045); ball(-.09, 0, .385, .038, 'glow')
    pg = [];
    for i in range(3): pg.append(box(0, 0, 0, .26, .19, .006, 'paper', .002)) if i == 2 else box(-.1 + i * .01, -.11, .045 + i * .008, .26, .19, .006, 'paper', .002, (0, 0, R(-9 + i * 8)))
    for k in range(5): pg.append(box((k % 2) * -.015, -.06 + k * .03, .005, .17 - (k % 3) * .03, .007, .003, 'ink', 0))
    cyl(.2, -.13, .085, .045, .085, 'cream', bevel=.008); ring(.25, -.13, .085, .025, .007, 'cream', (R(90), 0, 0)); cyl(.2, -.13, .122, .038, .004, 'dark')
    l = bpy.data.lights.new('k', 'POINT'); l.energy = 2.2; l.color = (1, .72, .38); l.shadow_soft_size = .04; o = bpy.data.objects.new('k', l); o.location = (-.1, -.02, .33); COL.objects.link(o)
    for p in pg: p.location.x += .13
    g = group(pg, (-.21, -.11, .061), (0, 0, R(7))); st = [ball(.2, -.13, .15, .012, 'steam') for k in range(6)]
    def go(t):
        g.rotation_euler.y = -R(24) * wave(t) ** 2; l.energy = 2.2 * (1 + .1 * sin(3 * t))
        for k, q in enumerate(st): p = (t + k / 6) % 1; q.location = (.2 + .014 * math.sin(6 * p + k), -.13, .13 + .17 * p); q.scale = [(.4 + 1.6 * p) * min(1, 6 * p) * (1 - p)] * 3
    return go
def mercado():
    cyl(0, 0, .03, .33, .06, 'sea', bevel=.01, v=80); ball(.03, .05, .05, .2, 'sand', (1.1, .9, .35)); ball(.12, .14, .08, .13, 'leaf', (1.1, 1, .7))
    for s in (-1, 1):
        for y in (-.02, .1): cyl(-.03 + s * .1, y, .19, .007, .2, 'wood')
    box(-.03, .0, .16, .22, .06, .07, 'wood', .006)
    for k in range(6): box(-.03 - .1 + k * .04, .03, .31, .04, .2, .012, ('red', 'cream')[k % 2], .002, (R(18), 0, 0))
    for k in range(6): ball(-.11 + k * .032, -.005, .21, .017, ('yellow', 'red', 'leaf')[k % 3])
    line([(.15, .12, .1), (.17, .13, .28), (.2, .12, .42), (.22, .11, .5)], .014, 'wood')
    palm = [];
    for k in range(7): a = k * .9; palm.append(line([(.22, .11, .5), (.22 + math.cos(a) * .08, .11 + math.sin(a) * .08, .54), (.22 + math.cos(a) * .16, .11 + math.sin(a) * .15, .47)], .011, 'leaf'))
    b = group([ball(0, 0, 0, .06, 'wood', (1.3, .62, .5)), cyl(0, 0, .085, .004, .15, 'wood'), box(.025, 0, .105, .06, .003, .09, 'cream', .001)], (-.17, -.2, .085))
    def go(t): b.location = (-.17 + .13 * wave(t), -.2 - .045 * wave(t), .085 + .006 * sin(2 * t)); b.rotation_euler = (R(7) * sin(2 * t), 0, R(-10) * sin(t)); [setattr(p, 'rotation_euler', (0, R(3) * sin(t + i * .03), 0)) for i, p in enumerate(palm)]
    return go
def token():
    for y in (-.1, .1): box(0, y, .055, .72, .018, .03, 'steel', .004)
    for i in range(7): box(-.3 + i * .1, 0, .02, .045, .32, .035, 'wood', .005)
    n0 = set(COL.objects); a = (R(90), 0, 0); cyl(0, 0, 0, .23, .045, 'brass', a, bevel=.01, v=96); d = Vector((0, -1, 0))
    for r in (.2, .185): ring(d.x * .024, d.y * .024, 0, r, .005, 'brass', a)
    text('$', d.x * .022, d.y * .022, 0, .3, 'yellow', a, .012); c = group([o for o in COL.objects if o not in n0]); g = group([c], (0, 0, .3), (0, 0, R(12)))
    for x, h in ((-.27, .14), (.27, .2)): cyl(x, .2, h / 2 + .03, .03, h, 'brass', bevel=.004)
    def go(t): x = .1 * sin(t); g.location.x = x; c.rotation_euler.y = x / .23; g.rotation_euler.z = R(12) + R(10) * sin(t)
    return go
def truecost():
    cyl(0, .05, .02, .15, .04, 'wood', bevel=.008); cyl(0, .05, .28, .012, .5, 'brass'); ball(0, .05, .54, .024, 'brass'); t = R(11)
    def pan(w):
        o = [line([(0, 0, 0), (math.cos(k * 2.094 + .5) * .1, math.sin(k * 2.094 + .5) * .1, -.22)], .0022, 'brass', kind='POLY') for k in range(3)] + [cyl(0, 0, -.23, .11, .02, 'brass', r2=.115, bevel=.003)]
        o += [cyl(.01 * (k % 2), 0, -.21 + k * .02, .05, .017, 'yellow', bevel=.003) for k in range(5)] if w else [box(0, 0, -.2, .1, .08, .02, 'paper', .002, (0, 0, .3))]
        return group(o)
    bar = box(0, .05, .53, .5, .018, .018, 'brass', .005); L, Q = pan(0), pan(1)
    def go(u): t = R(11) * cos(u); c, s = math.cos(t) * .24, math.sin(t) * .24; bar.rotation_euler.y = t; L.location = (-c, .05, .53 + s); Q.location = (c, .05, .53 - s)
    go(0)
    line([(-.02, -.2, .012), (.0, -.21, .012)], .001, 'paper'); o = box(-.02, -.2, .012, .32, .11, .004, 'paper', .001, (0, 0, R(-6)))
    for k in range(5): box(-.13 + k * .055, -.19 - k * .005, .016, .035, .05 + .02 * (k % 2), .002, 'ink', 0, (0, 0, R(-6)))
    return go
def bookswap():
    z = 0
    for i, (c, w, h, a) in enumerate((('navy', .44, .075, 4), ('burgundy', .4, .06, -7), ('teal', .42, .085, 10), ('yellow', .34, .055, -14))):
        def bk():
            box(0, 0, 0, w, .28, h, c, .006); box(.012, -.004, 0, w - .012, .278, h - .02, 'paper', .001); box(-w / 2 + .012, 0, 0, .026, .284, h + .001, c, .008)
            box(-.02, -.141, 0, w * .4, .003, .01, 'brass', 0)
        group(since(bk), (-.02, .06, z + h / 2), (0, 0, R(a))); z += h
    n0 = set(COL.objects)
    for s, x, zz, m in ((1, 0, 0, 'brass'),):
        for k in (0, 1):
            pts = [(math.cos(R(20 + 140 * t / 12 + 180 * k)) * .12, 0, zz + math.sin(R(20 + 140 * t / 12 + 180 * k)) * .1) for t in range(13)]
            line(pts, .012, m); e = Vector(pts[-1]); d = (e - Vector(pts[-2])).normalized(); cyl(*(e + d * .025), .032, .06, m, d.to_track_quat('Z', 'Y').to_euler(), r2=.001)
    g = group([o for o in COL.objects if o not in n0], (-.02, .04, z + .14))
    def go(t): g.rotation_euler.y = -math.pi * ease(t); g.rotation_euler.z = 0
    return go
def tallyhound():
    T = []
    def dog():
        ball(0, .05, .24, .1, 'tan', (.95, 1.75, .95)); ball(0, -.11, .26, .095, 'tan', (.95, 1, 1.05))
        for s in (-1, 1):
            cyl(s * .055, -.12, .1, .026, .22, 'tan', r2=.03); cyl(s * .055, .16, .1, .026, .22, 'tan', r2=.036); ball(s * .055, -.14, .02, .032, 'cream', (1, 1.3, .7)); ball(s * .055, .14, .02, .032, 'cream', (1, 1.3, .7))
        cyl(0, -.15, .34, .055, .16, 'tan', (R(28), 0, 0), r2=.05); T.append(group([ball(0, -.05, .07, .075, 'tan'), ball(0, -.13, .04, .045, 'cream', (.9, 1.4, .8)), ball(0, -.188, .052, .017, 'dark')] + [ball(s * .085, -.03, .05, .05, 'wood', (.4, .75, 1.5), (0, R(-s * 14), 0)) for s in (-1, 1)] + [ball(s * .034, -.115, .075, .011, 'dark') for s in (-1, 1)], (0, -.17, .38)))
        ring(0, -.155, .345, .06, .011, 'red', (R(28), 0, 0)); cyl(0, -.215, .29, .02, .006, 'brass', (R(90), 0, 0)); T.append(group([line([(0, 0, 0), (0, .07, .08), (0, .07, .17)], .014, 'tan')], (0, .2, .28)))
    group(since(dog), (.04, .02, .012), (0, 0, R(-40)), 1.05)
    box(-.17, -.2, .012, .24, .2, .008, 'paper', .002, (0, 0, R(10)))
    for k in range(3): box(-.15, -.255 + k * .055, .019, .13, .008, .003, 'ink', 0, (0, 0, R(10))); line([(-.262, -.27 + k * .055, .022), (-.25, -.282 + k * .055, .022), (-.23, -.25 + k * .055, .022)], .004, 'greenglow', kind='POLY')
    def go(t): T[1].rotation_euler.y = R(28) * sin(4 * t); T[0].rotation_euler = (R(20) * wave(t), R(10) * sin(t), R(-8) * sin(t))
    return go
def opsflow():
    box(0, .0, .015, .7, .5, .03, 'dark', .006); [box(-.28 + k * .14, -.06, .032, .07, .014, .003, 'cream', 0) for k in range(5)]
    box(.22, .1, .17, .1, .12, .3, 'enamel', .012); ball(.22, .1, .35, .03, 'greenglow'); box(.22, .038, .24, .06, .006, .05, 'greenglow', .003); a = R(38)
    def arm():
        for k in range(9): box(-.03 - k * .058, 0, 0, .058, .024, .036, ('red', 'cream')[k % 2], .002)
        cyl(.02, 0, 0, .035, .05, 'brass', (R(90), 0, 0), bevel=.004)
    g = group(since(arm), (.19, .02, .27), (0, a, 0))
    def slip(): box(0, 0, .1, .17, .01, .2, 'paper', .002); text('$420', 0, -.007, .145, .06, 'ink', ext=.001); [box(0, -.007, .1 - k * .025, .11, .002, .006, 'ink', 0) for k in range(3)]
    p = group(since(slip), (-.12, -.06, .03), (R(-6), 0, R(12)), 1.05)
    def go(t):
        u = ease(min(1, max(0, t / .22))) - ease(min(1, max(0, (t - .55) / .22))); g.rotation_euler.y = a * (1 - u) + R(2) * math.sin(40 * t) * max(0, .3 - t) * u
        p.location.x = -.12 - .06 * u; p.location.z = .03 + .01 * abs(math.sin(TAU * 3 * t)) * (t > .78)
    return go
def orcen():
    box(0, .1, .015, .64, .26, .03, 'dark', .006); H = [.12, .17, .15, .25, .33, .46]
    B = [group([box(0, 0, h / 2, .068, .11, h, 'brass', .006)], (-.25 + i * .1, .1, .03)) for i, h in enumerate(H)]
    ln = line([(-.25 + i * .1, .02, .1 + h) for i, h in enumerate(H)], .007, 'greenglow', kind='POLY'); dots = [ball(-.25 + i * .1, .02, .1 + h, .014, 'greenglow') for i, h in enumerate(H)]
    box(0, -.17, .02, .3, .2, .035, 'cream', .01, (R(6), 0, R(-8))); [box(-.1 + (k % 4) * .06 + (k // 4) * .004, -.21 + (k // 4) * .045, .046 + (k // 4) * .005, .042, .03, .012, ('ink', 'teal', 'ink')[k % 3], .004, (R(6), 0, R(-8))) for k in range(12)]
    def go(t):
        for i, h in enumerate(H):
            k = 1 - .8 * max(0, math.sin(math.pi * min(1, max(0, (t - i * .07) / .6)))) ** 2; B[i].scale.z = k; z = .1 + h * k; dots[i].location.z = z; ln.data.splines[0].points[i].co.z = z
    return go

# ── five more ──
def rebound():
    cyl(-.13, .06, .17, .1, .32, 'amber', bevel=.02); cyl(-.13, .06, .35, .06, .05, 'dark', bevel=.006); cyl(-.13, .06, .43, .034, .12, 'dark', r2=.03, bevel=.004); ball(-.13, .06, .52, .042, 'dark', (1, 1, 1.2)); cyl(-.13, .06, .15, .1015, .15, 'paper')
    text('not', -.13, -.044, .18, .055, 'ink', ext=.001); text('yet', -.13, -.044, .125, .055, 'ink', ext=.001); ring(-.045, -.03, .27, .034, .006, 'steel', (R(80), 0, R(35)))
    ph = [box(0, 0, 0, .2, .024, .38, 'dark', .02), box(0, -.0135, 0, .176, .004, .345, 'yellow', .012)]; no = text('Not yet', 0, -.017, .07, .054, 'ink', ext=.001); n7 = text('7', 0, -.017, -.045, .13, 'ink', ext=.001)
    ys = [box(0, -.0165, 0, .176, .004, .345, 'okay', .012), text('Yes', 0, -.0205, .02, .085, 'ink', ext=.001)]; g = group(ph + [no, n7] + ys, (.19, -.1, .23), (R(-8), R(6), R(-14)))
    def go(t):
        k = 1 if .45 < t < .93 else 0
        for q in ys: q.scale = [1 if k else .001] * 3
        u = math.sin(math.pi * min(1, max(0, t / .42))) if t < .42 else 0; g.location.x = .19 - .09 * u; g.rotation_euler.z = R(-14) + R(14) * u; g.location.z = .23 + .012 * sin(t)
    go(0); return go
def byear():
    box(-.07, .12, .2, .5, .3, .32, 'cream', .02); box(-.14, -.034, .2, .32, .012, .27, 'dark', .008); box(-.15, -.042, .2, .23, .006, .18, 'warm', .012); cyl(-.15, -.062, .137, .03, .05, 'blue', r2=.062, bevel=.003); [line([(-.165 + k * .03, -.064, .175), (-.172 + k * .03, -.064, .2), (-.158 + k * .03, -.064, .225), (-.165 + k * .03, -.064, .25)], .0035, 'cream') for k in range(2)]
    box(.025, -.055, .2, .018, .03, .22, 'steel', .006); box(.11, -.036, .2, .11, .012, .28, 'dark', .004); time = text('2:30', .11, -.044, .305, .04, 'greenglow', ext=.001)
    [ball(.075 + (k % 3) * .035, -.044, .245 - (k // 3) * .042, .008, 'cream', (1, .3, 1)) for k in range(9)]
    f = group([cyl(0, 0, 0, .02, .16, 'tan', (R(62), 0, 0), bevel=.004), ball(0, -.0, 0, .001, 'tan')], (.11, -.13, .16)); tip = ball(.11, -.06, .2, .021, 'tan'); f2 = group([tip])
    G = group([ring(s * .075, 0, 0, .055, .009, 'dark', (R(90), 0, 0)) for s in (-1, 1)] + [cyl(0, 0, .012, .006, .05, 'dark', (0, R(90), 0))] + [cyl(s * .135, .07, .01, .005, .15, 'dark', (R(90), 0, 0)) for s in (-1, 1)] + [ball(.128, -.008, .02, .012, 'greenglow')], (-.05, -.02, .47), (R(-6), 0, R(10)), 1.15)
    rg = [ring(.12, -.03, .5, .05, .004, 'glow', (R(90), 0, 0)) for k in range(3)]
    K = [(0, 0), (.035, .045), (0, .085), (-.035, .045), (0, 0)]
    def go(t):
        i = min(3, int(t * 4)); u = ease(min(1, (t * 4 - i) * 1.8)); a, b = K[i], K[i + 1]; dx, dz = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; pr = .012 * max(0, math.sin(math.pi * ((t * 4 - i) - .6) / .4)) if (t * 4 - i) > .6 else 0
        f.location = (.11 + dx, -.13 + pr, .16 + dz - .0); f2.location = (dx, pr, dz)
        for k, q in enumerate(rg): p = (t * 2 + k / 3) % 1; q.scale = [.25 + 1.15 * p] * 3; q.location = (.2, -.02, .5); q.data.materials[0] = MATS['glow'] if p < .8 else MATS['ghost']
    go(0); return go
def storyforge():
    def clap():
        box(0, 0, .15, .46, .03, .3, 'dark', .008); [box(-.18 + k * .093, -.017, .27, .05, .003, .045, 'cream', 0, (0, R(25), 0)) for k in range(5)]; text('SCENE 1', -.02, -.017, .19, .05, 'cream', ext=.001); box(0, -.017, .155, .4, .002, .004, 'cream', 0); text('human + AI', -.02, -.017, .11, .046, 'cream', ext=.001); box(0, -.017, .07, .4, .002, .004, 'cream', 0)
    group(since(clap), (0, .06, .02), (R(-7), 0, R(-8)), 1.05)
    top = group([box(.23, 0, .022, .46, .03, .045, 'dark', .006)] + [box(.05 + k * .093, -.017, .022, .05, .003, .046, 'cream', 0, (0, R(-25), 0)) for k in range(5)], (-.236, .058, .342), (R(-7), R(-24), R(-8)), 1.05)
    ch = [ring(-.2 + k * .068, -.2, .045, .034, .009, 'brass', ((R(90) if k % 2 else R(25)), 0, 0)) for k in range(5)]; seal = group([cyl(0, 0, 0, .07, .022, 'red', (R(78), 0, 0), bevel=.007), text('S', 0, -.016, .002, .08, 'yellow', (R(78), 0, 0), .003)], (.2, -.2, .075)); seal.children[0].data.materials[0] = MATS['burgundy']
    def go(t):
        u = ease(min(1, t / .16)) ** 2 - ease(min(1, max(0, (t - .3) / .4))); top.rotation_euler.y = R(-24) * (1 - u) - R(5) * math.sin(math.pi * min(1, max(0, (t - .16) / .09)))
        for k, c in enumerate(ch): c.location.z = .045 + .022 * max(0, math.sin(math.pi * min(1, max(0, (t - .3 - k * .07) / .2))))
        seal.rotation_euler.y = 0; seal.scale = [1 + .12 * max(0, math.sin(math.pi * min(1, max(0, (t - .65) / .2))))] * 3
    return go
def missionmind():
    pl = ball(.12, .12, .2, .17, 'blue'); [ball(.12 + math.sin(a) * .13, .12 - math.cos(a) * .13, .2 + z, .06, 'leaf', (1, .7, .6)) for a, z in ((-.5, .05), (.3, -.06), (.9, .07))]; ring(.12, .12, .2, .235, .007, 'brass', (R(68), R(14), 0))
    def rk(): cyl(0, 0, .16, .05, .22, 'cream', bevel=.004); cyl(0, 0, .32, .05, .1, 'red', r2=.004); ball(0, -.045, .2, .021, 'blue'); [box(math.cos(a) * .058, math.sin(a) * .058, .075, .05, .01, .08, 'red', .003, (0, 0, a)) for a in (.5, 2.6, 4.7)]; cyl(0, 0, .045, .032, .03, 'steel', r2=.026)
    r_ = since(rk); fl = cyl(0, 0, -.03, .003, .12, 'flame', r2=.024); g = group(r_ + [fl], (-.17, -.1, .12), (R(4), R(14), 0), 1.05); mo = ball(0, 0, 0, .026, 'steel'); q = Matrix.Rotation(R(14), 3, 'Y') @ Matrix.Rotation(R(68), 3, 'X'); random.seed(8); [ball(random.uniform(-.3, .32), .33, random.uniform(.1, .7), random.uniform(.003, .007), 'glow') for k in range(16)]
    def go(t): mo.location = Vector((.12, .12, .2)) + q @ Vector((math.cos(TAU * t - 1) * .235, math.sin(TAU * t - 1) * .235, 0)); g.location.z = .12 + .035 * sin(t); fl.scale = (1, 1, 1 + .3 * sin(6 * t)); pl.rotation_euler.z = TAU * t
    go(0); return go
def orcentax():
    c = [box(0, 0, 0, .3, .42, .05, 'ink', .016), box(0, .14, .028, .25, .08, .006, 'okay', .004), text('42,188', .115, .135, .033, .058, 'ink', (0, 0, 0), .001, 'RIGHT')]; keys = [box(-.09 + (k % 4) * .06, .06 - (k // 4) * .062, .034, .046, .046, .02, 'brass' if k % 4 == 3 else 'cream', .006) for k in range(16)]
    group(c + keys, (.12, -.02, .2), (R(52), 0, R(-12)), 1); box(.13, .12, .09, .3, .06, .18, 'wood', .01, (R(-20), 0, R(-12)))
    roll = cyl(-.17, .1, .09, .06, .17, 'paper', (0, R(90), 0)); [cyl(-.17 + s * .1, .1, .09, .072, .016, 'brass', (0, R(90), 0), bevel=.004) for s in (-1, 1)]
    rows = [box(-.02 * (k % 2), -.006, 0, .11 - .03 * (k % 3), .003, .011, 'ink', 0) for k in range(7)]; rg = group(rows + [box(0, 0, .25, .16, .005, .5, 'paper', .001)], (-.17, .03, .09), (R(-6), 0, 0)); tot = box(-.17, -.15, .015, .2, .13, .012, 'red', .004, (0, 0, R(14))); text('PAID', -.17, -.155, .0225, .06, 'cream', (0, 0, R(14)), .001)
    def go(t):
        for k, o in enumerate(rows): z = .02 + ((k * .065 + .455 * t) % .455); o.location.z = z; o.scale.x = min(1, z / .04, (.475 - z) / .03)
        roll.rotation_euler.x = -TAU * t
        for k, o in enumerate(keys): o.location.z = .034 - .012 * max(0, 1 - abs(((t * 6 - (k * 5 % 6)) + 3) % 6 - 3) * 3)
    go(0); return go

hold = lambda t, a, b, c, d: ease(min(1, max(0, (t - a) / (b - a)))) - ease(min(1, max(0, (t - c) / (d - c))))   # 0, then 1, then 0
def outsette():   # the student's case opens at four o'clock with today's brief
    box(0, .02, .1, .5, .34, .18, 'navy', .02); box(0, .02, .192, .46, .3, .008, 'cream', .002); [box(s * .14, -.155, .13, .05, .014, .06, 'brass', .005) for s in (-1, 1)]; [box(s * .23, -.02, .1, .02, .345, .185, 'tan', .006) for s in (-1, 1)]
    lid = group([box(0, -.17, .035, .5, .34, .07, 'navy', .02), box(0, -.17, -.002, .46, .3, .008, 'teal', .002), box(0, -.345, .03, .16, .016, .02, 'tan', .006)] + [box(s * .23, -.17, .035, .02, .345, .074, 'tan', .006) for s in (-1, 1)], (0, .19, .2))
    br = group([box(0, 0, .14, .3, .008, .3, 'paper', .002), box(-.04, -.006, .25, .18, .003, .025, 'ink', 0)] + [box(-.01 - .02 * (k % 2), -.006, .2 - k * .04, .22 - .04 * (k % 2), .003, .01, 'ink', 0) for k in range(4)] + [box(.09, -.006, .25, .04, .003, .04, 'red', .002)], (-.07, .06, .0), (R(-8), 0, 0))
    cyl(.17, .4, .62, .125, .03, 'brass', (R(90), 0, 0), bevel=.006); cyl(.17, .382, .62, .108, .012, 'paper', (R(90), 0, 0)); [box(.17 + math.sin(k * TAU / 12) * .09, .374, .62 + math.cos(k * TAU / 12) * .09, .008, .004, .018, 'ink', 0, (0, k * TAU / 12, 0)) for k in range(12)]
    hr = group([box(0, 0, .026, .013, .005, .055, 'ink', 0)], (.17, .37, .62)); mn = group([box(0, 0, .037, .008, .005, .08, 'red', 0)], (.17, .366, .62)); ball(.17, .366, .62, .01, 'brass')
    def go(t):
        o = hold(t, .16, .36, .82, .98); u = ease(min(1, max(0, (t - .02) / .2))); lid.rotation_euler.x = R(-104) * o; br.location.z = -.13 + .3 * hold(t, .3, .48, .74, .88); br.scale = [max(.001, min(1, o * 4))] * 3
        mn.rotation_euler.y = TAU * u; hr.rotation_euler.y = R(90) + R(30) * u - R(30) * ease(min(1, max(0, (t - .9) / .1)))
    go(0); return go
def matchmind():   # a tactics board: the play is drawn, then checked
    b = [box(0, 0, .31, .62, .03, .46, 'wood', .01), box(0, -.017, .31, .56, .006, .4, 'pitch', .002), box(0, -.021, .31, .006, .002, .4, 'cream', 0), ring(0, -.021, .31, .06, .003, 'cream', (R(90), 0, 0))] + [box(s * .235, -.021, .31, .09, .002, .005, 'cream', 0) if z == 0 else box(s * .235, -.021, .31 + z * .09, .09, .002, .005, 'cream', 0) for s in (-1, 1) for z in (-1, 1)] + [box(s * .19, -.021, .31, .005, .002, .18, 'cream', 0) for s in (-1, 1)]
    red = [cyl(x, -.032, z, .024, .02, 'red', (R(90), 0, 0), bevel=.005) for x, z in ((-.2, .4), (-.1, .22), (.05, .43))]; blu = [cyl(x, -.032, z, .024, .02, 'blue', (R(90), 0, 0), bevel=.005) for x, z in ((.16, .4), (.13, .24), (.24, .31))]
    P = [(-.2, .4), (-.12, .33), (-.02, .27), (.07, .3), (.12, .36), (.2, .33), (.262, .31)]; dots = [ball(x, -.03, z, .0085, 'glow') for x, z in [(P[i][0] + (P[i + 1][0] - P[i][0]) * j / 3, P[i][1] + (P[i + 1][1] - P[i][1]) * j / 3) for i in range(6) for j in range(3)]]
    bl = ball(-.2, -.05, .4, .02, 'paper'); G = group(b + red + blu + dots + [bl], (0, .1, .0), (R(-9), 0, 0)); [box(s * .2, .2, .16, .025, .025, .34, 'wood', .004, (R(20), 0, 0)) for s in (-1, 1)]
    tag = group([box(0, 0, 0, .34, .02, .11, 'okay', .02), text('Verified', .035, -.012, 0, .062, 'ink', ext=.001), line([(-.135, -.014, 0), (-.12, -.014, -.018), (-.09, -.014, .024)], .007, 'ink', kind='POLY')], (.02, -.16, .1), (R(-12), 0, R(-5)))
    def go(t):
        u = ease(min(1, max(0, (t - .06) / .42))); f = u * 6; i = min(5, int(f)); q = f - i; back = ease(min(1, max(0, (t - .86) / .12))); x, z = P[i][0] + (P[i + 1][0] - P[i][0]) * q, P[i][1] + (P[i + 1][1] - P[i][1]) * q
        bl.location = (x + (P[0][0] - x) * back, -.05, z + (P[0][1] - z) * back); bl.rotation_euler.y = TAU * 2 * u
        for k, d in enumerate(dots): d.scale = [max(.001, 1 if u * 18 > k and t < .86 else .001)] * 3
        k = hold(t, .54, .64, .84, .92); tag.scale = [max(.001, k * (1 + .18 * math.sin(math.pi * min(1, max(0, (t - .6) / .1)))))] * 3
    go(0); return go
def funding():   # reach a milestone, and the plant pays you
    cyl(0, .02, .1, .11, .2, 'terra', r2=.15, bevel=.006); cyl(0, .02, .2, .165, .045, 'terra', bevel=.008); cyl(0, .02, .218, .148, .012, 'soil')
    J = [(0, .02, .21), (.03, .02, .31), (-.025, .02, .42), (.03, .02, .53), (0, .02, .62)]; stem = line(J, .011, 'leaf'); stem.data.bevel_factor_mapping_end = 'SPLINE'; L = []; C = []
    for i, (x, z, sd, coin) in enumerate(((.02, .3, 1, 0), (-.01, .37, -1, 0), (-.02, .43, 1, 1), (.02, .5, -1, 1), (.02, .56, 1, 1), (0, .63, 0, 1))):
        if coin: C.append((group([cyl(0, 0, 0, .062, .018, 'yellow', (R(90), 0, 0), bevel=.005), ring(0, -.01, 0, .047, .004, 'brass', (R(90), 0, 0)), text('$', 0, -.012, 0, .075, 'brass', ext=.002)], (x + sd * .125, .0, z + (.045 if sd else .05))), i)); 
        if sd: L.append((group([ball(sd * .065, 0, .012, .07, 'leaf', (1, .28, .42), (0, R(-sd * 22), 0))], (x, .02, z)), i))
    mk = [group([cyl(0, 0, .06, .005, .12, 'steel'), box(.03, 0, .1, .055, .005, .035, c, .002)], (-.28 + k * .075, -.06 - k * .06, .0)) for k, c in enumerate(('teal', 'yellow', 'red'))]
    can = group([cyl(0, 0, 0, .07, .12, 'teal', r2=.06, bevel=.006), cyl(-.11, 0, .015, .012, .14, 'teal', (0, R(-58), 0), r2=.016), ring(.075, 0, .01, .045, .009, 'teal', (R(90), 0, 0))], (.26, -.05, .6)); dr = [ball(0, 0, 0, .01, 'sea', (.8, .8, 1.4)) for k in range(6)]
    def go(t):
        g = hold(t, .16, .62, .88, .99); stem.data.bevel_factor_end = max(.02, .12 + .88 * g)
        for o, i in L: o.scale = [max(.001, ease(min(1, max(0, (g * 1.25 - .1 - i * .15) / .16))))] * 3
        for o, i in C: k = ease(min(1, max(0, (g * 1.25 - .16 - i * .16) / .14))); o.scale = [max(.001, k)] * 3; o.rotation_euler.z = TAU * (1 - k) + R(16) * sin(2 * t + i * .2)
        for k, m in enumerate(mk): m.rotation_euler.y = R(80) * (1 - ease(min(1, max(0, (g - .25 - k * .27) / .12))))
        w = hold(t, .0, .1, .3, .42); can.rotation_euler.y = R(-34) * w; can.location = (.26 - .02 * w, -.05, .6 + .02 * w); can.scale = [max(.001, 1 - hold(t, .42, .52, .9, .99))] * 3
        for k, d in enumerate(dr): p = (t * 5 + k / 6) % 1; on = .08 < t < .34; d.location = (.1 - .03 * p, -.04, .6 - .37 * p * p); d.scale = [1 if on else .001] * 3
    go(0); return go
def deepbook():   # an order book, literally: bids rise on one page and asks on the other
    A = group([box(-.155, 0, 0, .31, .42, .03, 'navy', .008), box(-.15, 0, .03, .285, .39, .035, 'paper', .004)], (0, 0, .05), (0, R(7), 0)); B = group([box(.155, 0, 0, .31, .42, .03, 'navy', .008), box(.15, 0, .03, .285, .39, .035, 'paper', .004)], (0, 0, .05), (0, R(-7), 0)); cyl(0, 0, .05, .024, .42, 'brass', (R(90), 0, 0))
    bars = []
    for sd, par, m in ((-1, A, 'mint'), (1, B, 'red')):
        for i in range(5):
            for j in range(3): b = group([box(0, 0, .5, .042, .075, 1, m, .004)], (sd * (.035 + i * .054), -.115 + j * .115, .046)); b.parent = par; bars.append((b, sd, i, j))
    coin = group([cyl(0, 0, 0, .06, .02, 'yellow', (R(90), 0, 0), bevel=.005), ring(0, -.011, 0, .045, .004, 'brass', (R(90), 0, 0))], (0, -.05, .5)); rib = line([(.0, -.2, .07), (.01, -.26, .05), (.0, -.29, .012)], .008, 'burgundy')
    def go(t):
        for b, sd, i, j in bars: b.scale.z = max(.01, (.05 + .062 * i + .02 * ((i * 3 + j * 5) % 4)) * (1 + .32 * math.sin(TAU * (t + i * .11 + j * .23) + (0 if sd < 0 else 2.4))))
        coin.location = (.09 * sin(t), -.05, .5 + .045 * cos(2 * t)); coin.rotation_euler.z = TAU * t
    go(0); return go

def newproject():   # for a project nobody has modelled yet: a small screen that plays its own video. The glass is a hole; the page puts the video behind it.
    box(0, .1, .36, .62, .035, .37, 'dark', .02); box(0, .083, .36, .56, .012, .315, 'hole', 0)
    cyl(0, .1, .1, .022, .17, 'brass', bevel=.004); cyl(0, .08, .015, .16, .03, 'wood', bevel=.008); [cyl(.225 + k * .03, .081, .185, .006, .01, 'greenglow' if k == 0 else 'brass', (R(90), 0, 0)) for k in range(2)]
    tag = group([line([(0, 0, 0), (-.012, 0, -.05), (0, 0, -.1)], .004, 'red'), box(0, 0, -.155, .115, .01, .11, 'tan', .012), ring(0, -.006, -.115, .011, .003, 'brass', (R(90), 0, 0)), text('new', 0, -.007, -.165, .05, 'ink', ext=.001)], (-.3, .04, .5))
    def go(t): tag.rotation_euler = (0, R(13) * sin(t), R(16) * sin(t + .15))
    go(0); return go

BOXES = [('lifeline', lifeline), ('pitmind', pitmind), ('vuelta', vuelta), ('faro', faro), ('llegue', llegue), ('night-desk', nightdesk), ('performance-passport', performance), ('perfume-passport', perfume), ('token-station', token), ('mercado-bruma', mercado), ('tallyhound', tallyhound), ('opsflow', opsflow), ('true-cost-switcher', truecost), ('bookswap', bookswap), ('orcen-valuation-kit', orcen), ('rebound', rebound), ('by-ear', byear), ('storyforge', storyforge), ('missionmind', missionmind), ('orcen-tax', orcentax), ('outsette', outsette), ('matchmind', matchmind), ('adaptive-funding-engine', funding), ('deepbook-market-os', deepbook), ('new-project', newproject)]

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M()
m = bpy.data.materials.new('beam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader')
e.inputs[0].default_value = hexc('#ffdf9c'); e.inputs[1].default_value = 1.2; x.inputs[0].default_value = .13; nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); MATS['beam'] = m
for n, c, st, mix in (('mist', '#ffe2b8', .9, .35), ('steam', '#ffffff', .5, .1), ('ghost', '#000000', 0, 0)):
    k = m.copy(); k.name = n; b = k.node_tree; [setattr(q.inputs[0], 'default_value', hexc(c)) or setattr(q.inputs[1], 'default_value', st) for q in b.nodes if q.type == 'EMISSION']; [setattr(q.inputs[0], 'default_value', mix) for q in b.nodes if q.type == 'MIX_SHADER']; MATS[n] = k
mat('okay', '#9fe0b4', .5); q = bpy.data.materials.new('hole'); q.use_nodes = True; q.node_tree.nodes.clear(); a_, b_ = q.node_tree.nodes.new('ShaderNodeHoldout'), q.node_tree.nodes.new('ShaderNodeOutputMaterial'); q.node_tree.links.new(a_.outputs[0], b_.inputs[0]); MATS['hole'] = q; mat('pitch', '#1f6236', .85); mat('terra', '#b9603c', .8, bump=.2, scale=60); mat('soil', '#3a2618', 1, bump=.8, scale=90); mat('mint', '#4fc98a', .45); mat('warm', '#f0913a', .6, emit=.35); mat('flame', '#ff9a3c', .5, emit=5)
ease = lambda t: t * t * (3 - 2 * t)
FONT = None
for f in ('C:/Windows/Fonts/georgia.ttf', 'C:/Windows/Fonts/times.ttf'):
    if os.path.exists(f): FONT = bpy.data.fonts.load(f); break
base = bpy.data.collections.new('base'); sc.collection.children.link(base); COL = base
HW, Z0, Z1 = .42, -.36, .5   # opening
# frame face around the opening, with a groove at the tile edge
for x, z, w, h in ((-.46, 0, .08, 1.18), (.46, 0, .08, 1.18), (0, .545, .84, .09), (0, -.475, .84, .23)): box(x, .06, z, w, .12, h, 'frame', 0)
for x in (-.5, .5): box(x, -.001, 0, .006, .01, 1.2, 'dark', 0)
for z in (-.59, .59): box(0, -.001, z, 1.02, .01, .006, 'dark', 0)
for x, z, w, h in ((-.43, .07, .012, .88), (.43, .07, .012, .88), (0, .51, .872, .012), (0, -.37, .872, .012)): box(x, -.003, z, w, .014, h, 'brass', .003)
# inside
D = .86
box(0, D, .07, .9, .02, .92, 'velvet', 0); box(0, D / 2, Z0 - .01, .9, D, .02, 'velvet', 0); box(0, D / 2, Z1 + .01, .9, D, .02, 'velvet', 0)
for s in (-1, 1): box(s * (HW + .01), D / 2, .07, .02, D, .92, 'velvet', 0)
# door, hinged on the left
piv = bpy.data.objects.new('hinge', None); piv.location = (-.415, 0, 0); base.objects.link(piv)
def door():
    box(.415, .025, .07, .826, .05, .846, 'enamel', .014); box(.415, -.004, .07, .66, .012, .68, 'enamel', .012); box(.415, .053, .07, .74, .006, .76, 'steel', .004)
    box(.415, -.013, .29, .25, .008, .13, 'brass', .006); cyl(.60, -.02, -.03, .062, .024, 'brass', (R(90), 0, 0), bevel=.005); cyl(.60, -.033, -.018, .014, .006, 'dark', (R(90), 0, 0)); box(.60, -.033, -.042, .012, .006, .034, 'dark', 0)
    cyl(.24, -.02, -.03, .062, .024, 'brass', (R(90), 0, 0), bevel=.005); cyl(.24, -.033, -.018, .014, .006, 'dark', (R(90), 0, 0)); box(.24, -.033, -.042, .012, .006, .034, 'dark', 0)
    for z in (-.23, .37): cyl(.0, -.008, z, .016, .1, 'brass')
for o in since(door): o.parent = piv
num = text('01', .415, -.0195, .287, .115, 'dark', ext=.003); num.parent = piv
def area(loc, size, energy, col, aim, name):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = col; o = bpy.data.objects.new(name, l); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); base.objects.link(o); return l
area((-3.2, -6, 5.5), 4, 520, (.95, 1, .96), (0, 0, 0), 'key'); area((5, -5, 1), 3, 140, (.8, .92, 1), (0, 0, 0), 'fill'); area((-1.2, -13, 3.4), 5, 900, (1, .97, .92), (0, 0, 0), 'soft')
inner = area((0, .3, .485), .5, 0, (1, .82, .56), (0, .36, -.4), 'inner'); front = area((.1, -.12, .42), .22, 0, (1, .88, .7), (0, .4, -.2), 'front')
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .5, .43, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .22
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); base.objects.link(co); sc.camera = co; co.location = (0, -9, .9); co.rotation_euler = (R(90), 0, 0)
cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = 36 * 9; cam.shift_y = -.9; cam.clip_end = 50
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = WPX; r.resolution_y = round(WPX * 1.18); r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.cycles.transmission_bounces = 10; r.use_persistent_data = True
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .1
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'; sc.cycles.denoiser = 'OPTIX'
except Exception as ex: print('CPU', ex)
for i, (slug, make) in enumerate(BOXES):
    if ONLY and slug not in ONLY: continue
    COL = bpy.data.collections.new(slug); sc.collection.children.link(COL)
    n0 = set(COL.objects); go = make(); g = group([o for o in COL.objects if o not in n0], (.035, .4, Z0), (0, 0, 0), 1.02); num.data.body = f'{i + 1:02d}' if slug != 'new-project' else 'NEW'; num.data.size = .115 if slug != 'new-project' else .085; r.film_transparent = slug == 'new-project'; r.image_settings.color_mode = 'RGBA' if slug == 'new-project' else 'RGB'
    def shoot(name):
        r.filepath = os.path.join(OUT, slug, name); bpy.ops.render.render(write_still=True)
    def door_at(a): piv.rotation_euler = (0, 0, -R(84) * a); inner.energy = 9 * a; front.energy = 3.2 * a
    if MODE in ('open', 'both'):
        for k in range(N):
            door_at(ease(k / max(1, N - 1)))
            for o in COL.objects: o.hide_render = k == 0
            shoot(f'{k:02d}.png')
    if MODE in ('loop', 'both'):
        door_at(1); LN = 24
        for k in ([int(v) for v in os.environ['VAULT_FRAMES'].split(',')] if os.environ.get('VAULT_FRAMES') else range(LN)): go(k / LN); bpy.context.view_layer.update(); shoot(f'l{k:02d}.png')
    if MODE == 'wall':   # keep this box: move it to its place and give it its own door, frame and lights
        off = Vector((i % 5, 0, -(i // 5) * 1.18)); a = (1, 1, 1, 1, 1, 1, 1, .3)[i % 8]; go(.0); new = {}
        g.location += off
        for o in list(base.objects):
            if o.name in ('key', 'fill', 'soft') or o.type == 'CAMERA': continue
            c = o.copy(); new[o] = c; COL.objects.link(c)
            if o.type == 'LIGHT': c.data = o.data.copy(); c.data.energy = {'inner': 9, 'front': 3.2}[o.name] * a
            if o is num: c.data = o.data.copy()
        for o, c in new.items():
            if o.parent: c.parent = new[o.parent]
            else: c.location = o.location + off
        new[piv].rotation_euler = (0, 0, -R(84) * a); print('DONE', slug, flush=True); continue
    for o in list(COL.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc.collection.children.unlink(COL); print('DONE', slug, flush=True)
if MODE == 'wall':
    for o in list(base.objects):
        if o.name not in ('key', 'fill', 'soft') and o.type != 'CAMERA': o.hide_render = True; o.hide_viewport = True
    for n in ('key', 'fill', 'soft'): o = bpy.data.objects[n]; o.location += Vector((2, 0, -1.8)); o.data.size *= 2; o.data.energy *= 1.9
    co.location = (4.5, -7.6, -.55); co.rotation_euler = (Vector((1.45, 0, -1.8)) - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.shift_y = 0; cam.lens = 56
    r.resolution_x = WPX; r.resolution_y = round(WPX * .525); r.filepath = os.path.join(OUT, 'wall.png'); bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Vault_wall.blend'))
