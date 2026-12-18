# props.py -- builds the Curb Appeal residential props (metres, Z up, front -Y, pivot at base centre), one FBX each.
# Shares its mesh helpers with Industrial Campus (base.py): flat colours are snapped to flat texels of the game's Prop_0 atlas.
# Run: Blender -b --factory-startup -P props.py -- OUTDIR PROP_0_ALBEDO.png
import os, math
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py')).read())
PAL.update({'leaf': (0.20, 0.34, 0.12), 'hedge': (0.11, 0.24, 0.09), 'lawn': (0.30, 0.42, 0.16), 'water': (0.18, 0.52, 0.66),
            'pink': (0.80, 0.36, 0.52), 'terracotta': (0.62, 0.30, 0.17), 'cream': (0.86, 0.81, 0.70), 'stone': (0.70, 0.67, 0.61),
            'mulch': (0.24, 0.15, 0.09), 'brick': (0.48, 0.22, 0.14), 'canvas': (0.90, 0.88, 0.82), 'soil': (0.20, 0.14, 0.09),
            'gravel': (0.55, 0.52, 0.47), 'flame': (0.95, 0.55, 0.10), 'sky': (0.40, 0.62, 0.80)})

def sph(m, c, ctr, r, zs=1.0, sub=1):
    res = bmesh.ops.create_icosphere(m.bm, subdivisions=sub, radius=r); vs = res['verts']
    bmesh.ops.transform(m.bm, matrix=Matrix.Translation(Vector(ctr)) @ Matrix.Diagonal((1, 1, zs, 1)), verts=vs); i = m.mi(c)
    for f in {f for v in vs for f in v.link_faces}: f.material_index = i
def bush(m, x, y, r, c='leaf', z=0.0): sph(m, c, (x, y, z + r * 0.8), r, 0.85)
def flowers(m, x, y, w, d, z=0.0, seed=0, n=10, cols=('red', 'yellow', 'white', 'pink')):
    rnd = random.Random(seed)
    for k in range(n):
        px, py = x + (rnd.random() - 0.5) * w, y + (rnd.random() - 0.5) * d; s = 0.18 + rnd.random() * 0.12
        m.box('leaf', (px, py, z + 0.12), (s * 1.3, s * 1.3, 0.24)); m.box(cols[k % len(cols)], (px, py, z + 0.27), (s, s, 0.08))
def bed(m, x, y, w, d, edge='stone'):
    m.box(edge, (x, y, 0.06), (w, d, 0.12)); m.box('mulch', (x, y, 0.08), (w - 0.16, d - 0.16, 0.13))
def pot(m, x, y, r=0.3, h=0.55, plant='leaf', c='terracotta'):
    m.cyl(c, (x, y, h / 2), r, h, 'Z', 12); m.cyl('soil', (x, y, h - 0.02), r * 0.85, 0.04, 'Z', 12); bush(m, x, y, r * 1.1, plant, h - 0.1)
def chair(m, x, y, rz, c='white', h=0.45, back=0.5):
    R = Matrix.Rotation(rz, 4, 'Z')
    def P(dx, dy, dz): v = R @ Vector((dx, dy, 0)); return (x + v.x, y + v.y, dz)
    m.box(c, P(0, 0, h), (0.5, 0.5, 0.05), rz); m.box(c, P(0, 0.24, h + back / 2), (0.5, 0.05, back), rz)
    for dx in (-0.22, 0.22):
        for dy in (-0.22, 0.22): m.box(c, P(dx, dy, h / 2), (0.04, 0.04, h), rz)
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
def water(m, w, d, z=0.32, coping='stone', depth=0.0):
    m.box(coping, (0, 0, z / 2), (w + 0.6, d + 0.6, z)); m.box('water', (0, 0, z + 0.005), (w, d, 0.02))

# ================= houses (houseOnly): front and back yards =================
m = M(); bed(m, 0, 0, 3.6, 1.2)
for x in (-1.3, 0, 1.3): bush(m, x, 0.25, 0.35, 'hedge')
flowers(m, 0, -0.3, 3.2, 0.4, 0.13, 1, 14); m.save('Front flower bed')

m = M(); bed(m, 0, 0.2, 1.4, 1.4); flowers(m, 0, 0.2, 1.1, 1.1, 0.13, 2, 9)
m.box('white', (0, -0.45, 0.6), (0.1, 0.1, 1.2)); m.box('white', (0, -0.45, 1.15), (0.24, 0.55, 0.06))
m.box('dark', (0, -0.45, 1.3), (0.22, 0.5, 0.24)); m.cyl('dark', (0, -0.45, 1.42), 0.11, 0.5, 'Y', 10); m.box('red', (0.13, -0.35, 1.45), (0.02, 0.05, 0.25))
m.save('Mailbox garden')

m = M(); m.box('dark', (0, 0, 0.1), (0.4, 0.4, 0.2)); m.cyl('dark', (0, 0, 1.3), 0.05, 2.4, 'Z', 8)
m.box('dark', (0, 0, 2.55), (0.32, 0.32, 0.06)); m.box('cream', (0, 0, 2.75), (0.26, 0.26, 0.34)); m.box('dark', (0, 0, 2.97), (0.36, 0.36, 0.08))
for x in (-0.7, 0.7): pot(m, x, 0, 0.28, 0.5, 'hedge')
flowers(m, 0, -0.45, 1.6, 0.3, 0, 3, 6); m.save('Lamp post and planters')

m = M(); m.box('cream', (0, 0, 0.01), (2.4, 1.3, 0.02))
for x, c in ((-0.65, 'white'), (0.65, 'white')):
    chair(m, x, 0.1, 0, c); m.box(c, (x, 0.1, 0.02), (0.06, 0.7, 0.05)); m.box(c, (x, 0.1, 0.02), (0.06, 0.7, 0.05))
    for dx in (-0.27, 0.27): m.box(c, (x + dx, 0.1, 0.06), (0.04, 0.8, 0.06), 0, math.radians(4))
table(m, 0, 0.1, 0.4, 0.4, 'white', 0.5, 'white'); pot(m, 1.25, 0.3, 0.25, 0.45, 'leaf'); pot(m, -1.25, 0.3, 0.25, 0.45, 'leaf')
m.save('Porch rockers')

m = M()
for k, x in enumerate((-1.3, 0, 1.3)):
    m.box('wood', (x, 0, 0.2), (1.1, 2.4, 0.4)); m.box('soil', (x, 0, 0.38), (0.95, 2.25, 0.06))
    for j in range(5): m.box('leaf' if (j + k) % 2 else 'lawn', (x, -0.9 + j * 0.45, 0.5), (0.7, 0.25, 0.2))
    if k == 1:
        for j in range(3): m.cyl('steel', (x, -0.7 + j * 0.7, 0.9), 0.18, 0.9, 'Z', 6); sph(m, 'red', (x + 0.1, -0.7 + j * 0.7, 0.95), 0.06)
m.cyl('teal', (2.3, 0.9, 0.3), 0.3, 0.6, 'Z', 10); m.save('Raised vegetable beds')

m = M(); m.cyl('gravel', (0, 0, 0.02), 2.3, 0.04, 'Z', 20)
for k in range(10):
    a = 2 * math.pi * k / 10; m.box('stone', (0.55 * math.cos(a), 0.55 * math.sin(a), 0.2), (0.32, 0.22, 0.4), a)
m.cyl('soil', (0, 0, 0.2), 0.45, 0.3, 'Z', 12); sph(m, 'flame', (0, 0, 0.42), 0.22, 1.3)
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
grill(m, 1.7, 1.2); pot(m, 2.3, -1.4, 0.3, 0.6, 'leaf'); pot(m, -2.3, 1.4, 0.3, 0.6, 'pink')
m.save('Patio pergola')

m = M(); m.cyl('stone', (0, 0, 0.25), 1.4, 0.5, 'Z', 24); m.cyl('water', (0, 0, 0.5), 1.25, 0.02, 'Z', 24)
m.cyl('stone', (0, 0, 0.9), 0.18, 1.0, 'Z', 12); m.cyl('stone', (0, 0, 1.4), 0.75, 0.12, 'Z', 16); m.cyl('water', (0, 0, 1.47), 0.65, 0.02, 'Z', 16)
m.cyl('stone', (0, 0, 1.75), 0.12, 0.6, 'Z', 10); m.cyl('stone', (0, 0, 2.05), 0.4, 0.1, 'Z', 12); sph(m, 'stone', (0, 0, 2.25), 0.14)
for k in range(12):
    a = 2 * math.pi * k / 12; bush(m, 1.9 * math.cos(a), 1.9 * math.sin(a), 0.32, 'hedge')
flowers(m, 0, -1.9, 1.2, 0.3, 0, 4, 5); m.save('Garden fountain')

m = M(); R8 = 2.0
m.cyl('wood', (0, 0, 0.15), R8, 0.3, 'Z', 8)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8; x, y = R8 * 0.92 * math.cos(a), R8 * 0.92 * math.sin(a); m.box('white', (x, y, 1.55), (0.14, 0.14, 2.5))
    if k != 6: m.box('white', (x * 0.98, y * 0.98, 0.75), (0.1, 1.45, 0.06), a); m.box('white', (x * 0.98, y * 0.98, 1.05), (0.1, 1.45, 0.08), a)
res = bmesh.ops.create_cone(m.bm, cap_ends=True, segments=8, radius1=R8 * 1.15, radius2=0.12, depth=1.3); vs = res['verts']
bmesh.ops.transform(m.bm, matrix=Matrix.Translation(Vector((0, 0, 2.8 + 0.65))) @ Matrix.Rotation(math.pi / 8, 4, 'Z'), verts=vs); i = m.mi('dark')
for f in {f for v in vs for f in v.link_faces}: f.material_index = i
m.cyl('white', (0, 0, 4.25), 0.1, 0.4, 'Z', 8); m.cyl('white', (0, 0, 2.85), R8 * 1.0, 0.12, 'Z', 8)
table(m, 0, 0, 0.9, 0.9, 'white', 0.72, 'white'); m.save('Gazebo')

m = M(); m.box('stone', (0, 0, 0.04), (9.6, 6.4, 0.08)); m.box('cream', (0, 0, 0.16), (8.6, 4.6, 0.16)); m.box('water', (0, 0, 0.245), (8.0, 4.0, 0.02))
m.box('steel', (3.6, -2.05, 0.6), (0.05, 0.05, 0.9)); m.box('steel', (3.2, -2.05, 0.6), (0.05, 0.05, 0.9))
for x in (-2.0, -0.6, 0.8): lounger(m, x, -2.75, math.pi / 2)
umbrella(m, 2.4, -2.75, 'canvas'); pot(m, -4.4, 2.8, 0.35, 0.7, 'hedge'); pot(m, 4.4, 2.8, 0.35, 0.7, 'hedge'); m.save('Backyard pool')

m = M(); m.box('wood', (0, 0, 0.15), (3.6, 3.0, 0.3)); m.box('stone', (0.4, 0.2, 0.75), (2.2, 2.2, 0.9)); m.box('water', (0.4, 0.2, 1.215), (1.9, 1.9, 0.02))
m.box('wood', (-1.15, 0.2, 0.45), (0.5, 1.2, 0.3)); pot(m, -1.4, -1.1, 0.28, 0.5, 'leaf'); m.box('dark', (0.4, 1.45, 0.75), (2.2, 0.15, 0.9))
m.save('Hot tub deck')

m = M()
for x in (-0.7, 0.7):
    m.box('white', (x, 0, 0.3), (0.6, 0.6, 0.6)); m.box('soil', (x, 0, 0.61), (0.5, 0.5, 0.02)); m.cyl('wood', (x, 0, 0.9), 0.04, 0.6, 'Z', 6)
    sph(m, 'leaf', (x, 0, 1.45), 0.42, 1.0, 1); sph(m, 'leaf', (x, 0, 0.62 + 0.12), 0.18, 1.0, 1)
m.save('Topiary pair')

m = M(); bed(m, 0, 0, 1.6, 1.6); flowers(m, 0, 0, 1.3, 1.3, 0.13, 5, 10, ('red', 'white', 'blue', 'white'))
m.cyl('steel', (0, 0, 3.2), 0.05, 6.4, 'Z', 8); sph(m, 'yellow', (0, 0, 6.45), 0.08)
for k in range(7): m.box('red' if k % 2 == 0 else 'white', (0.85, 0, 6.15 - k * 0.14), (1.5, 0.02, 0.14))
m.box('navy', (0.38, -0.005, 5.95), (0.62, 0.03, 0.5)); m.save('Flagpole garden')

m = M(); fence(m, -2.0, 0, 2.0, 0, 'white', 0.95)
for k in range(5): bush(m, -1.6 + k * 0.8, 0.5, 0.38, 'hedge'); sph(m, ('red', 'pink', 'white', 'red', 'pink')[k], (-1.6 + k * 0.8, 0.35, 0.65), 0.1)
m.box('mulch', (0, 0.55, 0.04), (4.0, 0.9, 0.08)); m.save('Picket fence roses')

# ================= apartments: courtyards =================
m = M(); pavers(m, 6.0, 5.0)
m.box('stone', (0, 0, 0.3), (1.6, 0.8, 0.5)); m.box('gravel', (0, 0, 0.56), (1.3, 0.5, 0.03)); m.box('flame', (0, 0, 0.62), (1.1, 0.12, 0.1))
for sgn in (-1, 1):
    m.box('dark', (0, sgn * 1.5, 0.22), (2.6, 0.85, 0.36)); m.box('cream', (0, sgn * 1.5, 0.45), (2.5, 0.8, 0.14)); m.box('cream', (0, sgn * 1.85, 0.7), (2.5, 0.16, 0.45))
for (x, y) in [(-2.7, -2.2), (2.7, -2.2), (-2.7, 2.2), (2.7, 2.2)]:
    m.cyl('dark', (x, y, 1.5), 0.04, 3.0, 'Z', 6)
    for k in range(6): sph(m, 'yellow', (x, y, 2.95), 0.07)
for (x0, y0, x1, y1) in [(-2.7, -2.2, 2.7, -2.2), (-2.7, 2.2, 2.7, 2.2), (-2.7, -2.2, 2.7, 2.2)]:
    L_ = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); m.box('dark', ((x0 + x1) / 2, (y0 + y1) / 2, 2.85), (L_, 0.015, 0.015), a)
    for k in range(1, 9): t = k / 9; sph(m, 'yellow', (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 2.78 + 0.08 * abs(t - 0.5)), 0.05, 1.0, 0)
for x in (-2.0, 2.0): pot(m, x, 0, 0.4, 0.7, 'hedge', 'dark')
m.save('Courtyard fire lounge')

m = M(); pavers(m, 5.0, 4.0)
m.box('stone', (0, 1.4, 0.45), (3.6, 0.8, 0.9)); m.box('dark', (0, 1.4, 0.92), (3.7, 0.85, 0.05))
for x in (-0.9, 0.9): m.box('steel', (x, 1.4, 1.05), (1.0, 0.6, 0.2)); m.box('steel', (x, 1.65, 1.25), (1.0, 0.08, 0.4))
for x in (-1.2, 1.2):
    table(m, x, -0.7, 0.8, 1.8, 'wood', 0.75)
    for sx in (-0.65, 0.65): m.box('wood', (x + sx, -0.7, 0.45), (0.3, 1.8, 0.04))
umbrella(m, 0, -0.7, 'teal', 1.5); m.save('Grilling station')

m = M(); m.box('stone', (0, 0, 0.04), (15.0, 9.0, 0.08)); m.box('cream', (0, 0.5, 0.16), (12.6, 5.6, 0.16)); m.box('water', (0, 0.5, 0.245), (12.0, 5.0, 0.02))
for x in (-4.5, -3.0, -1.5, 0.0, 1.5): lounger(m, x, -3.3, math.pi / 2)
for x in (-3.75, -0.75): umbrella(m, x, -3.3, 'canvas', 1.2)
for sx in (-1, 1):
    cx = sx * 5.6; m.box('stone', (cx, -3.4, 0.1), (2.4, 2.0, 0.12))
    for (dx, dy) in [(-1.1, -0.9), (1.1, -0.9), (-1.1, 0.9), (1.1, 0.9)]: m.box('white', (cx + dx, -3.4 + dy, 1.25), (0.1, 0.1, 2.5))
    m.box('canvas', (cx, -3.4, 2.55), (2.4, 2.0, 0.1)); m.box('canvas', (cx, -2.45, 1.4), (2.2, 0.04, 2.2)); m.box('cream', (cx, -3.4, 0.45), (1.9, 1.4, 0.45))
for x in (-7.0, 7.0):
    pot(m, x, 3.8, 0.45, 0.8, 'hedge', 'white')
m.save('Resort pool')

m = M(); m.box('concrete', (0, 0, 0.04), (4.2, 1.6, 0.08))
for k in range(5):
    x = -1.6 + k * 0.8; m.box('steel', (x - 0.3, 0, 0.45), (0.05, 0.05, 0.8)); m.box('steel', (x + 0.3, 0, 0.45), (0.05, 0.05, 0.8)); m.box('steel', (x, 0, 0.85), (0.65, 0.05, 0.05))
m.box('wood', (0, 0.6, 0.45), (2.0, 0.4, 0.06)); m.box('dark', (0, 0.6, 0.22), (1.8, 0.3, 0.42))
for x in (-1.6, 1.6): pot(m, x, 0.6, 0.32, 0.55, 'leaf', 'dark')
m.save('Bike racks')

m = M(); m.box('gravel', (0, 0, 0.02), (6.4, 5.2, 0.04))
for i in range(3):
    for j in range(2):
        x, y = -2.0 + i * 2.0, -1.2 + j * 2.0; m.box('wood', (x, y, 0.25), (1.4, 1.6, 0.5)); m.box('soil', (x, y, 0.48), (1.25, 1.45, 0.05))
        for k in range(3): m.box(('leaf', 'lawn', 'leaf')[k], (x, y - 0.5 + k * 0.5, 0.6), (1.0, 0.25, 0.2 + 0.1 * ((i + j + k) % 2)))
        if (i + j) % 3 == 0: sph(m, 'red', (x + 0.3, y, 0.8), 0.08); sph(m, 'yellow', (x - 0.3, y + 0.4, 0.8), 0.08)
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
m.box('green', (-3.8, -2.6, 0.6), (0.3, 0.2, 1.2)); bush(m, -3.8, 3.0, 0.5, 'hedge'); bush(m, 3.8, 3.0, 0.5, 'hedge')
m.save('Dog park')

m = M(); pavers(m, 5.0, 3.0)
for x in (-1.6, 1.6):
    m.box('stone', (x, 0, 0.35), (1.4, 1.4, 0.7)); m.box('soil', (x, 0, 0.71), (1.25, 1.25, 0.02)); m.cyl('wood', (x, 0, 1.6), 0.09, 1.8, 'Z', 8)
    sph(m, 'leaf', (x, 0, 2.9), 1.0, 0.9, 2); flowers(m, x, -0.45, 1.0, 0.3, 0.71, int(x * 10) + 20, 4)
for y in (-1.1, 1.1): m.box('wood', (0, y, 0.45), (1.6, 0.45, 0.06)); m.box('dark', (0, y, 0.22), (1.4, 0.35, 0.42))
m.save('Courtyard trees and benches')

# ================= balconies and roofs =================
m = M(); m.cyl('dark', (0, 0, 0.72), 0.3, 0.03, 'Z', 14); m.cyl('dark', (0, 0, 0.36), 0.03, 0.72, 'Z', 6)
for x in (-0.55, 0.55): chair(m, x, 0, math.pi / 2 * (1 if x < 0 else -1), 'dark', 0.45, 0.45)
pot(m, 0.0, 0.45, 0.2, 0.35, 'pink'); m.save('Balcony bistro set')

m = M()
for x in (-0.7, 0.7):
    m.box('terracotta', (x, 0, 0.12), (1.0, 0.28, 0.24)); m.box('soil', (x, 0, 0.245), (0.92, 0.22, 0.02))
    for k in range(4): sph(m, ('red', 'pink', 'white', 'yellow')[k], (x - 0.35 + k * 0.23, 0, 0.32), 0.09); sph(m, 'leaf', (x - 0.24 + k * 0.23, 0.03, 0.29), 0.09)
pot(m, 0, 0.1, 0.22, 0.45, 'hedge'); m.save('Balcony flower boxes')

m = M(); m.box('wood', (0, 0, 0.06), (6.0, 4.0, 0.12))
for x in (-1.6, -0.6, 0.4): lounger(m, x, -0.8, 0, 'white', 'cream')
umbrella(m, 1.6, -0.6, 'teal'); table(m, 1.6, 1.0, 1.0, 1.0, 'wood', 0.75)
for dx in (-0.8, 0.8): chair(m, 1.6 + dx, 1.0, math.pi / 2 * (1 if dx < 0 else -1), 'dark')
for x in (-2.6, -1.3, 0, 1.3, 2.6): m.box('dark', (x, 1.75, 0.4), (1.1, 0.4, 0.55)); bush(m, x, 1.75, 0.35, 'hedge', 0.55)
m.save('Roof terrace')

m = M(); m.box('gravel', (0, 0, 0.04), (6.0, 4.0, 0.08))
for i in range(4):
    x = -2.2 + i * 1.47; m.box('dark', (x, 0.6, 0.25), (1.2, 2.2, 0.5)); m.box('lawn', (x, 0.6, 0.51), (1.1, 2.1, 0.04))
    for k in range(3): bush(m, x + (k - 1) * 0.3, 0.6 + (k - 1) * 0.6, 0.25, ('hedge', 'leaf', 'hedge')[k], 0.5)
    flowers(m, x, 0.6, 0.9, 1.9, 0.5, 30 + i, 4)
m.box('wood', (0, -1.4, 0.45), (2.0, 0.45, 0.06)); m.box('dark', (0, -1.4, 0.22), (1.8, 0.35, 0.42)); m.save('Roof garden')
