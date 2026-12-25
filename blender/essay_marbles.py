# Clinics as marbles in a dish for the essay "The average got better". Three green ones never change; the pale ones keep coming.
# blender -b --factory-startup -P marbles.py -- <out folder> <width> <samples>
import bpy, sys, math, os, random
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; OUT, W, SPP = A[0], int(A[1]), int(A[2]); os.makedirs(OUT, exist_ok=True)
def hexc(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c) + (1,)
def mat(n, col, rough=.3, coat=0, metal=0, emit=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = hexc(col); b.inputs['Emission Strength'].default_value = emit
    return m
for n in (6, 12, 24, 48, 96):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(7)
    pale = mat('pale', '#d9d3c2', .28, .6); green = mat('green', '#2fa06a', .2, .9, 0, .25); wood = mat('wood', '#5a3b25', .45, .3); fl = mat('floor', '#141c18', .55)
    bpy.ops.rigidbody.world_add(); sc.rigidbody_world.point_cache.frame_end = 260; sc.rigidbody_world.substeps_per_frame = 20
    def rb(o, t, shape, fr=.4):
        bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(type=t); o.rigid_body.collision_shape = shape; o.rigid_body.friction = fr; o.rigid_body.restitution = .15; o.rigid_body.use_margin = True; o.rigid_body.collision_margin = .002
    # the dish: a turned profile
    prof = [(0, 0), (1.2, .02), (1.75, .12), (2.05, .34), (2.2, .62), (2.3, .64), (2.32, .56), (2.15, .22), (1.7, -.08), (0, -.1)]
    V = []; F = []; S = 128
    for i in range(S):
        a = math.tau * i / S; V += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    P = len(prof)
    for i in range(S):
        for j in range(P - 1): F.append((i * P + j, ((i + 1) % S) * P + j, ((i + 1) % S) * P + j + 1, i * P + j + 1))
    me = bpy.data.meshes.new('dish'); me.from_pydata(V, [], F); me.update(); dish = bpy.data.objects.new('dish', me); sc.collection.objects.link(dish); me.materials.append(wood)
    for p in me.polygons: p.use_smooth = True
    rb(dish, 'PASSIVE', 'MESH')
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.1)); f = bpy.context.object; f.data.materials.append(fl)
    order = ['g' if i in (1, 3, 5) else 'p' for i in range(n)]
    for i, k in enumerate(order):
        a = i * 2.39996; r = .25 + 1.15 * math.sqrt((i % 24) / 24)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.2, segments=48, ring_count=24, location=(r * math.cos(a), r * math.sin(a), .5 + (i // 24) * .55 + random.random() * .1)); o = bpy.context.object
        for p in o.data.polygons: p.use_smooth = True
        o.data.materials.append(green if k == 'g' else pale); rb(o, 'ACTIVE', 'SPHERE')
    for fr in range(1, 241): sc.frame_set(fr)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
    try:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type != 'CPU') for d in p.devices]; sc.cycles.device = 'GPU'
    except Exception as x: print('cpu', x)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = hexc('#0D1210'); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    def area(loc, size, power, col):
        l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = hexc(col)[:3]; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-3, -2.5, 5), 1.6, 520, '#fff1dc'); area((4, 3, 3), 3, 160, '#a9d3bd')
    c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); sc.camera = cam; c.lens = 52; cam.location = (0, -6.4, 5.0); cam.rotation_euler = (Vector((0, 0, .1)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = W; sc.render.resolution_y = int(W * .56); sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.filepath = f'{OUT}/m{n}.png'; bpy.ops.render.render(write_still=True)
print('LISTO', flush=True)
