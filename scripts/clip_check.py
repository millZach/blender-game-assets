"""Find parts that pass through other parts in an exported model, at rest and in every action it holds.

    blender -b --factory-startup -P clip_check.py -- model.glb [frames per action, default 24] [action name]

A part is one connected piece of mesh. Every part is tested against every other part and against
the far regions of itself (hand against thigh). Parts smaller than 2.5% of the height are skipped, and so
is anything named outline or ink. Buttons, buckles and other fittings under 8% are left out of the first list.
Positions are metres in Blender axes, so you can aim a camera at them.
"""
import bpy, re, sys, numpy as np
from collections import Counter, defaultdict
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:]
steps = int(args[1]) if len(args) > 1 else 24
only = args[2] if len(args) > 2 else ''
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args[0])
scene = bpy.context.scene
arm = next((o for o in scene.objects if o.type == 'ARMATURE'), None)
shown = {o for o in scene.objects if o.type == 'MESH' and not o.hide_render and 'glTF_not_exported' not in [c.name for c in o.users_collection]}
meshes = sorted(shown, key=lambda o: o.name)

def points():
    deps = bpy.context.evaluated_depsgraph_get(); out = []
    for o in meshes:
        e = o.evaluated_get(deps); m = e.to_mesh()
        p = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', p)
        w = np.array(e.matrix_world); out.append(p.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]); e.to_mesh_clear()
    return np.concatenate(out)

def rest_pose(on):
    if arm: arm.data.pose_position = 'REST' if on else 'POSE'
    bpy.context.view_layer.update()

rest_pose(True)
rest = points(); height = np.ptp(rest[:, 2])
tris, bone, base = [], [], 0
for o in meshes:
    o.data.calc_loop_triangles()
    t = np.empty(len(o.data.loop_triangles) * 3, 'i'); o.data.loop_triangles.foreach_get('vertices', t)
    tris.append(t.reshape(-1, 3) + base); base += len(o.data.vertices)
    names = [g.name for g in o.vertex_groups]
    bone += [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else o.name for v in o.data.vertices]
tris = np.concatenate(tris)

# weld the splits glTF makes at UV seams, then label connected pieces
_, weld = np.unique(np.round(rest / (height * 2e-6)).astype(np.int64), axis=0, return_inverse=True)
weld = weld.reshape(-1); wt = weld[tris]
def pieces(faces, n):
    root = list(range(n))
    def find(i):
        while root[i] != i: root[i] = root[root[i]]; i = root[i]
        return i
    for a, b, c in faces.tolist():
        a, b, c = find(a), find(b), find(c); root[b] = a; root[c] = a
    return np.array([find(i) for i in range(n)])
ink = np.concatenate([[bool(re.search('outline|ink', ' '.join([o.name] + [o.material_slots[f.material_index].name if o.material_slots else '']), re.I)) for f in o.data.loop_triangles] for o in meshes])
good = ~ink & (wt[:, 0] != wt[:, 1]) & (wt[:, 1] != wt[:, 2]) & (wt[:, 0] != wt[:, 2])
tris, wt = tris[good], wt[good]
part = pieces(wt, weld.max() + 1)[wt[:, 0]]
tbone = np.array([bone[i] for i in tris[:, 0]])
label, big, closed = {}, set(), {}
for p in np.unique(part):
    f = part == p; q = rest[tris[f].ravel()]; size = np.linalg.norm(np.ptp(q, axis=0)) / height
    if size >= .025: big.add(p)
    top = Counter(tbone[f].tolist()).most_common(1)[0][0]
    z = (q[:, 2] - rest[:, 2].min()) / height
    label[p] = f'{top} piece ({f.sum()} tris, {100*z.min():.0f}-{100*z.max():.0f}% up)'
    e = np.sort(np.concatenate([wt[f][:, [0, 1]], wt[f][:, [1, 2]], wt[f][:, [2, 0]]]), axis=1)
    closed[p] = bool((np.unique(e, axis=0, return_counts=True)[1] == 2).all())
keep = np.isin(part, list(big)); tris, wt, part, tbone = tris[keep], wt[keep], part[keep], tbone[keep]
centre0 = rest[tris].mean(1)
print(f'PARTS {len(big)} tested, {len(label) - len(big)} small ones skipped, {len(tris)} triangles, height {height:.2f} m')

def crossings(P):
    tree = BVHTree.FromPolygons(P.tolist(), tris.tolist(), all_triangles=True)
    pair = np.array(tree.overlap(tree), dtype=np.int64).reshape(-1, 2)
    pair = pair[pair[:, 0] < pair[:, 1]]
    a, b = pair.T
    touch = (wt[a][:, :, None] == wt[b][:, None, :]).any((1, 2))          # neighbours share a corner
    same = part[a] == part[b]
    near = np.linalg.norm(centre0[a] - centre0[b], axis=1) < .06 * height  # folds at a joint, not a clash
    return pair[~touch & ~(same & near)]

def grouped(pair):
    out = defaultdict(list)
    for a, b in pair.tolist():
        out[tuple(sorted((part[a], part[b])))].append((a, b))
    return {k: np.array(v) for k, v in out.items()}

def inside(P, p, q):
    """share of points q inside closed part p, by counting surfaces above and to the side"""
    tree = BVHTree.FromPolygons(P.tolist(), tris[part == p].tolist(), all_triangles=True); votes = 0
    for d in ((.13, .21, .97), (.95, -.17, .26), (-.31, .93, .19)):
        n = 0; o = np.array(q, float); step = np.array(d) / np.linalg.norm(d)
        while n < 64:
            hit = tree.ray_cast(o.tolist(), step.tolist())
            if hit[0] is None: break
            n += 1; o = np.array(hit[0]) + step * height * 1e-5
        votes += n % 2
    return votes >= 2

def goes_through(P, a, b, cut):
    """part a is cut by part b into two or more outside pieces"""
    f = np.where(part == a)[0]; left = f[~np.isin(f, cut)]
    if a == b or len(left) < 8: return False
    ids, back = np.unique(wt[left], return_inverse=True); root = pieces(back.reshape(-1, 3), len(ids))[back.reshape(-1, 3)[:, 0]]
    outer = 0
    for r, n in Counter(root.tolist()).items():
        if n < max(4, .03 * len(f)): continue
        s = left[root == r]; pick = s[np.linspace(0, len(s) - 1, min(7, len(s))).astype(int)]
        if not closed[b] or np.mean([inside(P, b, P[tris[t]].mean(0)) for t in pick]) < .5: outer += 1
    return outer >= 2

def where(P, v):
    c = P[tris[np.unique(v)]].mean(1); m = np.median(c, 0)
    return f'at ({m[0]:.2f}, {m[1]:.2f}, {m[2]:.2f}), {100*np.linalg.norm(np.ptp(c, axis=0))/height:.0f}% of height wide'

def named(P, pair):
    """gather crossings by the bones they sit on, so forty skirt strips read as one skirt"""
    out = defaultdict(list)
    for a, b in pair.tolist():
        x, y = sorted((family[a], family[b]))
        if x != y or part[a] != part[b]: out[x, y].append((a, b))
    return {k: np.array(v) for k, v in out.items()}

family = [re.sub(r'[._ -]?\d+(?=$|[._ -][LRlr]$)', '', n) for n in tbone]
extent, girth = {}, {}
for p in big:
    q = rest[tris[part == p].ravel()]; extent[p] = np.linalg.norm(np.ptp(q, axis=0))
    girth[p] = sorted(np.ptp((q - q.mean(0)) @ np.linalg.svd(np.cov((q - q.mean(0)).T))[0], axis=0))[1]
R0 = crossings(rest); through = defaultdict(list)
for (a, b), v in grouped(R0).items():
    small, large = sorted((a, b), key=extent.get)
    if girth[large] < .6 * girth[small]: small, large = large, small     # a long rod is the one going through a box
    if extent[small] >= .08 * height and goes_through(rest, small, large, v.ravel()):
        x = Counter(family[i] for i in v.ravel()).most_common(2); through[' x '.join(sorted({n for n, _ in x}))].append((len(v), label[small], where(rest, v)))
print('\nSTRAIGHT THROUGH at rest (a part goes in one side of a bigger one and out of the other):')
for k, h in sorted(through.items(), key=lambda s: -max(x[0] for x in s[1]))[:16]:
    n, l, w = max(h); print(f'  {k}: {len(h)} part(s), worst is the {l} {w}')
if not through: print('  none')
R = named(rest, R0)
print('\nTOUCHING at rest (fine only where you buried an edge on purpose), most crossings first:')
for (x, y), v in sorted((r for r in R.items() if r[0][0] != r[0][1]), key=lambda s: -len(s[1]))[:14]:
    print(f'  {x} x {y}: {len(v)} {where(rest, v)}')

rest_pose(False)
for act in bpy.data.actions if arm else []:
    if only and only.lower() not in act.name.lower(): continue
    arm.animation_data_create(); arm.animation_data.action = act
    if len(act.slots): arm.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range; seen = defaultdict(list)
    for k in range(steps):
        f = f0 + (f1 - f0) * k / steps; scene.frame_set(int(f), subframe=f % 1); P = points()
        for key, v in named(P, crossings(P)).items():
            grown = len(v) - len(R.get(key, ()))
            if key[0] != key[1] and grown > 6 + .25 * len(R.get(key, ())): seen[key].append((grown, f, where(P, v)))
    print(f'\nMOVING, "{act.name}": clashes that are new or bigger than at rest, over {steps} frames:')
    for (x, y), h in sorted(seen.items(), key=lambda s: -len(s[1]) * max(x[0] for x in s[1])):
        n, f, w = max(h); print(f'  {x} x {y}: {len(h)} frames, worst at frame {f:.1f} (+{n}) {w}')
    if not seen: print('  none')
