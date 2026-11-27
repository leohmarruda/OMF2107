#!/usr/bin/env python3
"""Export a faceted blockout glTF of a rig's parts at the rest pose (draft, 2026-11-26).

Usage: python robots/export_blockout.py [slug ...]     (default: rhino_bastion panther_wraith forge_ape)
Writes robots/roster_meshes/<slug>-blockout.gltf (static, no skeleton, flat colour, hard facets, no edge lines: the edge
lines are a viewer pass, see BLOCKOUT_STYLE_BRIEF.md). One node per part, named after the part, so the mesh dimensions in
the rig file and the mesh agree by construction. Segment counts follow the brief: 8 around a cylinder, an icosphere with
one subdivision (80 triangles) for spheres and capsule ends.
"""
import base64
import json
import math
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from region_resolve import Rig  # noqa: E402

SEGMENTS = 8
BODY = [0.698, 0.745, 0.780, 1.0]   # satin_silver #B2BEC7
JOINT = [0.118, 0.149, 0.176, 1.0]  # dark_joint #1E262D
TRIM = [0.812, 0.851, 0.871, 1.0]   # bright_edge #CFD9DE


def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def add(a, b):
    return [a[i] + b[i] for i in range(3)]


def mul(a, k):
    return [v * k for v in a]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def norm(a):
    n = math.sqrt(sum(v * v for v in a)) or 1.0
    return [v / n for v in a]


def box(c, size):
    h = [s / 2 for s in size]
    v = [[c[0] + sx * h[0], c[1] + sy * h[1], c[2] + sz * h[2]] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    tris = []
    for a, b, c2, d in quads:
        tris += [(v[a], v[b], v[c2]), (v[a], v[c2], v[d])]
    return tris


def icosphere(c, r):
    t = (1 + math.sqrt(5)) / 2
    verts = [norm(p) for p in [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    cache = {}

    def mid(i, j):
        k = (min(i, j), max(i, j))
        if k not in cache:
            verts.append(norm(add(verts[i], verts[j])))
            cache[k] = len(verts) - 1
        return cache[k]

    new = []
    for a, b, c2 in faces:
        ab, bc, ca = mid(a, b), mid(b, c2), mid(c2, a)
        new += [(a, ab, ca), (b, bc, ab), (c2, ca, bc), (ab, bc, ca)]
    return [tuple(add(c, mul(verts[i], r)) for i in f) for f in new]


def frame(axis):
    ref = [1, 0, 0] if abs(axis[0]) < 0.9 else [0, 1, 0]
    u = norm(cross(axis, ref))
    return u, norm(cross(axis, u))


def cylinder(a, b, ra, rb):
    axis = norm(sub(b, a))
    u, v = frame(axis)
    ring = lambda p, r: [add(p, add(mul(u, r * math.cos(2 * math.pi * i / SEGMENTS)), mul(v, r * math.sin(2 * math.pi * i / SEGMENTS)))) for i in range(SEGMENTS)]
    A, B = ring(a, ra), ring(b, rb)
    tris = []
    for i in range(SEGMENTS):
        j = (i + 1) % SEGMENTS
        tris += [(A[i], B[i], B[j]), (A[i], B[j], A[j])]
        tris += [(a, A[j], A[i]), (b, B[i], B[j])]
    return tris


def part_tris(p, w):
    s = p["shape"]
    if s == "box":
        return box(add(w[p["joint"]], p["offset"]), p["size"])
    if s == "sphere":
        return icosphere(add(w[p["joint"]], p["offset"]), p["radius"])
    a, b = w[p["from"]], w[p["to"]]
    ra, rb = p["radius"], p.get("radius_to", p["radius"])
    t = cylinder(a, b, ra, rb)
    if s == "capsule":
        t += icosphere(a, ra) + icosphere(b, rb)
    return t


def export(slug):
    doc = json.loads((HERE / "roster_rigs" / f"{slug}.rig.json").read_text(encoding="utf-8"))
    rig = Rig(doc)
    w = rig.world()
    buf = bytearray()
    views, accessors, meshes, nodes = [], [], [], []
    for p in doc["parts"]:
        tris = part_tris(p, w)
        pos, nor = [], []
        for t in tris:
            n = norm(cross(sub(t[1], t[0]), sub(t[2], t[0])))
            for vtx in t:
                pos += vtx
                nor += n
        count = len(pos) // 3
        lo = [min(pos[i::3]) for i in range(3)]
        hi = [max(pos[i::3]) for i in range(3)]
        for data, kind in ((pos, "p"), (nor, "n")):
            off = len(buf)
            buf += struct.pack(f"<{len(data)}f", *data)
            views.append({"buffer": 0, "byteOffset": off, "byteLength": len(data) * 4, "target": 34962})
            acc = {"bufferView": len(views) - 1, "componentType": 5126, "count": count, "type": "VEC3"}
            if kind == "p":
                acc["min"], acc["max"] = lo, hi
            accessors.append(acc)
        mat = 1 if p["shape"] == "sphere" else 0
        meshes.append({"name": p["name"], "primitives": [{"attributes": {"POSITION": len(accessors) - 2, "NORMAL": len(accessors) - 1}, "material": mat}]})
        nodes.append({"name": p["name"], "mesh": len(meshes) - 1, "extras": {"region": rig.region_of[p.get("joint") or p["from"]]}})
    gltf = {
        "asset": {"version": "2.0", "generator": "export_blockout.py (ML2100 draft)"},
        "scene": 0,
        "scenes": [{"nodes": list(range(len(nodes)))}],
        "nodes": nodes,
        "meshes": meshes,
        "materials": [
            {"name": "body", "pbrMetallicRoughness": {"baseColorFactor": BODY, "metallicFactor": 0.35, "roughnessFactor": 0.7}},
            {"name": "joint", "pbrMetallicRoughness": {"baseColorFactor": JOINT, "metallicFactor": 0.35, "roughnessFactor": 0.7}},
        ],
        "accessors": accessors,
        "bufferViews": views,
        "buffers": [{"byteLength": len(buf), "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(buf)).decode()}],
    }
    out = HERE / "roster_meshes"
    out.mkdir(exist_ok=True)
    path = out / f"{slug}-blockout.gltf"
    path.write_text(json.dumps(gltf), encoding="utf-8")
    tri_total = sum(a["count"] for a in accessors[::2]) // 3
    print(f"{slug}: {len(nodes)} parts, {tri_total} triangles -> {path.relative_to(HERE.parent)}")


if __name__ == "__main__":
    for s in sys.argv[1:] or ["rhino_bastion", "panther_wraith", "forge_ape"]:
        export(s)
