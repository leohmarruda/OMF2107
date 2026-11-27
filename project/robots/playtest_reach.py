#!/usr/bin/env python3
"""Paper playtest: static reach matrix between mechas, using their rigs and the R03 region resolver.

For an attacker A and defender D standing on the floor facing each other at a given front-to-front gap (frontmost joints at rest, along z),
sample poses of A's striking chain inside its joint limits, take the tip positions, and ask the resolver which region of
D each tip is nearest to, counting only tips that actually touch D (within TOUCH metres of one of D's bones). The
result is the set of defender regions A can strike at each distance, plus the height band reached.

This is a reachability screen, not a fight simulation: no timing, no collision between the two bodies, one chain moved
at a time, defender in rest pose, tips only (not the whole limb), and joint limits are the design team's proposed
single-axis ranges. It answers "can A touch region R of D at all?", the question behind the audit's "no low-profile
immunity" and "reachability" gates.
"""
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from region_resolve import Rig, _dist_point_segment  # noqa: E402

TOUCH = 0.35  # metres: a tip within this distance of a defender bone counts as a contact (bone radius stand-in)
STEPS = 5

# striking chains per mecha: the joints that move and the tip joints (names from the rig files)
CHAINS = {
    "rhino_bastion": {
        "forelimb_L": (["front_root_-1", "front_knee_-1", "front_foot_-1"], ["front_foot_-1"]),
        "forelimb_R": (["front_root_+1", "front_knee_+1", "front_foot_+1"], ["front_foot_+1"]),
        "ram": (["neck", "head"], ["ram_tip"]),
    },
    "panther_wraith": {
        "blade_arm_L": (["shoulder_-1", "elbow_-1", "wrist_-1", "blade_-1"], ["blade_-1"]),
        "blade_arm_R": (["shoulder_+1", "elbow_+1", "wrist_+1", "blade_+1"], ["blade_+1"]),
        "kick_L": (["hip_-1", "knee_-1", "ankle_-1"], ["toe_-1"]),
    },
    "forge_ape": {
        "arm_L": (["shoulder_-1", "elbow_-1", "wrist_-1"], ["wrist_-1"]),
        "arm_R": (["shoulder_+1", "elbow_+1", "wrist_+1"], ["wrist_+1"]),
        "kick_L": (["hip_-1", "knee_-1", "ankle_-1"], ["toe_-1"]),
    },
}


def load(slug):
    return Rig.load(HERE / "roster_rigs" / f"{slug}.rig.json")


def shift(rig_pos, dz):
    return {k: (v[0], v[1], v[2] + dz) for k, v in rig_pos.items()}


def sample_poses(rig, joints):
    grids = []
    for n in joints:
        lim = rig.joints[n].get("limits")
        if not lim or lim.get("continuous"):
            grids.append([0.0])
            continue
        grids.append([lim["min"] + (lim["max"] - lim["min"]) * i / (STEPS - 1) for i in range(STEPS)])
    for combo in itertools.product(*grids):
        yield dict(zip(joints, combo))


def reach(attacker, defender, distance):
    """Regions of the defender the attacker's chains can touch. The attacker faces +z of its own frame mirrored:
    both rigs face -z, so the defender is placed in front of the attacker (more negative z) and turned around."""
    a, d = load(attacker), load(defender)
    out = {}
    # defender: rotate 180 degrees about y (it faces the attacker) and place `distance` in front (-z) of the attacker
    dpos = d.world()
    # `distance` is the gap between the two frontmost joints at rest (0 = touching), so bodies never overlap
    front_a = min(v[2] for v in a.world().values())
    front_d = min(v[2] for v in dpos.values())
    offset = front_a - distance - abs(front_d)
    dpos = {k: (-v[0], v[1], -v[2] + offset) for k, v in dpos.items()}
    dbones = []
    for n, kids in d.children.items():
        if n == "root":
            continue
        if kids:
            dbones += [(n, dpos[n], dpos[k]) for k in kids]
        else:
            dbones.append((n, dpos[n], dpos[n]))
    for chain, (joints, tips) in CHAINS[attacker].items():
        regions, heights = set(), []
        for pose in sample_poses(a, joints):
            w = a.world(pose)
            for t in tips:
                p = w[t]
                best = None
                for n, s, e in dbones:
                    dd = _dist_point_segment(p, s, e)
                    key = (round(dd, 6), -d.depth[n])
                    if best is None or key < best[0]:
                        best = (key, n, dd)
                _, n, dd = best
                if dd <= TOUCH:
                    regions.add(d.region_of[n])
                    heights.append(round(p[1], 2))
        out[chain] = (sorted(regions), (min(heights), max(heights)) if heights else None)
    return out


def envelope(slug):
    """Per striking chain: tip height band and forward reach (metres in front of the root) over the sampled poses."""
    a = load(slug)
    out = {}
    for chain, (joints, tips) in CHAINS[slug].items():
        ys, zs = [], []
        for pose in sample_poses(a, joints):
            w = a.world(pose)
            for tp in tips:
                ys.append(w[tp][1])
                zs.append(-w[tp][2])
        out[chain] = (min(ys), max(ys), max(zs))
    return out


def region_bands(slug):
    """Height band of each target region from its joints' rest pivots, padded by the touch radius."""
    d = load(slug)
    w = d.world()
    bands = {}
    for n, r in d.region_of.items():
        if n == "root":
            continue
        y = w[n][1]
        lo, hi = bands.get(r, (y, y))
        bands[r] = (min(lo, y), max(hi, y))
    return {r: (max(0.0, lo - TOUCH), hi + TOUCH) for r, (lo, hi) in bands.items()}


def main():
    mechas = ["rhino_bastion", "panther_wraith", "forge_ape"]
    if "--pairwise" in sys.argv:
        return pairwise(mechas)
    print("Strike envelope per chain (rest-frame, one chain posed at a time, tips only)\n")
    print("| Mecha | Chain | Tip height (m) | Forward reach from root (m) |\n|---|---|---|---|")
    env = {m: envelope(m) for m in mechas}
    for m in mechas:
        for chain, (lo, hi, fwd) in env[m].items():
            print(f"| {m} | {chain} | {lo:.2f} to {hi:.2f} | {fwd:.2f} |")
    print("\nRegion height bands (joint pivots, padded 0.35 m)\n")
    bands = {m: region_bands(m) for m in mechas}
    for m in mechas:
        print(f"{m}: " + ", ".join(f"{r} {lo:.2f}-{hi:.2f}" for r, (lo, hi) in sorted(bands[m].items())))
    print("\nHeight coverage: defender regions whose band overlaps the attacker's tip band (height only, ignores gap)\n")
    print("| Attacker | Defender | Chain | Regions reachable by height | Missing |\n|---|---|---|---|---|")
    for a in mechas:
        for d in mechas:
            if a == d:
                continue
            covered_all = set()
            for chain, (lo, hi, _) in env[a].items():
                regs = sorted(r for r, (blo, bhi) in bands[d].items() if lo <= bhi and hi >= blo)
                covered_all.update(regs)
                print(f"| {a} | {d} | {chain} | {', '.join(regs) or 'none'} | |")
            print(f"| {a} | {d} | **all chains** | {', '.join(sorted(covered_all))} | {', '.join(sorted(set(bands[d]) - covered_all)) or 'none'} |")


def pairwise(mechas):
    mechas = ["rhino_bastion", "panther_wraith", "forge_ape"]
    distances = (0.0, 0.5, 1.0, 2.0)
    lines = ["| Attacker | Defender | Front gap (m) | Chain | Regions it can touch | Tip height band (m) |", "|---|---|---|---|---|---|"]
    summary = {}
    for a in mechas:
        for dfn in mechas:
            if a == dfn:
                continue
            for dist in distances:
                for chain, (regions, band) in reach(a, dfn, dist).items():
                    lines.append(f"| {a} | {dfn} | {dist:.1f} | {chain} | {', '.join(regions) or 'none'} | {band[0]} to {band[1]} |" if band else
                                 f"| {a} | {dfn} | {dist:.1f} | {chain} | none | - |")
                    summary.setdefault((a, dfn), set()).update(regions)
    print("\n".join(lines))
    print()
    for (a, dfn), regs in sorted(summary.items()):
        missing = {"arms", "legs", "torso", "head"} - regs
        print(f"{a} vs {dfn}: can touch {sorted(regs)}; cannot touch {sorted(missing) or 'nothing missing'}")


if __name__ == "__main__":
    main()
