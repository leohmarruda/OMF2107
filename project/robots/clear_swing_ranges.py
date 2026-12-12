#!/usr/bin/env python3
"""Largest forward-swing (limits_extra x) range that stays free of self-collision, per joint (gate G1, 2026-12-10).

For each joint with an extra x axis: from the standing pose, sweep the x axis outward from 0 in STEP increments,
separately towards the min and the max, and stop before the first value where the swept limb (the parts the joint moves)
meets a body part (a part in the torso or head region) in a way self_collision.py counts: a new overlap, or one more
than DEEPEN_TOL deeper than at rest. The clear range is the intersection over the two sides of the body (the proposal is
one range per joint name, mirrored).

This is a mechanical-stop criterion: where the limb hits the body. Limb against limb (a thigh against a hanging arm) is
a coordination problem the animation solves, and author_three_mechas.py rejects any move or stance where it happens;
self_collision.py still reports those corners for information.

Usage: python robots/clear_swing_ranges.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import self_collision as sc  # noqa: E402

STEP = 0.05


def base_name(n):
    return n[:-3] if n.endswith(("_-1", "_+1")) else n


def clear_ranges(slug):
    doc, rig, mv = sc.load(slug)
    pairs, rest_overlap, _ = sc.checked_pairs(doc, rig)
    pj = [sc.part_joints(p) for p in doc["parts"]]
    body = [all(rig.region_of[j] in ("torso", "head") for j in js) for js in pj]
    out = {}
    for n, j in rig.joints.items():
        for ex in j.get("limits_extra", []):
            if ex["axis"] != "x":
                continue
            key = f"{n}:x"
            down, todo = set(), [n]
            while todo:
                for c in rig.children[todo.pop()]:
                    down.add(c)
                    todo.append(c)
            limb = [bool(js & down) for js in pj]
            sel = lambda lst: [t for t in lst if (limb[t[0]] and body[t[1]]) or (limb[t[1]] and body[t[0]])]
            pp, ro = sel(pairs), sel(rest_overlap)
            lo_c, hi_c = ex["min"], ex["max"]
            for sign, limit in ((-1, ex["min"]), (1, ex["max"])):
                a, last = 0.0, 0.0
                while (limit - a) * sign > 1e-9:
                    a = min(a + STEP, limit) if sign > 0 else max(a - STEP, limit)
                    if sc.scan(doc, rig, [("", {key: a})], pp, ro):
                        break
                    last = a
                if sign < 0:
                    lo_c = last
                else:
                    hi_c = last
            name = base_name(n)
            prev = out.get(name, (ex["min"], ex["max"], ex["min"], ex["max"]))
            out[name] = (ex["min"], ex["max"], max(prev[2], lo_c), min(prev[3], hi_c))
    return out


def main():
    for slug in sc.SLUGS:
        for name, (lo, hi, clo, chi) in clear_ranges(slug).items():
            print(f"{slug} {name}:x proposed {lo} to {hi} rad, clear {round(clo, 2)} to {round(chi, 2)} rad")
    return 0


if __name__ == "__main__":
    sys.exit(main())
