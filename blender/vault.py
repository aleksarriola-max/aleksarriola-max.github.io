# The Vault: one safe-deposit box per project, each with a small object from that project inside.
# blender -b --factory-startup -P vault.py -- <out folder> <frames> <width> <samples> [slug ...]
import bpy, sys, math, random, os
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]
OUT, N, WPX, SPP = A[0], int(A[1]), int(A[2]), int(A[3]); ONLY = A[4:]
R = math.radians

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
    group(since(sat), (.1, .02, .6), (R(-12), R(-16), R(-16)), .95)
def pitmind():
    def car():
        box(0, 0, .075, .13, .5, .06, 'red', .025); box(0, .2, .1, .1, .22, .1, 'red', .03); box(0, -.27, .06, .07, .16, .035, 'red', .015)
        box(0, -.34, .035, .3, .07, .012, 'cream', .004); box(0, .33, .19, .26, .07, .012, 'cream', .004)
        for s in (-1, 1):
            box(s * .13, .33, .16, .01, .09, .09, 'red', .003); box(s * .15, -.34, .05, .01, .08, .045, 'red', .003); box(s * .1, .06, .075, .09, .24, .055, 'red', .02)
            for y, r in ((-.2, .068), (.23, .076)):
                cyl(s * .185, y, r, r, .085, 'rubber', (0, R(90), 0), bevel=.012); cyl(s * .23, y, r, r * .5, .006, 'yellow', (0, R(90), 0)); cyl(s * .1, y, r, .008, .14, 'steel', (0, R(90), 0))
        ball(0, .03, .15, .042, 'yellow'); ring(0, .02, .14, .07, .009, 'dark', (R(12), 0, 0)); box(0, .12, .19, .035, .06, .07, 'dark', .01); text('63', 0, -.27, .0785, .055, 'cream', (0, 0, 0), .001)
    group(since(car), (.05, .04, .044), (0, 0, R(38)), .84)
    box(0, .05, .02, .66, .6, .04, 'dark', .01); [box(-.3 + i * .12, -.25, .043, .06, .04, .004, 'cream', 0) for i in range(6)]
    cyl(.03, .3, .5, .11, .02, 'yellow', (R(90), 0, 0), bevel=.003); text('63', .03, .285, .5, .12, 'dark', ext=.003)
def vuelta():
    random.seed(2); y0 = (-.13, -.12, .15); ball(*y0, .135, 'yarn')
    for i in range(34):
        q = Matrix.Rotation(random.uniform(0, 3.14), 3, 'X') @ Matrix.Rotation(random.uniform(0, 3.14), 3, 'Y') @ Matrix.Rotation(random.uniform(0, 3.14), 3, 'Z')
        line([tuple(Vector(y0) + q @ Vector((math.cos(k / 24 * 6.283) * .14, math.sin(k / 24 * 6.283) * .14, random.uniform(-.004, .004)))) for k in range(24)], .0085, 'yarn', True)
    box(.1, .12, .18, .36, .24, .34, 'woolgreen', .035); box(.1, .125, .335, .225, .2, .225, 'woolgreen', .02, (0, R(45), 0))
    for s in (-1, 1): box(.1 + s * .115, .12, .43, .3, .31, .05, 'woolred', .022, (0, R(s * 42), 0))
    box(.1, .0, .14, .1, .03, .2, 'wool', .015); [box(.1 + s * .11, -.005, .28, .07, .03, .08, 'glow', .01) for s in (-1, 1)]
    line([(-.13, -.25, .13), (-.02, -.28, .05), (.08, -.25, .02), (.17, -.12, .06), (.22, -.03, .16), (.21, -.02, .3), (.17, -.02, .4)], .009, 'yarn')
def faro():
    random.seed(3)
    for i in range(12): ball(random.uniform(-.24, .24), random.uniform(-.12, .16), .02, random.uniform(.06, .11), 'stone', (1.2, 1, .7), (random.random(), 0, random.random() * 3))
    for i in range(5):
        r = .125 - i * .013; cyl(0, 0, .12 + i * .085, r, .086, ('cream', 'navy')[i % 2], r2=r - .013)
    cyl(0, 0, .505, .1, .018, 'navy', bevel=.004); cyl(0, 0, .555, .05, .085, 'glass'); ball(0, 0, .555, .034, 'glow'); cyl(0, 0, .63, .072, .07, 'red', r2=.008)
    for k in range(10): a = k * .628; cyl(math.cos(a) * .09, math.sin(a) * .09, .535, .003, .045, 'steel')
    ring(0, 0, .558, .09, .003, 'steel'); box(0, -.115, .13, .045, .02, .08, 'wood', .005)
    o = cyl(.2, -.1, .56, .02, .42, 'beam', (0, R(90), R(-24)), r2=.11); o.visible_shadow = False
def llegue():
    def row():
        for i, (c, a) in enumerate((('teal', 0), ('yellow', 10), ('red', 27), ('blue', 52))):
            def door():
                box(0, 0, .22, .05, .25, .44, c, .008)
                for z in (.12, .31): box(-.027, 0, z, .008, .16, .13, 'cream', .005); box(-.032, 0, z, .008, .12, .09, c, .004)
                ball(-.04, -.095, .215, .017, 'brass')
            group(since(door), (.27 - i * .165, 0, .0), (0, R(-a), 0), 1)
        box(0, 0, -.008, .74, .34, .02, 'cream', .005)
    group(since(row), (.03, .06, .02), (0, 0, R(47)), .92)
def perfume():
    box(0, 0, .19, .32, .18, .34, 'glass', .035); box(0, 0, .155, .262, .125, .24, 'amber', .025)
    cyl(0, 0, .385, .055, .05, 'brass', bevel=.006); cyl(0, 0, .47, .075, .13, 'brass', bevel=.014); ring(0, 0, .41, .058, .006, 'brass')
    box(0, -.094, .17, .17, .004, .12, 'paper', .002); ring(0, -.098, .17, .04, .0025, 'burgundy', (R(90), 0, 0)); text('No 1', 0, -.098, .17, .034, 'burgundy', ext=.001)
    box(.24, .14, .2, .2, .02, .34, 'burgundy', .008, (R(-12), 0, R(-14))); ring(.236, .11, .22, .05, .004, 'brass', (R(78), 0, R(-14)))
def performance():
    box(.08, .12, .25, .34, .035, .46, 'burgundy', .012, (R(-13), 0, R(-9))); g = (R(77), 0, R(-9))
    ring(.093, .075, .29, .085, .006, 'brass', g); ring(.093, .075, .29, .05, .004, 'brass', (R(77), R(90), R(-9))); text('PASSPORT', .087, .052, .13, .05, 'brass', g, .002)
    box(-.05, -.16, .012, .42, .24, .02, 'paper', .004, (0, 0, R(8))); ring(.03, -.17, .025, .06, .005, 'red', (0, 0, 0)); text('OK', .03, -.17, .025, .05, 'red', (0, 0, R(14)), .002)
    cyl(-.2, -.12, .06, .06, .06, 'dark', bevel=.006); cyl(-.2, -.12, .15, .03, .13, 'wood', r2=.02); ball(-.2, -.12, .235, .046, 'wood')
    import bmesh
    me = bpy.data.meshes.new('ball'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.1)
    bm.edges.ensure_lookup_table(); L = bm.edges[0].calc_length(); bmesh.ops.bevel(bm, geom=list(bm.verts), offset=L / 3, offset_type='OFFSET', segments=1, affect='VERTICES')
    for f in bm.faces: f.material_index = 1 if len(f.verts) == 5 else 0
    bmesh.ops.triangulate(bm, faces=list(bm.faces)); bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=3, use_grid_fill=True)
    for v in bm.verts: v.co = v.co.normalized() * .098
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('ball', me); COL.objects.link(o); [me.materials.append(MATS[k]) for k in ('paper', 'dark')]
    for p in me.polygons: p.use_smooth = True
    o.location = (.27, -.19, .1); o.rotation_euler = (.5, .35, .2)

def nightdesk():
    box(0, .02, .02, .66, .5, .04, 'wood', .01); cyl(.16, .1, .05, .085, .025, 'brass', bevel=.006); line([(.16, .1, .06), (.19, .13, .22), (.15, .13, .38), (.04, .08, .47), (-.05, .02, .47)], .011, 'brass')
    cyl(-.075, .0, .42, .13, .12, 'enamel', (0, R(16), 0), r2=.045); ball(-.09, 0, .385, .038, 'glow')
    for i in range(3): box(-.1 + i * .01, -.11, .045 + i * .008, .26, .19, .006, 'paper', .002, (0, 0, R(-9 + i * 8)))
    for k in range(5): box(-.1 + (k % 2) * -.015, -.17 + k * .032, .068, .17 - (k % 3) * .03, .007, .003, 'ink', 0, (0, 0, R(7)))
    cyl(.2, -.13, .085, .045, .085, 'cream', bevel=.008); ring(.25, -.13, .085, .025, .007, 'cream', (R(90), 0, 0)); cyl(.2, -.13, .122, .038, .004, 'dark')
    l = bpy.data.lights.new('k', 'POINT'); l.energy = 2.2; l.color = (1, .72, .38); l.shadow_soft_size = .04; o = bpy.data.objects.new('k', l); o.location = (-.1, -.02, .33); COL.objects.link(o)
def mercado():
    cyl(0, 0, .03, .33, .06, 'sea', bevel=.01, v=80); ball(.03, .05, .05, .2, 'sand', (1.1, .9, .35)); ball(.12, .14, .08, .13, 'leaf', (1.1, 1, .7))
    for s in (-1, 1):
        for y in (-.02, .1): cyl(-.03 + s * .1, y, .19, .007, .2, 'wood')
    box(-.03, .0, .16, .22, .06, .07, 'wood', .006)
    for k in range(6): box(-.03 - .1 + k * .04, .03, .31, .04, .2, .012, ('red', 'cream')[k % 2], .002, (R(18), 0, 0))
    for k in range(6): ball(-.11 + k * .032, -.005, .21, .017, ('yellow', 'red', 'leaf')[k % 3])
    line([(.15, .12, .1), (.17, .13, .28), (.2, .12, .42), (.22, .11, .5)], .014, 'wood')
    for k in range(7): a = k * .9; line([(.22, .11, .5), (.22 + math.cos(a) * .08, .11 + math.sin(a) * .08, .54), (.22 + math.cos(a) * .16, .11 + math.sin(a) * .15, .47)], .011, 'leaf')
    o = ball(-.17, -.2, .085, .06, 'wood', (1.3, .62, .5)); cyl(-.17, -.2, .17, .004, .15, 'wood'); box(-.145, -.2, .19, .06, .003, .09, 'cream', .001)
def token():
    for y in (-.1, .1): box(0, y, .055, .72, .018, .03, 'steel', .004)
    for i in range(7): box(-.3 + i * .1, 0, .02, .045, .32, .035, 'wood', .005)
    a = (R(90), 0, R(12)); cyl(0, 0, .3, .23, .045, 'brass', a, bevel=.01, v=96); d = Vector((math.sin(R(12)), -math.cos(R(12)), 0))
    for r in (.2, .185): ring(d.x * .024, d.y * .024, .3, r, .005, 'brass', a)
    text('$', d.x * .022, d.y * .022, .3, .3, 'yellow', a, .012)
    for x, h in ((-.27, .14), (.27, .2)): cyl(x, .2, h / 2 + .03, .03, h, 'brass', bevel=.004)
def truecost():
    cyl(0, .05, .02, .15, .04, 'wood', bevel=.008); cyl(0, .05, .28, .012, .5, 'brass'); ball(0, .05, .54, .024, 'brass'); t = R(11)
    def pan(x, z, w):
        for k in range(3): a = k * 2.094 + .5; line([(x, .05, z), (x + math.cos(a) * .1, .05 + math.sin(a) * .1, z - .22)], .0022, 'brass', kind='POLY')
        cyl(x, .05, z - .23, .11, .02, 'brass', r2=.115, bevel=.003)
        if w: [cyl(x + .01 * (k % 2), .05, z - .21 + k * .02, .05, .017, 'yellow', bevel=.003) for k in range(5)]
        else: box(x, .05, z - .2, .1, .08, .02, 'paper', .002, (0, 0, .3))
    c, s = math.cos(t) * .24, math.sin(t) * .24; box(0, .05, .53, .5, .018, .018, 'brass', .005, (0, t, 0)); pan(-c, .53 + s, 0); pan(c, .53 - s, 1)
    line([(-.02, -.2, .012), (.0, -.21, .012)], .001, 'paper'); o = box(-.02, -.2, .012, .32, .11, .004, 'paper', .001, (0, 0, R(-6)))
    for k in range(5): box(-.13 + k * .055, -.19 - k * .005, .016, .035, .05 + .02 * (k % 2), .002, 'ink', 0, (0, 0, R(-6)))
def bookswap():
    z = 0
    for i, (c, w, h, a) in enumerate((('navy', .44, .075, 4), ('burgundy', .4, .06, -7), ('teal', .42, .085, 10), ('yellow', .34, .055, -14))):
        def bk():
            box(0, 0, 0, w, .28, h, c, .006); box(.012, -.004, 0, w - .012, .278, h - .02, 'paper', .001); box(-w / 2 + .012, 0, 0, .026, .284, h + .001, c, .008)
            box(-.02, -.141, 0, w * .4, .003, .01, 'brass', 0)
        group(since(bk), (-.02, .06, z + h / 2), (0, 0, R(a))); z += h
    for s, x, zz, m in ((1, 0, z + .14, 'brass'),):
        for k in (0, 1):
            pts = [(math.cos(R(20 + 140 * t / 12 + 180 * k)) * .12 - .02, .04, zz + math.sin(R(20 + 140 * t / 12 + 180 * k)) * .1) for t in range(13)]
            line(pts, .012, m); e = Vector(pts[-1]); d = (e - Vector(pts[-2])).normalized(); cyl(*(e + d * .025), .032, .06, m, d.to_track_quat('Z', 'Y').to_euler(), r2=.001)
def tallyhound():
    def dog():
        ball(0, .05, .24, .1, 'tan', (.95, 1.75, .95)); ball(0, -.11, .26, .095, 'tan', (.95, 1, 1.05))
        for s in (-1, 1):
            cyl(s * .055, -.12, .1, .026, .22, 'tan', r2=.03); cyl(s * .055, .16, .1, .026, .22, 'tan', r2=.036); ball(s * .055, -.14, .02, .032, 'cream', (1, 1.3, .7)); ball(s * .055, .14, .02, .032, 'cream', (1, 1.3, .7))
            ball(s * .085, -.2, .43, .05, 'wood', (.4, .75, 1.5), (0, R(-s * 14), 0)); ball(s * .034, -.285, .455, .011, 'dark')
        cyl(0, -.15, .34, .055, .16, 'tan', (R(28), 0, 0), r2=.05); ball(0, -.22, .45, .075, 'tan'); ball(0, -.3, .42, .045, 'cream', (.9, 1.4, .8)); ball(0, -.358, .432, .017, 'dark')
        ring(0, -.155, .345, .06, .011, 'red', (R(28), 0, 0)); cyl(0, -.215, .29, .02, .006, 'brass', (R(90), 0, 0)); line([(0, .2, .28), (0, .27, .36), (0, .27, .45)], .014, 'tan')
    group(since(dog), (.04, .02, .012), (0, 0, R(-40)), 1.05)
    box(-.17, -.2, .012, .24, .2, .008, 'paper', .002, (0, 0, R(10)))
    for k in range(3): box(-.15, -.255 + k * .055, .019, .13, .008, .003, 'ink', 0, (0, 0, R(10))); line([(-.262, -.27 + k * .055, .022), (-.25, -.282 + k * .055, .022), (-.23, -.25 + k * .055, .022)], .004, 'greenglow', kind='POLY')
def opsflow():
    box(0, .0, .015, .7, .5, .03, 'dark', .006); [box(-.28 + k * .14, -.06, .032, .07, .014, .003, 'cream', 0) for k in range(5)]
    box(.22, .1, .17, .1, .12, .3, 'enamel', .012); ball(.22, .1, .35, .03, 'greenglow'); box(.22, .038, .24, .06, .006, .05, 'greenglow', .003); a = R(38)
    def arm():
        for k in range(9): box(-.03 - k * .058, 0, 0, .058, .024, .036, ('red', 'cream')[k % 2], .002)
        cyl(.02, 0, 0, .035, .05, 'brass', (R(90), 0, 0), bevel=.004)
    group(since(arm), (.19, .02, .27), (0, a, 0))
    def slip(): box(0, 0, .1, .17, .01, .2, 'paper', .002); text('$420', 0, -.007, .145, .06, 'ink', ext=.001); [box(0, -.007, .1 - k * .025, .11, .002, .006, 'ink', 0) for k in range(3)]
    group(since(slip), (-.12, -.06, .03), (R(-6), 0, R(12)), 1.05)
def orcen():
    box(0, .1, .015, .64, .26, .03, 'dark', .006); H = [.12, .17, .15, .25, .33, .46]
    for i, h in enumerate(H): box(-.25 + i * .1, .1, .03 + h / 2, .068, .11, h, 'brass', .006)
    line([(-.25 + i * .1, .02, .1 + h) for i, h in enumerate(H)], .007, 'greenglow', kind='POLY'); [ball(-.25 + i * .1, .02, .1 + h, .014, 'greenglow') for i, h in enumerate(H)]
    box(0, -.17, .02, .3, .2, .035, 'cream', .01, (R(6), 0, R(-8))); [box(-.1 + (k % 4) * .06 + (k // 4) * .004, -.21 + (k // 4) * .045, .046 + (k // 4) * .005, .042, .03, .012, ('ink', 'teal', 'ink')[k % 3], .004, (R(6), 0, R(-8))) for k in range(12)]

BOXES = [('lifeline', lifeline), ('pitmind', pitmind), ('vuelta', vuelta), ('faro', faro), ('llegue', llegue), ('night-desk', nightdesk), ('performance-passport', performance), ('perfume-passport', perfume), ('token-station', token), ('mercado-bruma', mercado), ('tallyhound', tallyhound), ('opsflow', opsflow), ('true-cost-switcher', truecost), ('bookswap', bookswap), ('orcen-valuation-kit', orcen)]

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M()
m = bpy.data.materials.new('beam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader')
e.inputs[0].default_value = hexc('#ffdf9c'); e.inputs[1].default_value = 1.2; x.inputs[0].default_value = .11; nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); MATS['beam'] = m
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
ease = lambda t: t * t * (3 - 2 * t)
for i, (slug, make) in enumerate(BOXES):
    if ONLY and slug not in ONLY: continue
    COL = bpy.data.collections.new(slug); sc.collection.children.link(COL)
    objs = since(make); g = group(objs, (.035, .4, Z0), (0, 0, 0), 1.02); num.data.body = f'{i + 1:02d}'
    for k in ([0, N - 1] if N < 0 else range(N)):
        t = k / max(1, N - 1); a = ease(t); piv.rotation_euler = (0, 0, -R(84) * a); inner.energy = 9 * a; front.energy = 3.2 * a
        for o in COL.objects: o.hide_render = k == 0
        r.filepath = os.path.join(OUT, slug, f'{k:02d}.png'); bpy.ops.render.render(write_still=True)
    for o in list(COL.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc.collection.children.unlink(COL); print('DONE', slug, flush=True)
if not ONLY: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'vault.blend'))
