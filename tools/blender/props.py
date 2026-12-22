# props.py -- builds the Curb Appeal residential props (metres, Z up, front -Y, pivot at base centre), one FBX each.
# Shares its mesh helpers with Industrial Campus (base.py). Version 1.1: surfaces use the game's own Prop_0 atlas textures
# (wood, pavers, pool water, hedge leaves, soil) and plants are alpha "cards" cut from the atlas's flower and leaf sprites,
# the way the vanilla props are made, so the props match the game's look instead of flat colours.
# Run: Blender -b --factory-startup -P props.py -- OUTDIR PROP_0_ALBEDO.png
import os, math
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py')).read())
PAL.update({'leaf': (0.20, 0.34, 0.12), 'hedge': (0.11, 0.24, 0.09), 'lawn': (0.30, 0.42, 0.16), 'water': (0.18, 0.52, 0.66),
            'pink': (0.80, 0.36, 0.52), 'terracotta': (0.62, 0.30, 0.17), 'cream': (0.86, 0.81, 0.70), 'stone': (0.70, 0.67, 0.61),
            'mulch': (0.24, 0.15, 0.09), 'brick': (0.48, 0.22, 0.14), 'canvas': (0.90, 0.88, 0.82), 'soil': (0.20, 0.14, 0.09),
            'gravel': (0.55, 0.52, 0.47), 'flame': (0.95, 0.55, 0.10), 'sky': (0.40, 0.62, 0.80), 'iron': (0.16, 0.17, 0.18), 'roof': (0.55, 0.25, 0.15)})
# atlas sprites (pixel boxes in the 8192 px Prop_0 atlas, alpha-cut) and tileable surfaces
REG.update({'pinkfl': (6148, 7184, 6400, 7384, 0), 'roses': (6404, 7180, 6656, 7396, 0), 'bluefl': (6156, 7412, 6364, 7676, 0),
            'whitefl': (6380, 7420, 6656, 7680, 0), 'yellowfl': (6440, 7676, 6652, 8012, 0), 'reeds': (6656, 7680, 7172, 8180, 0),
            'grass': (6156, 7804, 6544, 8180, 0), 'leafy1': (7700, 7180, 8180, 7632, 0), 'leafy2': (7188, 7680, 7680, 8180, 0),
            'vine': (7224, 7168, 7648, 7628, 0), 'peony': (7776, 7692, 7928, 7832, 0), 'purple': (7764, 7860, 7916, 8000, 0),
            'orange': (7764, 8040, 7920, 8180, 0), 'picket': (1024, 7172, 2048, 8190, 0),
            'soil': (164, 6884, 436, 7056, 0), 'hedge': (4108, 7180, 6132, 8180, 0), 'water': (5132, 6156, 6132, 7156, 0),
            'pavers': (3084, 5132, 4084, 6132, 0), 'planks': (2078, 18, 3052, 1002, 0), 'tiles': (5132, 12, 6132, 1012, 0)})
# flat colour -> atlas texture, with the metres one copy of the texture covers
TEXMAP = {'wood': ('planks', 1.6), 'stone': ('pavers', 2.2), 'water': ('water', 3.0), 'hedge': ('hedge', 1.4), 'leaf': ('hedge', 1.4),
          'mulch': ('soil', 0.9), 'soil': ('soil', 0.9), 'roof': ('tiles', 2.5)}
FLOWERS = ('pinkfl', 'roses', 'bluefl', 'whitefl', 'yellowfl', 'peony', 'purple', 'orange')
GREENS = ('leafy1', 'leafy2')
BLOOMS = ('peony', 'purple', 'orange')

def POST(s):   # box-project textured colours onto their atlas region (called by M.save)
    bm = s.bm; uvl = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap'); bm.normal_update(); rnd = random.Random(len(bm.faces))
    for f in bm.faces:
        c = s.mats[f.material_index]
        if c not in TEXMAP: continue
        reg, size = TEXMAP[c]; n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        pr = [(v.co.x, v.co.y) if ax == 2 else (v.co.y, v.co.z) if ax == 0 else (v.co.x, v.co.z) for v in f.verts]
        mu, mv = min(p[0] for p in pr), min(p[1] for p in pr); su, sv = max(p[0] for p in pr) - mu, max(p[1] for p in pr) - mv; span = max(su, sv, 1e-4)
        k = 1 / size if span <= size else 1 / span; ou, ov = rnd.random() * (1 - su * k), rnd.random() * (1 - sv * k)
        for l, p in zip(f.loops, pr): l[uvl].uv = reg_uv(reg, ou + (p[0] - mu) * k, ov + (p[1] - mv) * k)
        f.material_index = s.mi('tex')

def card(m, reg, p0, ex, ey, flip=False):
    # double-sided alpha quad: bottom edge centred on p0, half-width vector ex, full-height vector ey
    bm = m.bm; uvl = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap'); cl = bm.faces.layers.int.get('card') or bm.faces.layers.int.new('card')
    p0, ex, ey = Vector(p0), Vector(ex), Vector(ey); nrm = ex.cross(ey).normalized() * 0.003; ti = m.mi('tex')
    cs = [p0 - ex, p0 + ex, p0 + ex + ey, p0 - ex + ey]; st = [(0, 0), (1, 0), (1, 1), (0, 1)]
    if flip: st = [(a, 1 - b) for a, b in st]
    for side in (1, -1):
        vs = [bm.verts.new(c + nrm * side) for c in cs]; idx = [0, 1, 2, 3] if side == 1 else [3, 2, 1, 0]
        f = bm.faces.new([vs[i] for i in idx]); f.material_index = ti; f[cl] = 1
        for l, i in zip(f.loops, idx): l[uvl].uv = reg_uv(reg, *st[i])
def clump(m, reg, x, y, z, size, n=3, tilt=40, rot=0.0, flip=False):
    # n cards leaning outward around (x, y): reads as a plant from the city camera above and from the side
    t = math.radians(tilt)
    for k in range(n):
        a = rot + 2 * math.pi * k / n; d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0))
        card(m, reg, (x - d.x * size * 0.15, y - d.y * size * 0.15, z), side * size / 2, d * size * math.cos(t) + Vector((0, 0, size * math.sin(t))), flip)
def tuft(m, reg, x, y, z, w, h, n=2, rot=0.0, flip=False):
    # upright crossed cards (grasses, tall plants)
    for k in range(n):
        a = rot + math.pi * k / n; card(m, reg, (x, y, z), (math.cos(a) * w / 2, math.sin(a) * w / 2, 0), (0, 0, h), flip)
def plants(m, x, y, w, d, z=0.0, seed=0, n=10, regs=FLOWERS, green=True, size=(0.32, 0.5)):
    # a planted bed: leafy ground cover with flower clumps over it
    rnd = random.Random(seed)
    if green:
        for k in range(max(2, n // 2)):
            clump(m, rnd.choice(GREENS), x + (rnd.random() - 0.5) * w, y + (rnd.random() - 0.5) * d, z, size[1] * 1.1, 3, 22, rnd.random() * 6)
    for k in range(n):
        s_ = size[0] + rnd.random() * (size[1] - size[0]); reg = regs[k % len(regs)] if len(regs) < 4 else rnd.choice(regs)
        if reg in BLOOMS: s_ *= 0.45   # one big bloom per sprite: keep it flower-sized
        clump(m, reg, x + (rnd.random() - 0.5) * w, y + (rnd.random() - 0.5) * d, z + 0.03, s_, 3, 35 + rnd.random() * 20, rnd.random() * 6)

def sph(m, c, ctr, r, zs=1.0, sub=1):
    res = bmesh.ops.create_icosphere(m.bm, subdivisions=sub, radius=r); vs = res['verts']
    bmesh.ops.transform(m.bm, matrix=Matrix.Translation(Vector(ctr)) @ Matrix.Diagonal((1, 1, zs, 1)), verts=vs); i = m.mi(c)
    for f in {f for v in vs for f in v.link_faces}: f.material_index = i
def bush(m, x, y, r, c='leaf', z=0.0, seed=0):
    # hedge-textured mound with leaf sprites over it, so the outline is leafy, not a faceted ball
    sph(m, c, (x, y, z + r * 0.75), r, 0.8, 2); rnd = random.Random(seed + int(x * 100) + int(y * 37))
    for k in range(3):
        a = rnd.random() * 6.28; clump(m, rnd.choice(GREENS), x + math.cos(a) * r * 0.3, y + math.sin(a) * r * 0.3, z + r * 0.9, r * 1.5, 3, 25, rnd.random() * 6)
def flowers(m, x, y, w, d, z=0.0, seed=0, n=10, cols=FLOWERS): plants(m, x, y, w, d, z, seed, n, cols)
def bed(m, x, y, w, d, edge='stone'):
    m.box(edge, (x, y, 0.06), (w, d, 0.12)); m.box('mulch', (x, y, 0.08), (w - 0.16, d - 0.16, 0.13))
def pot(m, x, y, r=0.3, h=0.55, plant='leaf', c='terracotta', seed=0):
    m.cyl(c, (x, y, h / 2), r, h, 'Z', 14); m.cyl('soil', (x, y, h - 0.02), r * 0.85, 0.04, 'Z', 14)
    if plant == 'pink' or plant in FLOWERS: plants(m, x, y, r, r, h, seed, 4, (plant,) if plant in FLOWERS else ('pinkfl', 'peony'), True, (0.25, 0.35))
    elif plant == 'grass': tuft(m, 'grass', x, y, h, r * 2.4, r * 3.2, 3, seed)
    else: bush(m, x, y, r * 1.05, plant, h - 0.12, seed)
def chair(m, x, y, rz, c='white', h=0.45, back=0.5, seat=0.46, leg=0.035):
    R = Matrix.Rotation(rz, 4, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, 0)); return (x + v.x, y + v.y, dz)
    hs = seat / 2 - 0.03
    m.box(c, P(0, 0, h), (seat, seat, 0.04), rz); m.box(c, P(0, hs + 0.01, h + back / 2), (seat, 0.03, back), rz)
    for dx in (-hs, hs):
        for dy in (-hs, hs): m.box(c, P(dx, dy, h / 2), (leg, leg, h), rz)
def rocker(m, x, y, rz, c='wood'):
    # rocking chair: slatted seat and tall back on two curved runners
    R = Matrix.Rotation(rz, 4, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, 0)); return (x + v.x, y + v.y, dz)
    for dx in (-0.25, 0.25):
        for k in range(6):   # runner: arc of 6 segments
            a0, a1 = math.radians(-40 + k * 13.3), math.radians(-40 + (k + 1) * 13.3); Rr = 1.1
            y0, z0 = Rr * math.sin(a0), Rr - Rr * math.cos(a0); y1, z1 = Rr * math.sin(a1), Rr - Rr * math.cos(a1)
            m.box(c, P(dx, (y0 + y1) / 2, (z0 + z1) / 2 + 0.03), (0.04, math.hypot(y1 - y0, z1 - z0) + 0.01, 0.05), rz, math.atan2(z1 - z0, y1 - y0))
        for dy in (-0.22, 0.2): m.box(c, P(dx, dy, 0.28), (0.04, 0.04, 0.44), rz)
        m.box(c, P(dx, -0.02, 0.62), (0.05, 0.5, 0.04), rz)                     # arm
    for k in range(5): m.box(c, P(0, -0.22 + k * 0.1, 0.46), (0.54, 0.07, 0.03), rz)  # seat slats
    for k in range(5): m.box(c, P(-0.2 + k * 0.1, 0.27, 0.85), (0.06, 0.03, 0.75), rz, math.radians(-12))  # back spindles
    m.box(c, P(0, 0.33, 1.22), (0.56, 0.05, 0.08), rz, math.radians(-12))
def adirondack(m, x, y, rz, c):
    R = Matrix.Rotation(rz, 4, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, 0)); return (x + v.x, y + v.y, dz)
    m.box(c, P(0, 0, 0.35), (0.7, 0.75, 0.06), rz, math.radians(-8)); m.box(c, P(0, 0.42, 0.7), (0.7, 0.08, 0.8), rz, math.radians(20))
    for dx in (-0.38, 0.38): m.box(c, P(dx, -0.05, 0.58), (0.12, 0.85, 0.04), rz); m.box(c, P(dx, -0.35, 0.29), (0.06, 0.06, 0.58), rz)
def lounger(m, x, y, rz, c='white', pad='cream'):
    R = Matrix.Rotation(rz, 4, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, 0)); return (x + v.x, y + v.y, dz)
    m.box(c, P(0, 0, 0.3), (0.7, 1.95, 0.06), rz); m.box(pad, P(0, -0.15, 0.36), (0.64, 1.4, 0.07), rz)
    m.box(c, P(0, 0.75, 0.6), (0.7, 0.6, 0.06), rz, math.radians(45)); m.box(pad, P(0, 0.72, 0.64), (0.62, 0.5, 0.06), rz, math.radians(45))
    for dx in (-0.3, 0.3):
        for dy in (-0.85, 0.85): m.box(c, P(dx, dy, 0.15), (0.05, 0.05, 0.3), rz)
def umbrella(m, x, y, c='canvas', r=1.3, h=2.4):
    m.cyl('dark', (x, y, h / 2), 0.03, h, 'Z', 6); m.cyl('dark', (x, y, 0.05), 0.25, 0.1, 'Z', 10)
    res = bmesh.ops.create_cone(m.bm, cap_ends=True, segments=8, radius1=r, radius2=0.05, depth=0.45); vs = res['verts']
    bmesh.ops.translate(m.bm, vec=Vector((x, y, h - 0.1)), verts=vs); i = m.mi(c)
    for f in {f for v in vs for f in v.link_faces}: f.material_index = i
def table(m, x, y, w, d, c='wood', h=0.75, legs='dark'):
    m.box(c, (x, y, h), (w, d, 0.05))
    for sx in (-1, 1):
        for sy in (-1, 1): m.box(legs, (x + sx * (w / 2 - 0.08), y + sy * (d / 2 - 0.08), h / 2), (0.05, 0.05, h))
def grill(m, x, y, rz=0.0):
    m.box('dark', (x, y, 0.45), (1.1, 0.55, 0.9), rz); m.box('steel', (x, y, 1.0), (1.0, 0.5, 0.2), rz); m.box('steel', (x, y + 0.2, 1.2), (1.0, 0.1, 0.35), rz)
def pavers(m, w, d, c='stone', z=0.0): m.box(c, (0, 0, z + 0.04), (w, d, 0.08))
def fence(m, x0, y0, x1, y1, c='white', h=1.0, gap=0.16):
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / gap)); rz = math.atan2(y1 - y0, x1 - x0)
    for k in range(n + 1):
        t = k / n; m.box(c, (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h / 2), (0.08, 0.025, h), rz)
    for z in (0.3, h - 0.2): m.box(c, ((x0 + x1) / 2, (y0 + y1) / 2, z), (math.hypot(x1 - x0, y1 - y0), 0.04, 0.08), rz)
def picket(m, x0, x1, y, h=1.0):
    # the atlas's weathered picket fence, alpha-cut, in 1.2 m panels with posts
    n = max(1, round((x1 - x0) / 1.2)); w = (x1 - x0) / n
    for k in range(n):
        cx = x0 + w * (k + 0.5); card(m, 'picket', (cx, y, 0), (w / 2, 0, 0), (0, 0, h))
    for k in range(n + 1): m.box('wood', (x0 + w * k, y, h * 0.5), (0.09, 0.09, h * 1.02))

# ================= houses (houseOnly): front and back yards =================
m = M(); bed(m, 0, 0, 3.6, 1.2)
for x in (-1.3, 0, 1.3): bush(m, x, 0.25, 0.36, 'hedge', 0.1, 11)
plants(m, 0, -0.28, 3.2, 0.45, 0.13, 1, 14); m.save('Front flower bed')

m = M(); bed(m, 0, 0.2, 1.4, 1.4); plants(m, 0, 0.25, 1.1, 1.0, 0.13, 2, 9)
m.box('white', (0, -0.45, 0.6), (0.1, 0.1, 1.2)); m.box('white', (0, -0.45, 1.15), (0.24, 0.55, 0.06))
m.box('iron', (0, -0.45, 1.27), (0.2, 0.46, 0.18)); m.cyl('iron', (0, -0.45, 1.36), 0.1, 0.46, 'Y', 12); m.box('red', (0.11, -0.33, 1.42), (0.02, 0.04, 0.2))
m.save('Mailbox garden')

m = M(); m.box('iron', (0, 0, 0.1), (0.36, 0.36, 0.2)); m.cyl('iron', (0, 0, 1.3), 0.045, 2.4, 'Z', 10)
m.box('iron', (0, 0, 2.55), (0.3, 0.3, 0.05)); m.box('cream', (0, 0, 2.75), (0.24, 0.24, 0.34)); m.box('iron', (0, 0, 2.96), (0.34, 0.34, 0.06))
for k, x in enumerate((-0.7, 0.7)): pot(m, x, 0, 0.28, 0.5, 'hedge', 'terracotta', k)
plants(m, 0, -0.42, 1.6, 0.3, 0, 3, 6); m.save('Lamp post and planters')

m = M(); m.box('wood', (0, 0, 0.02), (2.4, 1.3, 0.04))
rocker(m, -0.6, 0.0, 0.25); rocker(m, 0.6, 0.0, -0.25)
m.cyl('wood', (0, -0.1, 0.25), 0.2, 0.04, 'Z', 14); m.cyl('wood', (0, -0.1, 0.12), 0.03, 0.24, 'Z', 8)
pot(m, 1.25, 0.35, 0.24, 0.45, 'pinkfl', 'terracotta', 4); pot(m, -1.25, 0.35, 0.24, 0.45, 'grass', 'terracotta', 5)
m.save('Porch rockers')

m = M(); m.box('stone', (0, 0, 0.02), (4.6, 2.8, 0.04)); rnd = random.Random(7)
for k, x in enumerate((-1.3, 0, 1.3)):
    m.box('wood', (x, 0, 0.22), (1.1, 2.4, 0.4)); m.box('soil', (x, 0, 0.4), (0.95, 2.25, 0.06))
    for j in range(5):
        y = -0.9 + j * 0.45
        if k == 1 and j % 2 == 0: tuft(m, 'vine', x, y, 0.42, 0.55, 0.85, 2, rnd.random() * 3, flip=True)   # staked tomatoes
        elif k == 2: tuft(m, 'grass', x, y, 0.42, 0.7, 0.35, 2, rnd.random() * 3)                           # onions, herbs
        else: clump(m, rnd.choice(GREENS), x, y, 0.42, 0.5, 3, 25, rnd.random() * 6)                          # lettuce, greens
m.cyl('teal', (2.0, 1.0, 0.3), 0.25, 0.6, 'Z', 12); m.save('Raised vegetable beds')

def fire(m, x, y, z, h, cols, seed=1):   # tongues of flame: bent, tapering, the inner ones brighter
    r = random.Random(seed)
    for k in range(7):
        a = 6.283 * k / 6; c = cols[0] if k < 6 else cols[1]; d = h * .2 if k < 6 else 0; hh = h * (r.uniform(.5, .8) if k < 6 else 1); w = h * (.13 if k < 6 else .19); cx, cy = x + d * math.cos(a), y + d * math.sin(a); sw = r.uniform(-.12, .12) * h; prev = None
        for j in range(8):
            t = j / 7; q = w * (math.sin(math.pi * min(1, t * .95 + .16)) ** 1.1) * (1 - .55 * t) + .002; ox = sw * t * t - d * .5 * t * math.cos(a); oy = sw * t - d * .5 * t * math.sin(a)
            ring = [m.bm.verts.new((cx + ox + q * math.cos(6.283 * i / 9), cy + oy + q * math.sin(6.283 * i / 9), z + hh * t)) for i in range(9)]
            if prev:
                for i in range(9): f = m.bm.faces.new([prev[i], prev[(i + 1) % 9], ring[(i + 1) % 9], ring[i]]); f.material_index = m.mi(c); f.smooth = True
            prev = ring
m = M(); m.cyl('stone', (0, 0, 0.02), 2.3, 0.04, 'Z', 48)
for k in range(10):
    a = 2 * math.pi * k / 10; m.box('stone', (0.55 * math.cos(a), 0.55 * math.sin(a), 0.2), (0.32, 0.22, 0.4), a)
m.cyl('soil', (0, 0, 0.2), 0.45, 0.3, 'Z', 12); fire(m, 0, 0, 0.33, 0.62, ('flame', 'yellow'))
for k, c in enumerate(('red', 'teal', 'white', 'yellow')):
    a = math.pi / 4 + k * math.pi / 2; adirondack(m, 1.55 * math.cos(a), 1.55 * math.sin(a), a - math.pi / 2, c)
m.save('Fire pit circle')

m = M(); pavers(m, 5.2, 4.2)
for (x, y) in [(-2.3, -1.8), (2.3, -1.8), (-2.3, 1.8), (2.3, 1.8)]: m.box('wood', (x, y, 1.35), (0.16, 0.16, 2.7))
for y in (-1.8, 1.8): m.box('wood', (0, y, 2.75), (5.0, 0.12, 0.22))
for k in range(13): m.box('wood', (-2.4 + k * 0.4, 0, 2.92), (0.06, 4.0, 0.12))
table(m, -0.3, 0, 1.8, 0.95, 'wood')
for x in (-0.9, -0.3, 0.3):
    chair(m, x, -0.8, math.pi, 'dark'); chair(m, x, 0.8, 0, 'dark')
grill(m, 1.7, 1.2); pot(m, 2.3, -1.4, 0.3, 0.6, 'leaf', 'terracotta', 1); pot(m, -2.3, 1.4, 0.3, 0.6, 'pink', 'terracotta', 2)
for (x, y) in [(-2.3, -1.8), (2.3, 1.8)]: tuft(m, 'vine', x + 0.12, y, 1.2, 0.6, 1.5, 2, 0.4)   # climbing vine on two posts
m.save('Patio pergola')

m = M(); m.cyl('stone', (0, 0, 0.25), 1.4, 0.5, 'Z', 24); m.cyl('water', (0, 0, 0.5), 1.25, 0.02, 'Z', 24)
m.cyl('stone', (0, 0, 0.9), 0.18, 1.0, 'Z', 12); m.cyl('stone', (0, 0, 1.4), 0.75, 0.12, 'Z', 16); m.cyl('water', (0, 0, 1.47), 0.65, 0.02, 'Z', 16)
m.cyl('stone', (0, 0, 1.75), 0.12, 0.6, 'Z', 10); m.cyl('stone', (0, 0, 2.05), 0.4, 0.1, 'Z', 12); sph(m, 'stone', (0, 0, 2.25), 0.14)
for k in range(10):
    a = 2 * math.pi * k / 10; bush(m, 1.95 * math.cos(a), 1.95 * math.sin(a), 0.34, 'hedge', 0, k)
plants(m, 0, -2.5, 2.0, 0.4, 0, 4, 7); m.save('Garden fountain')

m = M(); R8 = 2.0
m.cyl('wood', (0, 0, 0.15), R8, 0.3, 'Z', 8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8; x, y = R8 * 0.92 * math.cos(a), R8 * 0.92 * math.sin(a); m.box('white', (x, y, 1.55), (0.14, 0.14, 2.5))
    if k != 6: m.box('white', (x * 0.98, y * 0.98, 0.75), (0.1, 1.45, 0.06), a); m.box('white', (x * 0.98, y * 0.98, 1.05), (0.1, 1.45, 0.08), a)
res = bmesh.ops.create_cone(m.bm, cap_ends=True, segments=8, radius1=R8 * 1.15, radius2=0.12, depth=1.3); vs = res['verts']
bmesh.ops.transform(m.bm, matrix=Matrix.Translation(Vector((0, 0, 2.8 + 0.65))) @ Matrix.Rotation(math.pi / 8, 4, 'Z'), verts=vs); i = m.mi('roof')
for f in {f for v in vs for f in v.link_faces}: f.material_index = i
m.cyl('white', (0, 0, 4.25), 0.1, 0.4, 'Z', 8); m.cyl('white', (0, 0, 2.82), R8 * 0.9, 0.1, 'Z', 8)
table(m, 0, 0, 0.9, 0.9, 'white', 0.72, 'white')
for k in (1, 3, 5): a = 2 * math.pi * k / 8; plants(m, 2.3 * math.cos(a), 2.3 * math.sin(a), 0.5, 0.5, 0, 40 + k, 3)
m.save('Gazebo')

m = M(); m.box('stone', (0, 0, 0.04), (9.6, 6.4, 0.08)); m.box('stone', (0, 0, 0.16), (8.6, 4.6, 0.16)); m.box('water', (0, 0, 0.245), (8.0, 4.0, 0.02))
m.box('steel', (3.6, -2.05, 0.6), (0.05, 0.05, 0.9)); m.box('steel', (3.2, -2.05, 0.6), (0.05, 0.05, 0.9))
for x in (-2.0, -0.6, 0.8): lounger(m, x, -2.75, math.pi / 2)
umbrella(m, 2.4, -2.75, 'canvas'); pot(m, -4.4, 2.8, 0.35, 0.7, 'hedge', 'terracotta', 1); pot(m, 4.4, 2.8, 0.35, 0.7, 'hedge', 'terracotta', 2)
m.save('Backyard pool')

m = M(); m.box('wood', (0, 0, 0.15), (3.6, 3.0, 0.3)); m.box('stone', (0.4, 0.2, 0.75), (2.2, 2.2, 0.9)); m.box('water', (0.4, 0.2, 1.215), (1.9, 1.9, 0.02))
m.box('wood', (-1.15, 0.2, 0.45), (0.5, 1.2, 0.3)); pot(m, -1.4, -1.1, 0.28, 0.5, 'leaf', 'terracotta', 3); m.box('dark', (0.4, 1.45, 0.75), (2.2, 0.15, 0.9))
m.save('Hot tub deck')

m = M()
for x in (-0.7, 0.7):
    m.box('white', (x, 0, 0.3), (0.6, 0.6, 0.6)); m.box('soil', (x, 0, 0.61), (0.5, 0.5, 0.02)); m.cyl('wood', (x, 0, 0.9), 0.04, 0.6, 'Z', 6)
    sph(m, 'hedge', (x, 0, 1.45), 0.42, 1.0, 2); sph(m, 'hedge', (x, 0, 0.62 + 0.14), 0.2, 0.9, 2)
m.save('Topiary pair')

m = M(); bed(m, 0, 0, 1.6, 1.6); plants(m, 0, 0, 1.3, 1.3, 0.13, 5, 10, ('roses', 'whitefl', 'bluefl'))
m.cyl('steel', (0, 0, 3.2), 0.05, 6.4, 'Z', 8); sph(m, 'yellow', (0, 0, 6.45), 0.08)
for k in range(7): m.box('red' if k % 2 == 0 else 'white', (0.85, 0, 6.15 - k * 0.14), (1.5, 0.02, 0.14))
m.box('navy', (0.38, -0.005, 5.95), (0.62, 0.03, 0.5)); m.save('Flagpole garden')

m = M(); m.box('mulch', (0, 0.5, 0.04), (4.0, 0.9, 0.08)); picket(m, -2.0, 2.0, 0, 1.0)
for k in range(5): bush(m, -1.6 + k * 0.8, 0.5, 0.4, 'hedge', 0.05, k)
for k in range(9): clump(m, 'roses', -1.8 + k * 0.45, 0.4 + (k % 2) * 0.2, 0.5 + (k % 3) * 0.08, 0.45, 3, 45, k)
m.save('Picket fence roses')

# ================= apartments: courtyards =================
m = M(); pavers(m, 6.0, 5.0)
m.box('stone', (0, 0, 0.3), (1.6, 0.8, 0.5)); m.box('gravel', (0, 0, 0.56), (1.3, 0.5, 0.03)); m.box('flame', (0, 0, 0.62), (1.1, 0.12, 0.1))
for sgn in (-1, 1):
    m.box('dark', (0, sgn * 1.5, 0.22), (2.6, 0.85, 0.36)); m.box('cream', (0, sgn * 1.5, 0.45), (2.5, 0.8, 0.14)); m.box('cream', (0, sgn * 1.85, 0.7), (2.5, 0.16, 0.45))
for (x, y) in [(-2.7, -2.2), (2.7, -2.2), (-2.7, 2.2), (2.7, 2.2)]:
    m.cyl('dark', (x, y, 1.5), 0.04, 3.0, 'Z', 6)
for (x0, y0, x1, y1) in [(-2.7, -2.2, 2.7, -2.2), (-2.7, 2.2, 2.7, 2.2), (-2.7, -2.2, 2.7, 2.2)]:
    L_ = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); m.box('dark', ((x0 + x1) / 2, (y0 + y1) / 2, 2.85), (L_, 0.015, 0.015), a)
    for k in range(1, 9): t = k / 9; sph(m, 'yellow', (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 2.78 + 0.08 * abs(t - 0.5)), 0.05, 1.0, 0)
for k, x in enumerate((-2.0, 2.0)): pot(m, x, 0, 0.4, 0.7, 'grass', 'dark', k)
m.save('Courtyard fire lounge')

m = M(); pavers(m, 5.0, 4.0)
m.box('stone', (0, 1.4, 0.45), (3.6, 0.8, 0.9)); m.box('dark', (0, 1.4, 0.92), (3.7, 0.85, 0.05))
for x in (-0.9, 0.9): m.box('steel', (x, 1.4, 1.05), (1.0, 0.6, 0.2)); m.box('steel', (x, 1.65, 1.25), (1.0, 0.08, 0.4))
for x in (-1.2, 1.2):
    table(m, x, -0.7, 0.8, 1.8, 'wood', 0.75)
    for sx in (-0.65, 0.65): m.box('wood', (x + sx, -0.7, 0.45), (0.3, 1.8, 0.04))
umbrella(m, 0, -0.7, 'teal', 1.5); pot(m, 2.2, 1.6, 0.3, 0.6, 'grass', 'dark', 3); m.save('Grilling station')

m = M(); m.box('stone', (0, 0, 0.04), (15.0, 9.0, 0.08)); m.box('stone', (0, 0.5, 0.16), (12.6, 5.6, 0.16)); m.box('water', (0, 0.5, 0.245), (12.0, 5.0, 0.02))
for x in (-4.5, -3.0, -1.5, 0.0, 1.5): lounger(m, x, -3.3, math.pi / 2)
for x in (-3.75, -0.75): umbrella(m, x, -3.3, 'canvas', 1.2)
for sx in (-1, 1):
    cx = sx * 5.6; m.box('stone', (cx, -3.4, 0.1), (2.4, 2.0, 0.12))
    for (dx, dy) in [(-1.1, -0.9), (1.1, -0.9), (-1.1, 0.9), (1.1, 0.9)]: m.box('white', (cx + dx, -3.4 + dy, 1.25), (0.1, 0.1, 2.5))
    m.box('canvas', (cx, -3.4, 2.55), (2.4, 2.0, 0.1)); m.box('canvas', (cx, -2.45, 1.4), (2.2, 0.04, 2.2)); m.box('cream', (cx, -3.4, 0.45), (1.9, 1.4, 0.45))
for k, x in enumerate((-7.0, 7.0)):
    pot(m, x, 3.8, 0.45, 0.8, 'hedge', 'white', k)
m.save('Resort pool')

m = M(); m.box('concrete', (0, 0, 0.04), (4.2, 1.6, 0.08))
for k in range(5):
    x = -1.6 + k * 0.8; m.box('steel', (x - 0.3, 0, 0.45), (0.05, 0.05, 0.8)); m.box('steel', (x + 0.3, 0, 0.45), (0.05, 0.05, 0.8)); m.box('steel', (x, 0, 0.85), (0.65, 0.05, 0.05))
m.box('wood', (0, 0.6, 0.45), (2.0, 0.4, 0.06)); m.box('dark', (0, 0.6, 0.22), (1.8, 0.35, 0.42))
for k, x in enumerate((-1.6, 1.6)): pot(m, x, 0.6, 0.32, 0.55, 'grass', 'dark', k)
m.save('Bike racks')

m = M(); m.box('gravel', (0, 0, 0.02), (6.4, 5.2, 0.04)); rnd = random.Random(9)
for i in range(3):
    for j in range(2):
        x, y = -2.0 + i * 2.0, -1.2 + j * 2.0; m.box('wood', (x, y, 0.25), (1.4, 1.6, 0.5)); m.box('soil', (x, y, 0.48), (1.25, 1.45, 0.05))
        for k in range(3):
            yy = y - 0.5 + k * 0.5
            if (i + j + k) % 3 == 0: tuft(m, 'vine', x, yy, 0.5, 0.6, 0.8, 2, rnd.random() * 3, flip=True)
            elif (i + j + k) % 3 == 1: tuft(m, 'grass', x - 0.25, yy, 0.5, 0.5, 0.35, 2, 0.3); tuft(m, 'grass', x + 0.25, yy, 0.5, 0.5, 0.35, 2, 1.1)
            else: clump(m, 'leafy2', x - 0.3, yy, 0.5, 0.5, 3, 25, rnd.random() * 6); clump(m, 'yellowfl', x + 0.3, yy, 0.5, 0.4, 3, 45, rnd.random() * 6)
m.box('wood', (2.6, 2.1, 1.0), (1.4, 1.0, 2.0)); m.box('dark', (2.6, 2.1, 2.05), (1.6, 1.2, 0.1)); m.box('dark', (2.6, 1.59, 0.9), (0.7, 0.02, 1.6))
m.cyl('teal', (-2.8, 2.1, 0.6), 0.4, 1.2, 'Z', 12); m.save('Community garden')

m = M(); m.box('lawn', (0, 0, 0.02), (9.0, 7.0, 0.04)); m.box('gravel', (0, -2.6, 0.03), (9.0, 1.4, 0.05))
for (x0, y0, x1, y1) in [(-4.5, -3.5, -0.6, -3.5), (0.6, -3.5, 4.5, -3.5), (4.5, -3.5, 4.5, 3.5), (4.5, 3.5, -4.5, 3.5), (-4.5, 3.5, -4.5, -3.5)]:
    fence(m, x0, y0, x1, y1, 'dark', 1.2, 0.5)
m.box('dark', (-0.6, -3.5, 0.75), (0.08, 0.08, 1.5)); m.box('dark', (0.6, -3.5, 0.75), (0.08, 0.08, 1.5))
m.box('yellow', (-1.5, 1.0, 0.35), (2.4, 0.6, 0.06), 0, math.radians(12)); m.box('yellow', (1.4, 1.2, 0.5), (0.06, 0.06, 1.0))
m.cyl('red', (1.4, 1.2, 0.95), 0.4, 0.05, 'Y', 16)
for x in (-3.0, -2.2, -1.4): m.box('blue', (x, 2.2, 0.3), (0.05, 0.05, 0.6)); m.box('blue', (x, 2.2, 0.6), (0.05, 0.05, 0.05))
m.box('wood', (3.0, -2.3, 0.45), (1.6, 0.45, 0.06)); m.box('dark', (3.0, -2.3, 0.22), (1.4, 0.35, 0.42))
m.box('green', (-3.8, -2.6, 0.6), (0.3, 0.2, 1.2)); bush(m, -3.8, 3.0, 0.5, 'hedge', 0, 1); bush(m, 3.8, 3.0, 0.5, 'hedge', 0, 2)
m.save('Dog park')

m = M(); pavers(m, 5.0, 3.0)
for k, x in enumerate((-1.6, 1.6)):
    m.box('stone', (x, 0, 0.35), (1.4, 1.4, 0.7)); m.box('soil', (x, 0, 0.71), (1.25, 1.25, 0.02)); m.cyl('wood', (x, 0, 1.6), 0.09, 1.8, 'Z', 8)
    sph(m, 'leaf', (x, 0, 2.85), 0.95, 0.85, 2); rnd = random.Random(k)
    for j in range(7):
        a = rnd.random() * 6.28; rr = rnd.random() * 0.6; clump(m, rnd.choice(GREENS), x + math.cos(a) * rr, math.sin(a) * rr, 3.2 + rnd.random() * 0.3, 1.1, 3, 20, rnd.random() * 6)
    plants(m, x, -0.35, 1.0, 0.4, 0.72, 20 + k, 4)
for y in (-1.1, 1.1): m.box('wood', (0, y, 0.45), (1.6, 0.45, 0.06)); m.box('dark', (0, y, 0.22), (1.4, 0.35, 0.42))
m.save('Courtyard trees and benches')

# ================= balconies and roofs =================
m = M(); m.cyl('iron', (0, 0, 0.72), 0.3, 0.025, 'Z', 16); m.cyl('iron', (0, 0, 0.36), 0.02, 0.72, 'Z', 6); m.cyl('iron', (0, 0, 0.02), 0.2, 0.03, 'Z', 12)
for x in (-0.5, 0.5): chair(m, x, 0, math.pi / 2 * (1 if x < 0 else -1), 'iron', 0.45, 0.42, 0.4, 0.022)
pot(m, 0.0, 0.42, 0.16, 0.3, 'pinkfl', 'terracotta', 6); m.save('Balcony bistro set')

m = M()
for k, x in enumerate((-0.7, 0.7)):
    m.box('terracotta', (x, 0, 0.12), (1.0, 0.28, 0.24)); m.box('soil', (x, 0, 0.245), (0.92, 0.22, 0.02))
    plants(m, x, 0, 0.8, 0.12, 0.25, 50 + k, 5, FLOWERS, True, (0.22, 0.32))
    card(m, 'vine', (x, -0.145, 0.24), (0.45, 0, 0), (0, 0, -0.22))   # trailing plants over the front
m.save('Balcony flower boxes')

m = M(); m.box('wood', (0, 0, 0.06), (6.0, 4.0, 0.12))
for x in (-1.6, -0.6, 0.4): lounger(m, x, -0.8, 0, 'white', 'cream')
umbrella(m, 1.6, -0.6, 'teal'); table(m, 1.6, 1.0, 1.0, 1.0, 'wood', 0.75)
for dx in (-0.8, 0.8): chair(m, 1.6 + dx, 1.0, math.pi / 2 * (1 if dx < 0 else -1), 'dark')
for k, x in enumerate((-2.6, -1.3, 0, 1.3, 2.6)):
    m.box('dark', (x, 1.75, 0.4), (1.1, 0.4, 0.55)); m.box('soil', (x, 1.75, 0.68), (1.0, 0.32, 0.02)); tuft(m, 'grass', x - 0.25, 1.75, 0.68, 0.6, 0.6, 2, k); tuft(m, 'reeds', x + 0.25, 1.75, 0.68, 0.6, 0.7, 2, k + 1)
m.save('Roof terrace')

m = M(); m.box('stone', (0, 0, 0.04), (6.0, 4.0, 0.08))
for i in range(4):
    x = -2.2 + i * 1.47; m.box('dark', (x, 0.6, 0.25), (1.2, 2.2, 0.5)); m.box('soil', (x, 0.6, 0.51), (1.1, 2.1, 0.04))
    bush(m, x, 0.6 + (i % 2 - 0.5) * 1.0, 0.3, 'hedge', 0.5, i); tuft(m, 'grass', x, 0.6 - (i % 2 - 0.5) * 1.0, 0.52, 0.7, 0.5, 2, i)
    plants(m, x, 0.6, 0.9, 1.9, 0.52, 30 + i, 5)
m.box('wood', (0, -1.4, 0.45), (2.0, 0.45, 0.06)); m.box('dark', (0, -1.4, 0.22), (1.8, 0.35, 0.42)); m.save('Roof garden')
