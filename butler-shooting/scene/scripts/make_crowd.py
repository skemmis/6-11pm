# Build page/crowd.glb from Quaternius "Posed Background Characters" (CC0): per pose, a shirt mesh (tinted per person in the page) and the rest with vertex colours. Height normalised to 1.
import trimesh, numpy as np, sys, fast_simplification
LO = len(sys.argv) > 2 and sys.argv[2] == 'lo'   # 'lo': a decimated copy for the distant field crowd
def dec(m):
    if not LO: return m
    m = m.copy(); m.merge_vertices(merge_tex=True, merge_norm=True)   # weld first: the GLB stores each face's corners separately, and simplifying an unwelded mesh tears it apart
    v, f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=0.6)
    out = trimesh.Trimesh(v, f, process=False)
    if m.visual.kind == 'vertex': out.visual.vertex_colors = np.tile(m.visual.vertex_colors[0], (len(v), 1))
    return out
src = '/tmp/claude-0/models/quaternius_posed_glb/'
poses = [('Male_Standing','Male_Hairstyle_1'),('Male_Standing_Hips','Male_Hairstyle_2'),('Male_Standing_Waving','Male_Hairstyle_3'),('Male_LookingUp','Male_Hairstyle_4'),
         ('Female_Standing','Female_Hairstyle_1'),('Female_Standing_Hips','Female_Hairstyle_2'),('Woman_Standing_Waving','Female_Hairstyle_3'),('Male_Standing','Male_Hairstyle_2')]
def parts(fn):
    s = trimesh.load(src + fn + '.glb'); out = []
    for nd in s.graph.nodes_geometry:
        T, gn = s.graph[nd]; g = s.geometry[gn].copy(); g.apply_transform(T); out.append((g.visual.material.name, g, s.geometry[gn].visual.material.main_color))
    return out
sc = trimesh.Scene()
for i, (p, h) in enumerate(poses):
    P = parts(p); skin = [g for n, g, c in P if n == 'Skin'][0]
    # the head: skin near the body's axis and above the shoulders (raised hands must not count, or the hair lands on a hand)
    v = skin.vertices; axis = (np.abs(v[:, 0]) < 0.32) & (np.abs(v[:, 2]) < 0.4) & (v[:, 1] > 2.9); top = v[axis, 1].max(); hc = v[axis & (v[:, 1] > top - 0.7)].mean(0)
    H = parts(h)[0]; hair = H[1]; hair.apply_translation([hc[0], hc[1] + 0.06, hc[2]] - hair.bounds.mean(0) + [0, 0.0, -0.03])
    rest = []
    for n, g, c in P + [('Hair', hair, H[2])]:
        if n in ('Shirt', 'Skin'): continue
        g = trimesh.Trimesh(g.vertices, g.faces, process=False); g.visual.vertex_colors = np.tile(c, (len(g.vertices), 1)); rest.append(dec(g))
    shirt = [g for n, g, c in P if n == 'Shirt'][0]; shirt = trimesh.Trimesh(shirt.vertices, shirt.faces, process=False); skin = trimesh.Trimesh(skin.vertices, skin.faces, process=False); shirt = dec(shirt); skin = dec(skin)
    R = trimesh.util.concatenate(rest)
    for m in (R, shirt, skin): m.apply_scale(1 / top)
    sc.add_geometry(R, node_name=f'p{i}_rest', geom_name=f'p{i}_rest'); sc.add_geometry(shirt, node_name=f'p{i}_shirt', geom_name=f'p{i}_shirt'); sc.add_geometry(skin, node_name=f'p{i}_skin', geom_name=f'p{i}_skin')
sc.export(sys.argv[1]); print('wrote', sys.argv[1], len(poses), 'poses')
