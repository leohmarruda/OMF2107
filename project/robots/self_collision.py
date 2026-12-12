#!/usr/bin/env python3
"""Self-collision check for the three draft mechas: M1.24 gate G1 (draft, 2026-12-10).

Question: does any pose a mecha can take push one of its own hurtbox parts into another? Two sources of poses:

1. Authored motion: every stance pose (stand, crouch, air) and every move from its first to its last frame, sampled at
   SUBSTEPS points per frame (startup and recovery included, so the extension sweep is covered, unlike the contact
   probe, which samples active frames only).
2. Joint limits: from each stance pose, each pose key (a joint's primary axis and each `limits_extra` axis) is set to
   its min and to its max alone, and each joint with an extra axis is also set to the four corners of (primary, extra).
   This is the interpenetration check the proposed forward-swing limits need (06_THREE_MECHA_DATA_PACKAGE.md, Q2).

Which pairs are checked: all pairs of parts on the same mecha except
- adjacent pairs: the two parts share a joint, or a joint of one is the parent of a joint of the other (a limb's root
  segment against the body it hangs from, consecutive segments of one limb), which overlap by construction;
- pairs that already overlap in the rest pose (all keys 0): these are listed as `rest_overlap` and are not failures,
  but their depth is still tracked, and one that gets more than DEEPEN_TOL deeper than at rest is reported.

Geometry is the same as the contact probe: capsules, cylinders and spheres as swept spheres (radius may taper), boxes
axis-aligned at their joint (they do not turn with it). Depths are signed: negative margin = interpenetration in metres.
Capsule against box samples the segment at BOX_SAMPLES points (error <= segment length / BOX_SAMPLES / 2).

Not modelled: mesh skin (only the hurtbox parts), boxes turning with joints, combined extremes across different joints
other than the (primary, extra) corners, the sideways and yaw axes (left at rest by the moves).

Usage:
  python robots/self_collision.py            write roster_moves/self_collision.csv and print a summary
  python robots/self_collision.py --strict   exit 1 if any mecha fails the authored-motion part of the gate
"""
import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from contact_probe import SLUGS, load, seg_seg  # noqa: E402
from move_frames import parts_at, pose_at  # noqa: E402

SUBSTEPS = 4
BOX_SAMPLES = 24
PEN_TOL = 0.01      # metres of interpenetration ignored as numerical noise
DEEPEN_TOL = 0.05   # a rest-overlap pair reported only if it gets this much deeper than at rest


def signed_point_box(p, c, half):
    """Signed distance from a point to an axis-aligned box: positive outside, negative inside."""
    d = [abs(p[i] - c[i]) - half[i] for i in range(3)]
    outside = math.sqrt(sum(max(v, 0.0) ** 2 for v in d))
    inside = min(max(d[0], d[1], d[2]), 0.0)
    return outside + inside


def box_box(a, b):
    """Signed distance between two axis-aligned boxes: positive gap, or minus the smallest overlap depth."""
    d = [abs(a["center"][i] - b["center"][i]) - (a["half"][i] + b["half"][i]) for i in range(3)]
    if all(v < 0 for v in d):
        return max(d)
    return math.sqrt(sum(max(v, 0.0) ** 2 for v in d))


def capsule_box(cap, box):
    best = 1e9
    for i in range(BOX_SAMPLES + 1):
        t = i / BOX_SAMPLES
        p = [cap["a"][k] + (cap["b"][k] - cap["a"][k]) * t for k in range(3)]
        r = cap["ra"] + (cap["rb"] - cap["ra"]) * t
        best = min(best, signed_point_box(p, box["center"], box["half"]) - r)
    return best


def margin(p, q):
    """Signed clearance between two parts (metres); negative is interpenetration."""
    if p["kind"] == "box" and q["kind"] == "box":
        return box_box(p, q)
    if p["kind"] == "box":
        return capsule_box(q, p)
    if q["kind"] == "box":
        return capsule_box(p, q)
    # seg_seg gives t on the second segment only; taper on the first is taken at its nearer end radius bound
    d, t = seg_seg(p["a"], p["b"], q["a"], q["b"])
    _, s = seg_seg(q["a"], q["b"], p["a"], p["b"])
    rp = p["ra"] + (p["rb"] - p["ra"]) * s
    rq = q["ra"] + (q["rb"] - q["ra"]) * t
    return d - rp - rq


def part_joints(doc_part):
    if doc_part["shape"] in ("box", "sphere"):
        return {doc_part["joint"]}
    return {doc_part["from"], doc_part["to"]}


def adjacent(ja, jb, rig):
    if ja & jb:
        return True
    parent = {n: j["parent"] for n, j in rig.joints.items()}
    return any(parent.get(x) in jb for x in ja) or any(parent.get(y) in ja for y in jb)


def checked_pairs(doc, rig):
    """Index pairs to check, and their rest margins. Returns (pairs, rest_overlap_pairs, adjacent_count)."""
    js = [part_joints(p) for p in doc["parts"]]
    rest = parts_at(doc, rig, {})
    pairs, rest_overlap, n_adj = [], [], 0
    for i in range(len(rest)):
        for k in range(i + 1, len(rest)):
            if adjacent(js[i], js[k], rig):
                n_adj += 1
                continue
            m = margin(rest[i], rest[k])
            (rest_overlap if m < -PEN_TOL else pairs).append((i, k, m))
    return pairs, rest_overlap, n_adj


def limit_poses(rig, base):
    """(label, pose) for single-key extremes and (primary, extra) corners, starting from a stance pose."""
    out = []
    for n, j in rig.joints.items():
        keys = []
        if j.get("limits"):
            keys.append(n)
        keys += [f"{n}:{ex['axis']}" for ex in j.get("limits_extra", [])]
        for key in keys:
            lo, hi = rig.limits_of(key)
            for v, tag in ((lo, "min"), (hi, "max")):
                out.append((f"{key}={tag}", {**base, key: v}))
        if j.get("limits") and j.get("limits_extra"):
            plo, phi = rig.limits_of(n)
            for ex in j["limits_extra"]:
                ek = f"{n}:{ex['axis']}"
                for pv, pt in ((plo, "min"), (phi, "max")):
                    for ev, et in ((ex["min"], "min"), (ex["max"], "max")):
                        out.append((f"{n}={pt},{ek}={et}", {**base, n: pv, ek: ev}))
    return out


def scan(doc, rig, poses, pairs, rest_overlap):
    """Worst margin per pair over the given (label, pose) list. Returns list of findings."""
    worst = {}
    for label, pose in poses:
        parts = parts_at(doc, rig, pose)
        for i, k, rest_m in pairs:
            m = margin(parts[i], parts[k])
            if m < -PEN_TOL and m < worst.get((i, k), (0.0,))[0]:
                worst[(i, k)] = (m, label, rest_m, "new")
        for i, k, rest_m in rest_overlap:
            m = margin(parts[i], parts[k])
            if m < rest_m - DEEPEN_TOL and m < worst.get((i, k), (0.0,))[0]:
                worst[(i, k)] = (m, label, rest_m, "deeper")
    names = [p["name"] for p in doc["parts"]]
    return [{"part_a": names[i], "part_b": names[k], "depth_m": round(-m, 3), "rest_margin_m": round(rm, 3),
             "kind": kind, "worst_pose": label} for (i, k), (m, label, rm, kind) in sorted(worst.items(), key=lambda x: x[1][0])]


def authored_poses(mv):
    out = [(f"stance:{s}", v["pose"]) for s, v in mv["stances"].items()]
    for m in mv["moves"]:
        total = m["frames"]["total"]
        for step in range(total * SUBSTEPS + 1):
            f = step / SUBSTEPS
            out.append((f"{m['id']}@{f:g}", pose_at(m, f)))
    return out


def check(slug):
    doc, rig, mv = load(slug)
    pairs, rest_overlap, n_adj = checked_pairs(doc, rig)
    motion = scan(doc, rig, authored_poses(mv), pairs, rest_overlap)
    limits = []
    for s, v in mv["stances"].items():
        for f in scan(doc, rig, limit_poses(rig, v["pose"]), pairs, rest_overlap):
            limits.append({**f, "worst_pose": f"stance:{s} + {f['worst_pose']}"})
    # keep the worst limit finding per pair across the three stances
    best = {}
    for f in limits:
        key = (f["part_a"], f["part_b"])
        if key not in best or f["depth_m"] > best[key]["depth_m"]:
            best[key] = f
    names = [p["name"] for p in doc["parts"]]
    return {"slug": slug, "parts": len(doc["parts"]), "adjacent_skipped": n_adj, "pairs_checked": len(pairs),
            "rest_overlap": [(names[i], names[k], round(-m, 3)) for i, k, m in rest_overlap],
            "motion": motion, "limits": sorted(best.values(), key=lambda f: -f["depth_m"])}


COLS = ["mecha", "source", "kind", "part_a", "part_b", "depth_m", "rest_margin_m", "worst_pose"]


def main(argv):
    results = [check(s) for s in SLUGS]
    with open(HERE / "roster_moves" / "self_collision.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        for r in results:
            for src in ("motion", "limits"):
                for f in r[src]:
                    w.writerow({"mecha": r["slug"], "source": src, **f})
    failed = False
    for r in results:
        status = "PASS" if not r["motion"] else "FAIL"
        failed |= bool(r["motion"])
        print(f"{r['slug']}: {r['parts']} parts, {r['pairs_checked']} pairs checked, {r['adjacent_skipped']} adjacent skipped, "
              f"{len(r['rest_overlap'])} overlap at rest -> authored motion {status}, {len(r['motion'])} pair(s); "
              f"joint-limit extremes {len(r['limits'])} pair(s)")
        for a, b, d in r["rest_overlap"]:
            print(f"    rest overlap  {a} / {b}  {d} m")
        for f in r["motion"]:
            print(f"    motion  {f['part_a']} / {f['part_b']}  {f['depth_m']} m  ({f['kind']}, {f['worst_pose']})")
        for f in r["limits"][:8]:
            print(f"    limits  {f['part_a']} / {f['part_b']}  {f['depth_m']} m  ({f['kind']}, {f['worst_pose']})")
        if len(r["limits"]) > 8:
            print(f"    ... {len(r['limits']) - 8} more in the CSV")
    print("-> roster_moves/self_collision.csv")
    return 1 if (failed and "--strict" in argv) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
