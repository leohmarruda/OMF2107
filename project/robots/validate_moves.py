#!/usr/bin/env python3
"""Validate roster_moves/*.moves.json against their rigs (parts, pushboxes and move timelines, draft 2026-11-26).

Usage: python robots/validate_moves.py [moves.json ...]    (default: every file in robots/roster_moves/)

Errors (exit 1):
- a move set that lacks any of the 16 required moves (12 normals, grab, three special families)
- frame counts that do not add up, keyframes out of order, a pose naming an unknown joint or going outside its limits
- a hitbox whose stored world position differs from forward kinematics at the active pose, or whose active frames are
  not startup + 1 to startup + active
- a part naming an unknown joint, a zero or negative size, or a pushbox that is not front <= 0 <= back
- no low, no high or no anti-air move in the set (geometry rule: every anatomy needs all three answers)
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from jsonschema import Draft202012Validator  # noqa: E402

from region_resolve import Rig  # noqa: E402

REQUIRED = [f"{p}{b}" for p in ("", "c", "a") for b in ("S1", "S2", "C1", "C2")] + [
    "GRAB", "SP1_signature", "SP2_offensive", "SP3_mobility_control"]
TOL = 0.01


def check(rig_doc, moves_doc, label):
    errors = []
    schema = json.loads((HERE / "rig.schema.json").read_text(encoding="utf-8"))
    for e in Draft202012Validator(schema).iter_errors(rig_doc):
        errors.append(f"rig schema: {'/'.join(str(p) for p in e.absolute_path)}: {e.message}")
    rig = Rig(rig_doc)

    for p in rig_doc.get("parts", []):
        for k in ("joint", "from", "to"):
            if k in p and p[k] not in rig.joints:
                errors.append(f"part {p['name']}: unknown joint {p[k]}")
        if p["shape"] == "box" and not all(s > 0 for s in p.get("size", [])):
            errors.append(f"part {p['name']}: box size must be positive")
        if p["shape"] == "box" and "joint" not in p:
            errors.append(f"part {p['name']}: box needs a joint")
        if p["shape"] in ("capsule", "cylinder") and not ("from" in p and "to" in p):
            errors.append(f"part {p['name']}: {p['shape']} needs 'from' and 'to'")
    for st, pb in (rig_doc.get("pushboxes") or {}).items():
        if st != "note" and not (pb["front"] <= 0 <= pb["back"]):
            errors.append(f"pushbox {st}: front must be <= 0 and back >= 0")
    regions_with_part = {rig.region_of[p.get("joint") or p["from"]] for p in rig_doc.get("parts", []) if (p.get("joint") or p.get("from")) in rig.region_of}
    for r in ("arms", "legs", "torso", "head"):
        if rig_doc.get("parts") and r not in regions_with_part:
            errors.append(f"no hurtbox part in region {r}")

    moves = moves_doc.get("moves", [])
    ids = [m["id"] for m in moves]
    for need in REQUIRED:
        if need not in ids:
            errors.append(f"missing move {need}")
    for dup in {i for i in ids if ids.count(i) > 1}:
        errors.append(f"duplicate move {dup}")
    guards = set()
    anti_air = False
    for m in moves:
        mid = m["id"]
        f = m["frames"]
        if f["startup"] < 1 or f["active"] < 1 or f["recovery"] < 1:
            errors.append(f"{mid}: startup, active and recovery must each be at least 1 frame")
        if f["total"] != f["startup"] + f["active"] + f["recovery"]:
            errors.append(f"{mid}: total frames do not add up")
        for h in m["hitboxes"]:
            if h.get("guard") not in ("low", "mid", "high"):
                errors.append(f"{mid}: every hitbox needs its own guard class (low, mid or high)")
            guards.add(h.get("guard"))
        if sorted({h.get("guard") for h in m["hitboxes"]}, key=str) != sorted(m.get("guards", []), key=str):
            errors.append(f"{mid}: 'guards' does not match the hitbox guard classes")
        anti_air = anti_air or bool(m.get("anti_air"))
        last = -1
        for k in m["keyframes"]:
            if k["frame"] < last:
                errors.append(f"{mid}: keyframes out of order")
            last = k["frame"]
            for j, a in k["pose"].items():
                lim = rig.limits_of(j)  # 'joint' or 'joint:axis' for an extra axis
                if j.partition(":")[0] not in rig.joints and not j.startswith("translate:"):
                    errors.append(f"{mid}: unknown joint {j} in pose")
                    continue
                if lim is None:
                    errors.append(f"{mid}: {j} has no such axis")
                elif a < lim[0] - 1e-4 or a > lim[1] + 1e-4:
                    errors.append(f"{mid}: {j} angle {a} outside its limits")
        if m["keyframes"][-1]["frame"] != f["total"]:
            errors.append(f"{mid}: last keyframe is not at the total frame")
        act = next((k["pose"] for k in m["keyframes"] if k["frame"] == f["startup"]), None)
        if act is None:
            errors.append(f"{mid}: no keyframe at the end of startup")
            continue
        w = rig.world(act)
        last = next((k["pose"] for k in m["keyframes"] if k["frame"] == f["startup"] + f["active"]), None)
        w_last = rig.world(last) if last is not None else w
        if last is None:
            errors.append(f"{mid}: no keyframe at the end of the active frames")
        for h in m["hitboxes"]:
            if "world_at_last_active" in h:
                for end, joint in (("from", h.get("from", h.get("joint"))), ("to", h.get("to", h.get("joint")))):
                    if math.dist(w_last[joint], h["world_at_last_active"][end]) > TOL:
                        errors.append(f"{mid}: hitbox {end} at the last active frame differs from forward kinematics")
            if h["active_frames"] != [f["startup"] + 1, f["startup"] + f["active"]]:
                errors.append(f"{mid}: hitbox active frames do not match the timing")
            for end, joint in (("from", h.get("from", h.get("joint"))), ("to", h.get("to", h.get("joint")))):
                pos = w[joint]
                if math.dist(pos, h["world_at_active"][end]) > TOL:
                    errors.append(f"{mid}: hitbox {end} differs from forward kinematics at the active pose")
    for need, ok in (("low", "low" in guards), ("high", "high" in guards), ("anti-air", anti_air)):
        if not ok:
            errors.append(f"no {need} move in the set")
    return errors


def main(argv):
    paths = [Path(a) for a in argv] or sorted((HERE / "roster_moves").glob("*.moves.json"))
    bad = 0
    for p in paths:
        md = json.loads(p.read_text(encoding="utf-8"))
        rd = json.loads((HERE / md["rig"]).read_text(encoding="utf-8"))
        errs = check(rd, md, p.name)
        print(f"{p.name}: {'OK' if not errs else str(len(errs)) + ' error(s)'} ({len(md['moves'])} moves)")
        for e in errs:
            print("  " + e)
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
