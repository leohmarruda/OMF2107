#!/usr/bin/env python3
"""3D swept contact probe between the three draft mechas, plus golden fixtures (draft, 2026-11-27).

Answers design-team M1.24 items 1, 4 and 6 for the project's side: world-space shapes at every sampled frame, root motion
included, true 3D overlap (sideways separation counts), sub-frame sampling with a reported error bound, and fixed
expected results (golden fixtures) for a regression test.

What it does: for each attacker move, sample the hitbox capsules at SUBSTEPS points inside every active frame (poses
interpolated between keyframes, root travel included). Place the defender facing the attacker so the standing pushbox
surfaces are `gap` metres apart, in the defender's stand, crouch or air stance pose, static. A contact is a hitbox
capsule closer to a defender part than the two radii; the struck part decides the region (approved rule), the hitbox
carries its own guard class.

What it does not do: move or react the defender (no pushback, guard, hitstop, evade or armour), turn boxes with their
joints, apply damage, or check self-collision. Results are geometry facts, not balance.

Usage:
  python robots/contact_probe.py                 write roster_moves/contact_matrix_3d.csv and print a summary
  python robots/contact_probe.py --write-fixtures   also rewrite roster_moves/golden_fixtures.json
"""
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from move_frames import hitboxes_at, parts_at  # noqa: E402
from region_resolve import Rig  # noqa: E402

SLUGS = ["rhino_bastion", "panther_wraith", "forge_ape"]
GAPS = [0.0, 0.25, 0.5, 1.0]
STANCES = ["stand", "crouch", "air"]
SUBSTEPS = 4
BOX_SAMPLES = 24


def load(slug):
    doc = json.loads((HERE / "roster_rigs" / f"{slug}.rig.json").read_text(encoding="utf-8"))
    mv = json.loads((HERE / "roster_moves" / f"{slug}.moves.json").read_text(encoding="utf-8"))
    return doc, Rig(doc), mv


def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def seg_seg(p1, q1, p2, q2):
    """Closest distance between segments p1q1 and p2q2 and the parameter t on the second (Ericson, Real-Time Collision Detection)."""
    d1, d2, r = sub(q1, p1), sub(q2, p2), sub(p1, p2)
    a, e, f = dot(d1, d1), dot(d2, d2), dot(d2, r)
    eps = 1e-12
    if a <= eps and e <= eps:
        s = t = 0.0
    elif a <= eps:
        s, t = 0.0, max(0.0, min(1.0, f / e))
    else:
        c = dot(d1, r)
        if e <= eps:
            t, s = 0.0, max(0.0, min(1.0, -c / a))
        else:
            b = dot(d1, d2)
            den = a * e - b * b
            s = max(0.0, min(1.0, (b * f - c * e) / den)) if den > eps else 0.0
            t = (b * s + f) / e
            if t < 0.0:
                t, s = 0.0, max(0.0, min(1.0, -c / a))
            elif t > 1.0:
                t, s = 1.0, max(0.0, min(1.0, (b - c) / a))
    c1 = [p1[i] + d1[i] * s for i in range(3)]
    c2 = [p2[i] + d2[i] * t for i in range(3)]
    return math.dist(c1, c2), t


def point_box(p, c, half):
    d = [max(abs(p[i] - c[i]) - half[i], 0.0) for i in range(3)]
    return math.sqrt(sum(v * v for v in d))


def hit_vs_part(h, part):
    """Margin (metres): distance between the hit capsule and the part minus the radii. <= 0 is a contact."""
    if part["kind"] == "box":
        best = 1e9
        for i in range(BOX_SAMPLES + 1):
            t = i / BOX_SAMPLES
            p = [h["from"][k] + (h["to"][k] - h["from"][k]) * t for k in range(3)]
            best = min(best, point_box(p, part["center"], part["half"]))
        return best - h["radius"]
    d, t = seg_seg(h["from"], h["to"], part["a"], part["b"])
    return d - h["radius"] - (part["ra"] + (part["rb"] - part["ra"]) * t)


def place_defender(parts, z0):
    """Turn the defender to face the attacker (x -> -x, z -> -z) and move it to root z = z0."""
    def tp(p):
        return [-p[0], p[1], -p[2] + z0]
    out = []
    for p in parts:
        q = dict(p)
        for k in ("a", "b", "center"):
            if k in q:
                q[k] = tp(q[k])
        out.append(q)
    return out


def attacker_samples(rig, move):
    """Hitbox capsules at SUBSTEPS points in every active frame, plus the largest step a hitbox end moves between samples."""
    f = move["frames"]
    samples, prev, max_step = [], None, 0.0
    for fr in range(f["startup"] + 1, f["startup"] + f["active"] + 1):
        for k in range(SUBSTEPS):
            ff = fr - 1 + (k + 1) / SUBSTEPS
            hbs = hitboxes_at(rig, move, ff)
            samples.append((ff, hbs))
            if prev is not None:
                for a, b in zip(prev, hbs):
                    max_step = max(max_step, math.dist(a["to"], b["to"]), math.dist(a["from"], b["from"]))
            prev = hbs
    return samples, max_step


def run_case(samples, max_step, dparts, hit_radius_min):
    """First contact in time order; returns dict. Ties on the same sample go to the smallest margin."""
    first = None
    touched = []
    for ff, hbs in samples:
        for hi, h in enumerate(hbs):
            for p in dparts:
                m = hit_vs_part(h, p)
                if m <= 0:
                    touched.append((ff, hi, p, h, m))
        if touched and first is None:
            first = min((t for t in touched if t[0] == ff), key=lambda t: t[4])
    if not touched:
        return {"contact": False}
    ff, hi, p, h, m = first
    thinnest = min((2 * min(q["half"]) if q["kind"] == "box" else 2 * min(q["ra"], q["rb"])) for q in dparts)
    return {
        "contact": True,
        "first_frame": round(ff, 2),
        "struck_part": p["name"],
        "struck_region": p["region"],
        "hitbox_guard": h["guard"],
        "hitbox_index": hi,
        "margin_m": round(m, 3),
        "regions_touched": sorted({t[2]["region"] for t in touched}),
        "guards_touched": sorted({t[3]["guard"] for t in touched}),
        "max_step_m": round(max_step, 3),
        "tunnel_risk": max_step > thinnest + 2 * hit_radius_min,
    }


def build_cases():
    data = {s: load(s) for s in SLUGS}
    cache_samples = {}
    for s in SLUGS:
        doc, rig, mv = data[s]
        for m in mv["moves"]:
            cache_samples[(s, m["id"])] = attacker_samples(rig, m) + (min(h["radius"] for h in m["hitboxes"]),)
    rows = []
    for a in SLUGS:
        adoc, arig, amv = data[a]
        a_front = adoc["pushboxes"]["stand"]["front"]
        for d in SLUGS:
            if d == a:
                continue
            ddoc, drig, dmv = data[d]
            d_front = ddoc["pushboxes"]["stand"]["front"]
            for st in STANCES:
                dparts0 = parts_at(ddoc, drig, dmv["stances"][st]["pose"])
                for gap in GAPS:
                    z0 = a_front - gap - abs(d_front)
                    dparts = place_defender(dparts0, z0)
                    for m in amv["moves"]:
                        samples, step, rmin = cache_samples[(a, m["id"])]
                        r = run_case(samples, step, dparts, rmin)
                        rows.append({"attacker": a, "defender": d, "defender_stance": st, "gap_m": gap,
                                     "move": m["id"], "attacker_stance": m["stance"], **r})
    return rows


COLS = ["attacker", "defender", "defender_stance", "gap_m", "move", "attacker_stance", "contact", "first_frame", "struck_part",
        "struck_region", "hitbox_guard", "hitbox_index", "margin_m", "regions_touched", "guards_touched", "max_step_m", "tunnel_risk"]


def pick_fixtures(rows):
    """Three fixtures per directed pair, chosen by fixed rules so the file is reproducible: a contact (gap 0.5, stand), a
    whiff (gap 1.0, stand), and a guard/region case where the struck region is not what the guard class suggests
    (low -> legs, high -> head, mid -> arms or torso); falls back to any contact against a crouching defender."""
    naive = {"low": {"legs"}, "mid": {"arms", "torso"}, "high": {"head"}}
    out = []
    for a in SLUGS:
        for d in SLUGS:
            if a == d:
                continue
            pair = [r for r in rows if r["attacker"] == a and r["defender"] == d]
            contact = next((r for r in pair if r["contact"] and r["gap_m"] == 0.5 and r["defender_stance"] == "stand"), None)
            whiff = next((r for r in pair if not r["contact"] and r["gap_m"] == 1.0 and r["defender_stance"] == "stand"), None)
            guard = next((r for r in pair if r["contact"] and r["defender_stance"] == "stand" and r["struck_region"] not in naive[r["hitbox_guard"]]), None)
            if guard is None:
                guard = next((r for r in pair if r["contact"] and r["defender_stance"] == "crouch"), None)
            for kind, r in (("contact", contact), ("whiff", whiff), ("guard_region", guard)):
                if r is not None:
                    out.append({"kind": kind, **{k: r[k] for k in COLS if k in r}})
    return out


def main(argv):
    rows = build_cases()
    out = HERE / "roster_moves"
    with open(out / "contact_matrix_3d.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            r = dict(r)
            for k in ("regions_touched", "guards_touched"):
                if k in r:
                    r[k] = ";".join(r[k])
            w.writerow(r)
    n = len(rows)
    c = sum(r["contact"] for r in rows)
    risky = sum(1 for r in rows if r.get("tunnel_risk"))
    print(f"{n} cases, {c} with contact, {risky} flagged tunnel_risk -> roster_moves/contact_matrix_3d.csv")
    for st in STANCES:
        sel = [r for r in rows if r["defender_stance"] == st]
        print(f"  defender {st}: {sum(r['contact'] for r in sel)}/{len(sel)} contacts")
    if "--write-fixtures" in argv:
        fx = pick_fixtures(rows)
        (out / "golden_fixtures.json").write_text(json.dumps({
            "note": "DRAFT golden fixtures (project proposal, 2026-11-27). Geometry facts from contact_probe.py with a static defender; not balance and not guard results. Regenerate with --write-fixtures after any change to rigs or moves, and review the diff.",
            "substeps_per_frame": SUBSTEPS,
            "fixtures": fx}, indent=2) + "\n", encoding="utf-8")
        print(f"{len(fx)} golden fixtures -> roster_moves/golden_fixtures.json")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
