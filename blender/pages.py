# One moving object for each page of the portfolio, on a transparent background.
# blender -b --factory-startup -P pages.py -- <out folder> <frames> <width> <samples> [name ...]     (PAGE_FRAMES=0,9,18 renders only those)
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'vault.py'), encoding='utf-8').read().split('# ── the objects.')[0])   # same materials and helpers as the vault
seg = lambda t, a, b: min(1, max(0, (t - a) / (b - a)))
ease = lambda x: x * x * (3 - 2 * x)
pop = lambda x: 0 if x <= 0 else 1 if x >= 1 else 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2      # goes a little past, then settles
hold = lambda t, a, b, c, d, up=ease, down=ease: up(seg(t, a, b)) - down(seg(t, c, d))               # 0, then 1, then 0

def cases():   # a case file, and the glass that finds the one line that matters
    box(0, 0, .02, 1.02, .78, .025, 'tan', .012); box(-.33, .41, .02, .3, .08, .022, 'tan', .012)
    for i in range(3): box(.012 * i, -.01 * i, .04 + i * .008, .9, .68, .006, 'paper', .002, (0, 0, R(1.6 * i - 1.5)))
    for k in range(8):
        if k != 4: box(-.1 + (.02 * (k % 3)), .24 - k * .07, .0635, .58 - .12 * (k % 3), .016, .003, 'ink', 0)
    box(-.09, .24 - 4 * .07, .064, .56, .02, .003, 'red', 0); bars = [box(.33, .16 - k * .1, .066, .1, .06, .004, c, .002) for k, c in enumerate(('teal', 'yellow', 'teal'))]
    clip = group([box(0, 0, 0, .012, .2, .012, 'steel', .004), box(.05, 0, 0, .012, .16, .012, 'steel', .004), cyl(.025, .1, 0, .031, .012, 'steel')], (-.36, .31, .075))
    gl = [ring(0, 0, 0, .17, .022, 'brass'), cyl(0, 0, 0, .165, .012, 'glass', bevel=.004), cyl(.0, -.215, 0, .02, .07, 'brass', (R(90), 0, 0)), cyl(0, -.38, 0, .032, .28, 'wood', (R(90), 0, 0), r2=.026, bevel=.008)]
    g = group(gl, (0, 0, .2), (R(8), 0, R(38))); mark = group([line([(-.06, .0, 0), (-.02, -.05, 0), (.07, .07, 0)], .014, 'greenglow', kind='POLY')], (.32, -.215, .075))
    def go(t):
        a, b, c = hold(t, .0, .22, .82, 1), hold(t, .2, .42, .62, .86), hold(t, .34, .48, .8, .95, up=pop)
        g.location = (.26 - .5 * a + .28 * b, .24 - .14 * a - .1 * b, .2 + .05 * math.sin(math.pi * seg(t, 0, .22)) - .05 * hold(t, .42, .5, .58, .66)); g.rotation_euler = (R(8), R(6 * sin(t)), R(38 - 10 * a + 6 * b)); mark.scale = [max(.001, c)] * 3
    return go

def coding():   # the vault's own door: the wheel spins, the bolts pull back, the door opens
    ring(0, .06, .56, .5, .06, 'frame', (R(90), 0, 0)); cyl(0, .16, .56, .5, .16, 'velvet', (R(90), 0, 0), v=96); box(0, .1, .03, 1.0, .3, .06, 'frame', .012)
    glow = ring(0, .07, .56, .36, .012, 'greenglow', (R(90), 0, 0)); box(0, .0, .3, .62, .13, .02, 'steel', .004); [box(-.17 + .17 * c + .085 * r_, -.0, .335 + .062 * r_, .15, .1, .055, 'yellow', .012) for r_ in range(3) for c in range(3 - r_)]
    n0 = set(COL.objects); cyl(0, -.03, 0, .46, .07, 'enamel', (R(90), 0, 0), bevel=.014, v=96); ring(0, -.068, 0, .4, .012, 'brass', (R(90), 0, 0)); cyl(0, .05, 0, .42, .02, 'steel', (R(90), 0, 0), v=96)
    for k in range(12): a = k * TAU / 12; cyl(math.cos(a) * .435, -.066, math.sin(a) * .435, .014, .014, 'brass', (R(90), 0, 0))
    text('AA', 0, -.07, .235, .14, 'brass', ext=.006); bolts = [(cyl(0, 0, 0, .026, .16, 'steel', (0, R(90), 0), bevel=.006), z) for z in (-.2, 0, .2)]
    W = group([ring(0, 0, 0, .17, .02, 'brass', (R(90), 0, 0)), cyl(0, 0, 0, .05, .06, 'brass', (R(90), 0, 0), bevel=.008)] + [cyl(math.cos(a) * .1, 0, math.sin(a) * .1, .013, .2, 'brass', (0, R(90) - a, 0)) for a in (0, TAU / 3, 2 * TAU / 3)] + [ball(math.cos(a) * .225, 0, math.sin(a) * .225, .032, 'brass') for a in (0, TAU / 3, 2 * TAU / 3)], (0, -.12, -.06)); cyl(0, -.07, -.06, .028, .1, 'steel', (R(90), 0, 0))
    D = group([o for o in COL.objects if o not in n0], (.5, 0, 0)); H = group([D], (-.5, -.09, .56)); [cyl(-.5, -.1, .56 + z, .035, .13, 'brass', bevel=.006) for z in (-.2, .2)]; [setattr(box(.04, -.045, z, .16, .02, .07, 'brass', .005), 'parent', H) for z in (-.2, .2)]
    def go(t):
        w = hold(t, .05, .32, .72, .96); o = hold(t, .3, .52, .6, .78, up=pop); W.rotation_euler.y = TAU * 1.25 * w; H.rotation_euler.z = -R(58) * o
        for b, z in bolts: b.location = (.45 - .09 * w + (.0 if z == 0 else -.03), .02, z)
        glow.scale = [.8 + .2 * o] * 3
    return go

def client():   # real clients: an ice cream shop and a jet broker, in the same sky
    cyl(0, 0, .03, .26, .06, 'wood', bevel=.012); cyl(0, 0, .13, .14, .16, 'steel', r2=.12, bevel=.004); cone = cyl(0, 0, .34, .035, .5, 'tan', r2=.19, v=64)
    for k in range(8):
        for s in (-1, 1): line([(math.cos(k * TAU / 8 + s * u * 1.6) * (.036 + .155 * u + .002), math.sin(k * TAU / 8 + s * u * 1.6) * (.036 + .155 * u + .002), .09 + .5 * u) for u in [j / 10 for j in range(11)]], .005, 'wood')
    sc_ = group([ball(0, 0, .0, .215, 'cream', (1, 1, .92)), ball(0, .0, .22, .165, 'pink'), ball(0, 0, .39, .05, 'red')] + [ball(math.cos(a) * .19, math.sin(a) * .19, -.07 - .02 * (k % 2), .055, 'cream') for k, a in enumerate([j * TAU / 9 for j in range(9)])], (0, 0, .68)); random.seed(6)
    sp = [box(math.cos(a) * math.cos(b) * .166, math.sin(a) * math.cos(b) * .166, .22 + math.sin(b) * .166, .035, .009, .009, random.choice(('teal', 'yellow', 'blue')), .003, (random.random() * 3, random.random() * 3, random.random() * 3)) for a, b in [(random.uniform(0, 6.28), random.uniform(.1, 1.2)) for _ in range(26)]]
    for q in sp: q.parent = sc_
    jet = group([ball(0, 0, 0, .05, 'paper', (3.1, 1, 1)), ball(.105, 0, .016, .028, 'blue', (1.3, .9, .7)), box(-.02, 0, -.01, .09, .36, .012, 'paper', .005), box(-.13, 0, .045, .05, .012, .09, 'pink', .004), box(-.135, 0, .085, .05, .14, .01, 'pink', .004)] + [cyl(-.08, s * .055, .025, .02, .08, 'steel', (0, R(90), 0), bevel=.004) for s in (-1, 1)], s=1.15)
    tr = [ball(0, 0, 0, .022, 'mist') for _ in range(16)]
    P = lambda u: Vector((math.cos(-TAU * u) * .56, math.sin(-TAU * u) * .42, .62 + .16 * math.sin(TAU * u + .6)))
    def go(t):
        p, q = P(t), P(t + .012); d = (q - p).normalized(); jet.location = p; yaw = math.atan2(d.y, d.x); jet.rotation_euler = (R(28), -math.asin(d.z), yaw)
        for k, b in enumerate(tr): u = (k + 1) / 17; b.location = P(t - .03 - .17 * u); b.scale = [.3 + 1.3 * u * (1 - u) * 2 + .1] * 3; b.scale = [v * (1 - u) ** .5 for v in b.scale]
        near = max(0, math.cos(TAU * (t - .72))) ** 4; sc_.rotation_euler = (R(4) * sin(t), R(5) * cos(t), 0); sc_.scale = (1 + .03 * near, 1 + .03 * near, 1 - .05 * near)
    return go

def finance():   # the scanner reads one company after another, and one gets a red flag
    box(0, 0, .02, 1.25, .56, .04, 'dark', .014); H = (.34, .52, .42, .62, .3); X = [-.46 + i * .23 for i in range(5)]
    for i, (x, h) in enumerate(zip(X, H)):
        box(x, .05, .04 + h / 2, .17, .17, h, ('teal', 'enamel', 'cream', 'enamel', 'teal')[i], .008); box(x, .05, .05 + h, .12, .12, .02, 'brass', .004)
        for r_ in range(int(h / .09) - 0):
            for s in (-1, 0, 1): box(x + s * .048, -.037, .1 + r_ * .085, .026, .006, .042, 'glow' if (r_ * 3 + s + i) % 4 else 'dark', .002)
    fl = group([cyl(0, 0, .13, .007, .26, 'steel'), ball(0, 0, .265, .014, 'brass')], (X[2], .05, .06 + H[2])); cloth = [box(.018 + k * .03, 0, .205, .031, .008, .1, 'red', .001) for k in range(6)]
    for q in cloth: q.parent = fl
    beam = group([box(0, 0, .0, .012, .5, .012, 'greenglow', .003), box(0, -.25, -.36, .012, .012, .74, 'greenglow', .003), box(0, .25, -.36, .012, .012, .74, 'greenglow', .003)], (0, 0, .78)); sheet = box(0, 0, -.36, .004, .5, .72, 'scan', 0); sheet.parent = beam
    def go(t):
        x = -.62 + 1.24 * (ease(seg(t, .0, .42)) - ease(seg(t, .58, 1))); beam.location.x = x
        f = hold(t, .22, .34, .86, .95, up=pop); fl.scale = (1, 1, max(.001, f)); fl.location.z = .06 + H[2]
        for k, q in enumerate(cloth): q.location.y = .012 * k * .5 * math.sin(TAU * 3 * t - k * .9); q.rotation_euler.z = R(14) * math.cos(TAU * 3 * t - k * .9) * (k / 6)
    return go

def experience():   # first job: the till at a money transfer desk
    box(0, .06, .13, .86, .62, .24, 'enamel', .02); cyl(0, .16, .28, .3, .8, 'enamel', (0, R(90), 0), v=64, bevel=.014); box(0, .28, .4, .8, .34, .3, 'enamel', .02); box(0, .06, .245, .88, .64, .014, 'brass', .005)
    box(0, .2, .66, .62, .16, .2, 'brass', .02); box(0, .115, .665, .53, .01, .13, 'dark', .004); num = text('$ 0.00', 0, .108, .665, .1, 'glow', ext=.001)
    keys = []
    for r_ in range(3):
        for c in range(5): a = R(28 + r_ * 17); keys.append(group([cyl(0, 0, 0, .036, .03, 'cream' if c < 4 else 'red', bevel=.008), cyl(0, 0, -.03, .012, .05, 'steel')], (-.26 + c * .13, .16 - math.cos(a) * .325, .28 + math.sin(a) * .325), (R(90) - a, 0, 0)))
    lev = group([cyl(0, 0, .13, .014, .26, 'brass'), ball(0, 0, .28, .04, 'wood')], (.46, .16, .3)); cyl(.44, .16, .3, .05, .05, 'brass', (0, R(90), 0), bevel=.006)
    dr = group([box(0, .02, 0, .78, .5, .15, 'wood', .008), box(0, -.245, .0, .8, .03, .17, 'enamel', .01), box(0, -.268, .0, .16, .02, .03, 'brass', .008), box(0, .0, .062, .7, .42, .04, 'dark', .003)] + [box(-.26 + k * .13, .06, .082, .1, .24, .02, 'okay', .003) for k in range(3)] + [cyl(.15 + .1 * (k % 2), -.05 + .13 * (k // 2), .09 + .012 * j, .036, .011, 'yellow', bevel=.002) for k in range(4) for j in range(3)], (0, .03, .115))
    coin = [cyl(0, 0, 0, .036, .011, 'yellow', bevel=.002) for _ in range(3)]
    def go(t):
        for k, q in enumerate(keys): i = k % 15; q.scale.z = 1; a = R(28 + (k // 5) * 17); p = sum(math.sin(math.pi * seg(t, s, s + .07)) for s, kk in ((.03, 6), (.1, 2), (.17, 8), (.25, 14)) if kk == k); d = .325 - .022 * p; q.location.y = .16 - math.cos(a) * d; q.location.z = .28 + math.sin(a) * d
        num.data.body = '$ 0.00' if t < .06 or t > .96 else '$ 4.00' if t < .13 else '$ 42.00' if t < .2 else '$ 420.00'
        lev.rotation_euler.x = R(48) * hold(t, .27, .34, .36, .5, down=pop); o = hold(t, .34, .48, .78, .94, up=pop); dr.location.y = .03 - .34 * o
        for k, c in enumerate(coin): u = seg(t, .42 + .03 * k, .72 + .03 * k); c.location = (-.02 + .16 * (k - 1) * u + .16 * u, -.28 - .05 * u, .2 + .42 * math.sin(math.pi * u) * (1 - .12 * k)); c.rotation_euler = (TAU * 2 * u, R(20 * k), 0); c.scale = [1 if 0 < u < 1 else .001] * 3
    return go

def writing():   # a page a day, on a typewriter
    box(0, .02, .1, .9, .7, .16, 'enamel', .03); box(0, .22, .25, .84, .28, .2, 'enamel', .03); box(0, -.36, .05, .82, .06, .05, 'enamel', .015); box(0, .075, .27, .4, .02, .08, 'cream', .006); text('ALEKS', 0, .062, .27, .058, 'ink', ext=.001)
    K = [group([cyl(0, 0, 0, .031, .02, 'cream', bevel=.006), ring(0, 0, .004, .031, .004, 'brass'), cyl(0, 0, -.04, .008, .07, 'steel')], (-.33 + c * .083 + r_ * .02, -.09 - r_ * .085, .235 - r_ * .032)) for r_ in range(3) for c in range(8)]
    sp = box(0, -.345, .125, .42, .045, .02, 'cream', .008); n0 = set(COL.objects)
    cyl(0, 0, 0, .06, .98, 'dark', (0, R(90), 0), bevel=.004); [cyl(s * .52, 0, 0, .05, .05, 'brass', (0, R(90), 0), bevel=.006) for s in (-1, 1)]; box(0, .05, -.05, .9, .05, .03, 'steel', .006); line([(-.5, 0, 0), (-.58, -.03, .06), (-.62, -.08, .08)], .011, 'steel'); ca = group([o for o in COL.objects if o not in n0], (0, .24, .41))
    page = box(0, .035, .0, .56, .006, .6, 'paper', .001); page.parent = ca; ln = [box(0, -.004, 0, 1, .003, .017, 'ink', 0) for _ in range(6)]; W_ = (.42, .38, .44, .3, .41, .36)
    for q in ln: q.parent = page
    arm = [cyl(0, 0, .09, .006, .18, 'steel') for _ in range(3)]; ar = [group([a], ((k - 1) * .05, .13, .3), (R(60), 0, 0)) for k, a in enumerate(arm)]; bell = ball(-.36, .3, .4, .05, 'brass', (1, 1, .7)); random.seed(12); seq = [random.randrange(24) for _ in range(14)]
    def go(t):
        n = 14; u = seg(t, 0, .74); i = min(n - 1, int(u * n)); f = u * n - int(u * n) if u < 1 else 1; ret = pop(seg(t, .78, .95)); prog = 1 if u >= 1 else (i + ease(min(1, f * 2))) / n
        for k, q in enumerate(K): q.location.z = .235 - (k // 8) * .032 - (.026 * max(0, 1 - f * 2.2) if (k == seq[i] and u < 1) else 0)
        ca.location.x = .2 - .4 * prog + .4 * ret; rise = ease(seg(t, .8, .92)); page.location.z = .2 + .047 * rise; hit = max(0, 1 - f * 2.5) if u < 1 else 0
        for k, a in enumerate(ar): a.rotation_euler.x = R(62 - 78 * (hit if i % 3 == k else 0))
        for k, q in enumerate(ln):
            z = -.17 + .047 * k; w = W_[(k - 1) % 6] if k else W_[5] * prog
            if k == 0: w = max(.001, .42 * prog)
            else: w = .42 if k == 1 else (.42, .36, .42, .3, .42)[(k - 1) % 5] if False else .42
            q.location = (-.21 + w / 2, -.004, z); q.scale.x = w; q.hide_render = (k == 5 and False)
        ln[5].scale.x = max(.001, .42 * (1 - rise)); ln[5].location.x = 0 - .21 * rise; bell.scale = [1 + .12 * abs(math.sin(TAU * 3 * seg(t, .74, .84))) * (t < .84)] * 3 if t > .74 else [1] * 3; bell.scale[2] *= .7
    return go

def certs():   # fifty-three of them: one more lands on the pile
    random.seed(9); tilt = [random.uniform(-7, 7) for _ in range(12)]; off = [(random.uniform(-.02, .02), random.uniform(-.02, .02)) for _ in range(12)]
    def sheet(): return [box(0, 0, 0, .86, .62, .014, 'paper', .003), box(0, 0, .0075, .8, .56, .002, 'okay', .001), box(0, 0, .0086, .775, .535, .002, 'paper', .001), box(0, .15, .011, .4, .035, .002, 'ink', 0), box(0, .06, .011, .54, .014, .002, 'ink', 0), box(0, .015, .011, .46, .014, .002, 'ink', 0), box(-.2, -.17, .011, .24, .01, .002, 'ink', 0), cyl(.24, -.14, .014, .065, .012, 'brass', bevel=.004, v=24), cyl(.24, -.14, .021, .045, .008, 'yellow', bevel=.002)] + [box(.24 + s * .026, -.225, .012, .036, .1, .004, 'red', .002, (0, 0, R(s * 12))) for s in (-1, 1)]
    S = [group(sheet(), (off[k][0], off[k][1], .02 + k * .016), (0, 0, R(tilt[k]))) for k in range(6)]
    n0 = set(COL.objects); [box(s * .055, 0, .27, .085, .012, .44, c, .003, (0, R(s * -7), 0)) for s, c in ((-1, 'red'), (1, 'blue'))]; ring(0, 0, .055, .035, .008, 'brass', (R(90), 0, 0)); cyl(0, 0, -.1, .165, .035, 'brass', (R(90), 0, 0), bevel=.01, v=64); ring(0, -.018, -.1, .135, .008, 'yellow', (R(90), 0, 0)); text('53', 0, -.02, -.1, .15, 'dark', ext=.004)
    me = group([o for o in COL.objects if o not in n0]); piv_ = group([me], (.62, .12, 1.0)); [setattr(o, 'location', o.location + Vector((0, 0, -.5))) for o in me.children]; line([(.62, .3, 0), (.62, .3, .9), (.62, .27, .99), (.62, .12, 1.02)], .014, 'steel'); cyl(.62, .3, .015, .13, .03, 'wood', bevel=.008)
    def go(t):
        u = seg(t, .08, .4); fall = u * u; top = S[5]; z0 = .02 + 5 * .016; flut = math.sin(TAU * 1.25 * u) * (1 - u)
        s_ = seg(t, .4, .5); squash = math.sin(math.pi * s_)
        out = ease(seg(t, .72, .98))   # the pile sinks by one sheet, so the next can land
        for k, q in enumerate(S[:5]): q.location.z = .02 + k * .016 - .006 * squash * (k / 5)
        top.location = (off[5][0] + .16 * flut, off[5][1] + .1 * flut, z0 + .95 * (1 - fall) - .008 * squash); top.rotation_euler = (R(16) * flut, R(-20) * flut, R(tilt[5]) + R(30) * (1 - u)); k = pop(seg(t, .0, .14)) * (1 - out); top.scale = [max(.001, k)] * 3
        piv_.rotation_euler.y = R(11) * sin(t) + R(3) * math.sin(TAU * 3 * t) * max(0, 1 - abs(t - .5) * 5); piv_.rotation_euler.z = R(16) * sin(t + .1)
    return go

def recs():   # a letter someone was glad to write
    e = [box(0, 0, 0, .95, .03, .62, 'cream', .012)]; W = group(e, (0, 0, .36), (R(-10), 0, R(-8)))
    def tri(p, m, y, th=.012):
        me = bpy.data.meshes.new('t'); v = [(a, y, b) for a, b in p] + [(a, y + th, b) for a, b in p]; me.from_pydata(v, [], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]); me.materials.append(MATS[m]); o = bpy.data.objects.new('t', me); COL.objects.link(o); return o
    front = [tri(((-.475, -.31), (-.475, .31), (.02, -.01)), 'paper', -.052), tri(((.475, .31), (.475, -.31), (-.02, -.01)), 'paper', -.052), tri(((-.475, -.31), (0, .04), (.475, -.31)), 'cream', -.066)]
    letter = [box(0, .0, 0, .84, .008, .54, 'paper', .002), box(-.17, -.006, .19, .4, .003, .022, 'ink', 0)] + [box(-.02 - .04 * (k % 2), -.006, .11 - k * .055, .68 - .08 * (k % 2), .003, .012, 'ink', 0) for k in range(4)] + [line([(-.02 + .03 * j, -.008, -.17 + .022 * math.sin(j * 1.9)) for j in range(11)], .005, 'blue')]
    L = group(letter, (0, -.03, 0)); L.parent = W; [setattr(o, 'parent', W) for o in front]
    fp = tri(((-.475, 0), (.475, 0), (0, -.36)), 'cream', -.006, .01); F = group([fp], (0, -.068, .31)); F.parent = W; seal = group([cyl(0, 0, 0, .075, .022, 'burgundy', (R(90), 0, 0), bevel=.008), text('A', 0, -.013, 0, .085, 'brass', ext=.003)], (0, -.02, -.31)); seal.parent = F
    def star():
        me = bpy.data.meshes.new('s'); q = [(math.sin(k * TAU / 10) * (.062 if k % 2 == 0 else .027), math.cos(k * TAU / 10) * (.062 if k % 2 == 0 else .027)) for k in range(10)]
        me.from_pydata([(a, 0, b) for a, b in q] + [(0, -.02, 0), (0, .02, 0)], [], [(k, (k + 1) % 10, 10) for k in range(10)] + [((k + 1) % 10, k, 11) for k in range(10)]); me.materials.append(MATS['yellow']); o = bpy.data.objects.new('s', me); COL.objects.link(o); return o
    ht = [group([star()]) for _ in range(5)]
    def go(t):
        o = hold(t, .06, .24, .84, .98); l = hold(t, .22, .46, .68, .86, up=pop); F.rotation_euler.x = -R(190) * o; F.location.y = -.068 + .066 * o; L.location.z = .42 * l; L.location.y = -.03; W.rotation_euler.x = R(-10) + R(2.5) * math.sin(TAU * 2 * t) * (t > .46) * (t < .7); W.location.z = .36 + .02 * sin(t)
        for k, h in enumerate(ht): u = pop(seg(t, .4 + .05 * k, .52 + .05 * k)) - ease(seg(t, .78, .9)); h.location = (-.3 + .15 * k, -.13, 1.13 - .035 * abs(k - 2) + .012 * math.sin(TAU * t + k)); h.scale = [max(.001, u)] * 3; h.rotation_euler = (0, R(-150) * (1 - u), R(14) * math.sin(TAU * t + k))
    return go

PAGES = dict(cases=cases, coding=coding, client=client, finance=finance, experience=experience, writing=writing, certs=certs, recs=recs)
AIM = dict(cases=(0, -.02, .12, 1.5), coding=(0, 0, .52, 1.42), client=(0, 0, .56, 1.5), finance=(0, 0, .4, 1.5), experience=(0, -.1, .34, 1.42), writing=(0, 0, .42, 1.42), certs=(.1, 0, .5, 1.62), recs=(0, 0, .58, 1.42))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M()
mat('okay', '#9fe0b4', .5); mat('pink', '#e58fa0', .55, bump=.25, scale=40)
for n, c, st, mix in (('mist', '#ffffff', .75, .45), ('scan', '#7dffb0', .9, .12)):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader')
    e.inputs[0].default_value = hexc(c); e.inputs[1].default_value = st; x.inputs[0].default_value = mix; nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); MATS[n] = m
FONT = next((bpy.data.fonts.load(f) for f in ('C:/Windows/Fonts/georgia.ttf', 'C:/Windows/Fonts/times.ttf') if os.path.exists(f)), None)
base = bpy.data.collections.new('base'); sc.collection.children.link(base); COL = base
bpy.ops.mesh.primitive_plane_add(size=9); fl_ = add(bpy.context.object, 'paper'); fl_.is_shadow_catcher = True
def area(loc, size, energy, col, name):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = col; o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = (Vector((0, 0, .3)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); base.objects.link(o)
area((-1.5, -1.9, 4.8), 1.5, 170, (1, .97, .92), 'key'); area((3.4, -2.2, 1.8), 2.4, 55, (.82, .93, 1), 'fill'); area((.6, 3.2, 3), 1.6, 90, (.8, 1, .9), 'rim')
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .85, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); base.objects.link(co); sc.camera = co; cam.lens = 85
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = WPX; r.resolution_y = round(WPX * .8); r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.use_persistent_data = True
sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .05
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'; sc.cycles.denoiser = 'OPTIX'
except Exception as ex: print('CPU', ex)
for name, make in PAGES.items():
    if ONLY and name not in ONLY: continue
    COL = bpy.data.collections.new(name); sc.collection.children.link(COL); go = make(); x, y, z, wd = AIM[name]
    d = Vector((.42, -1, .5)).normalized() if name != 'cases' else Vector((.2, -.8, 1)).normalized(); dist = wd * 85 / 36 * 1.3; co.location = Vector((x, y, z)) + d * dist; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    for k in ([int(v) for v in os.environ['PAGE_FRAMES'].split(',')] if os.environ.get('PAGE_FRAMES') else range(N)):
        go(k / N); bpy.context.view_layer.update(); r.filepath = os.path.join(OUT, name, f'{k:02d}.png'); bpy.ops.render.render(write_still=True)
    for o in list(COL.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc.collection.children.unlink(COL); print('DONE', name, flush=True)
