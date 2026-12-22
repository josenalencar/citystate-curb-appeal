# base.py -- shared mesh helpers (from Industrial Campus): real sizes in metres, Z up, front -Y, pivot at base centre.
# Flat colours are matched to texels of the game's Prop_0 atlas (exported by -modtemplate); containers, boxes and pallets use named atlas regions (REG).
# Run: Blender -b --factory-startup -P props.py -- OUTDIR PROP_0_ALBEDO.png
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix
ARGS = sys.argv[sys.argv.index('--') + 1:]; OUT = ARGS[0]; ATLAS = ARGS[1] if len(ARGS) > 1 else None; os.makedirs(OUT, exist_ok=True)
import numpy as np
UVS = {}
def texture(path):   # an image as compact bytes, freed at once: reading .pixels[:] as a list takes ten gigabytes for an 8192 atlas
    im = bpy.data.images.load(path); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    a *= 255; a += .5; return a.astype(np.uint8).reshape(h, w, 4)
if ATLAS:   # flat-colour texels of the Prop_0 atlas: 3x3 uniform neighbourhoods, sampled on a grid
    px = texture(ATLAS); h, w = px.shape[:2]
    st = max(1, w // 1024); g = px[st // 2::st, st // 2::st, :3].astype(np.float32) / 255; gh, gw = g.shape[:2]   # sampled where uv_for points
    var = np.zeros((gh, gw), np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): var = np.maximum(var, np.abs(np.roll(np.roll(g, dy, 0), dx, 1) - g).sum(2))
    # a spot is used only if it is opaque (the game cuts away what is not, and far away the texels around it blend in), not metallic, not in baked shade
    mp = texture(ATLAS.replace('albedo', 'mask')); q_ = mp.shape[0] / gw; ii = ((np.arange(gw) + .5) * q_).astype(int); mg = mp[ii][:, ii].astype(np.float32) / 255; del mp   # metal, occlusion, -, smoothness
    full = px[:, :, 3].reshape(gh, st, gw, st).min(axis=(1, 3)) > 252; solid = full.copy(); del px   # every texel of the cell
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): solid &= np.roll(np.roll(full, dy, 0), dx, 1)
    ok = (var < 0.06) & solid & (mg[:, :, 0] < .1) & (mg[:, :, 1] > .8) & (mg[:, :, 3] < .93); ys, xs = np.nonzero(ok); cols = g[ys, xs]; print('ATLAS', w, h, 'flat texels', len(xs))
def uv_for(c):
    if c in UVS: return UVS[c]
    t = np.array(PAL[c], np.float32); i = int(np.argmin(((cols - t) ** 2).sum(1))); y, x = ys[i] * st + st // 2, xs[i] * st + st // 2
    UVS[c] = ((x + 0.5) / w, (y + 0.5) / h); print('COLOR', c, PAL[c], '->', tuple(round(float(v), 2) for v in cols[i]), UVS[c]); return UVS[c]
PAL = {'red': (0.55, 0.12, 0.08), 'blue': (0.10, 0.22, 0.45), 'green': (0.15, 0.35, 0.20), 'orange': (0.80, 0.38, 0.08), 'grey': (0.45, 0.46, 0.47),
       'white': (0.82, 0.82, 0.80), 'dark': (0.07, 0.07, 0.08), 'steel': (0.55, 0.56, 0.58), 'wood': (0.55, 0.40, 0.24), 'card': (0.62, 0.48, 0.30),
       'yellow': (0.85, 0.65, 0.08), 'glass': (0.10, 0.13, 0.16), 'rubber': (0.03, 0.03, 0.03), 'teal': (0.10, 0.38, 0.40), 'wrap': (0.75, 0.78, 0.80),
       'pv': (0.05, 0.09, 0.20), 'lime': (0.45, 0.70, 0.15), 'navy': (0.08, 0.12, 0.28), 'concrete': (0.62, 0.61, 0.58)}
class M:
    def __init__(s): s.bm = bmesh.new(); s.mats = []; s.tex = set()
    def mi(s, c):
        if c not in s.mats: s.mats.append(c)
        return s.mats.index(c)
    def box(s, c, ctr, size, rz=0.0, rx=0.0):
        r = bmesh.ops.create_cube(s.bm, size=1.0); vs = r['verts']
        T = Matrix.Translation(Vector(ctr)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        bmesh.ops.transform(s.bm, matrix=T, verts=vs); i = s.mi(c)
        for f in {f for v in vs for f in v.link_faces}: f.material_index = i
    def tbox(s, regions, ctr, size, rz=0.0):
        # regions(face) -> ('tex', region) or colour; face in 'x+','x-','y+','y-','z+','z-'. UVs follow the face (s along width, t up).
        bm = s.bm; uvl = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap')
        sx, sy, sz = [v / 2 for v in size]; T = Matrix.Translation(Vector(ctr)) @ Matrix.Rotation(rz, 4, 'Z')
        C = {}
        def V(x, y, z):
            k = (x, y, z)
            if k not in C: C[k] = bm.verts.new((T @ Vector((x * sx, y * sy, z * sz, 1))).to_3d())
            return C[k]
        F = {'x+': [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], 'x-': [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)],
             'y+': [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], 'y-': [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)],
             'z+': [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], 'z-': [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)]}
        ST = [(0, 0), (1, 0), (1, 1), (0, 1)]
        for k, cs in F.items():
            r = regions(k); f = bm.faces.new([V(*c) for c in cs])
            if isinstance(r, tuple): f.material_index = s.mi('tex'); s.tex.add(f.index if False else id(f))
            else: f.material_index = s.mi(r)
            for li, l in enumerate(f.loops): l[uvl].uv = reg_uv(r[1], *ST[li]) if isinstance(r, tuple) else (0, 0)
    def cyl(s, c, ctr, r, h, axis='Z', seg=16, rz=0.0):
        res = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h); vs = res['verts']
        R = {'Z': Matrix(), 'X': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'Y': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]
        bmesh.ops.transform(s.bm, matrix=Matrix.Translation(Vector(ctr)) @ Matrix.Rotation(rz, 4, 'Z') @ R, verts=vs); i = s.mi(c)
        for f in {f for v in vs for f in v.link_faces}: f.material_index = i
    def tcyl(s, region, ctr, r, h, seg=24, cap='white'):
        bm = s.bm; uvl = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap'); cx, cy, cz = ctr; ti = s.mi('tex'); ci = s.mi(cap)
        bot = [bm.verts.new((cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg), cz - h / 2)) for k in range(seg)]
        top = [bm.verts.new((v.co.x, v.co.y, cz + h / 2)) for v in bot]
        for k in range(seg):
            k2 = (k + 1) % seg; f = bm.faces.new([bot[k], bot[k2], top[k2], top[k]]); f.material_index = ti
            for l, st in zip(f.loops, [(k / seg, 0), ((k + 1) / seg, 0), ((k + 1) / seg, 1), (k / seg, 1)]): l[uvl].uv = reg_uv(region, *st)
        for ring, rev in ((top, False), (bot, True)):
            f = bm.faces.new(list(reversed(ring)) if rev else ring); f.material_index = ci
    def save(s, name, far=False):
        cl = s.bm.faces.layers.int.get('card')
        bmesh.ops.recalc_face_normals(s.bm, faces=[f for f in s.bm.faces if cl is None or not f[cl]])
        if 'POST' in globals(): POST(s)
        if not s.bm.loops.layers.uv.get('UVMap'): s.bm.loops.layers.uv.new('UVMap')
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); uvl = me.uv_layers['UVMap']
        if ATLAS:
            for p in me.polygons:
                if s.mats[p.material_index] == 'tex': continue
                u = uv_for(s.mats[p.material_index])
                for li in p.loop_indices: uvl.data[li].uv = u
        for c in s.mats:
            col = PAL.get(c, (0.5, 0.5, 0.5)); mn = 'Prop_0' if c == 'tex' else 'C_%02x%02x%02x' % tuple(int(v * 255) for v in col); m = bpy.data.materials.get(mn) or bpy.data.materials.new(mn)
            m.diffuse_color = (*col, 1); me.materials.append(m)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        for x in list(bpy.context.scene.objects):
            x.select_set(x == o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + '.fbx'), use_selection=True, apply_unit_scale=True, bake_space_transform=False, object_types={'MESH'}, mesh_smooth_type='FACE', add_leaf_bones=False)
        bpy.data.objects.remove(o); print('PROP', name, len(me.polygons), 'faces', s.mats)

REG = {'red_door': (4621, 2064, 5108, 2540, 0), 'red_side': (5131, 2064, 5623, 3052, 1), 'green_door': (5643, 2064, 6081, 2545, 0), 'green_side': (6102, 2064, 7155, 2545, 0),
       'blue_door': (5643, 2567, 6081, 3052, 0), 'blue_side': (6102, 2567, 7155, 3052, 0), 'parcel': (7180, 3090, 8180, 4080, 0), 'wood': (2070, 10, 3060, 1010, 0),
       'red_roof': (5131, 2064, 5623, 2300, 1), 'green_roof': (6102, 2064, 6330, 2545, 0), 'blue_roof': (6102, 2567, 6330, 3052, 0),
       'whitepanel': (2070, 1545, 3060, 2035, 0), 'corrugated': (10, 1030, 1010, 2030, 0), 'bin': (1040, 2066, 1516, 2534, 0)}
def reg_uv(name, s_, t_):
    x0, y0, x1, y1, rot = REG[name]
    if rot: x, y = x1 - t_ * (x1 - x0), y1 - s_ * (y1 - y0)
    else: x, y = x0 + s_ * (x1 - x0), y1 - t_ * (y1 - y0)
    return (x / 8192, 1 - y / 8192)
L, W, H = 6.06, 2.44, 2.59   # 20 ft ISO container
