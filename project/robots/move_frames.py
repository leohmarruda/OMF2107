#!/usr/bin/env python3
"""Per-frame sampling of a move: the pose, the root, the hitbox and the hurtbox parts at any frame (draft, 2026-11-27).

A move's keyframes are full poses; between two keyframes every pose key is blended in a straight line (a key missing
from a keyframe is 0, which is the rest value for joints and for translate:x|y|z). Forward kinematics of the blended
pose gives the world position of every joint, including the root travel in translate:z.

Parts are placed as authored: capsules and cylinders follow their two joints, spheres follow their joint, boxes follow
their joint's position but stay axis-aligned (they do not turn with the joint).

Usage as a module: pose_at(move, frame), hitboxes_at(rig, move, frame), parts_at(rig_doc, rig, pose)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from region_resolve import Rig  # noqa: E402


def pose_at(move, frame):
    """Blended full pose at a (possibly fractional) frame; clamped to the first and last keyframe."""
    ks = move["keyframes"]
    if frame <= ks[0]["frame"]:
        return dict(ks[0]["pose"])
    if frame >= ks[-1]["frame"]:
        return dict(ks[-1]["pose"])
    for a, b in zip(ks, ks[1:]):
        if a["frame"] <= frame <= b["frame"]:
            if b["frame"] == a["frame"]:
                return dict(b["pose"])
            t = (frame - a["frame"]) / (b["frame"] - a["frame"])
            keys = set(a["pose"]) | set(b["pose"])
            return {k: a["pose"].get(k, 0.0) + (b["pose"].get(k, 0.0) - a["pose"].get(k, 0.0)) * t for k in keys}
    return dict(ks[-1]["pose"])


def is_active(move, frame):
    """True while a hitbox is live: frames startup + 1 to startup + active (a fractional frame counts if it is inside
    the half-open span that starts at the end of startup and ends at the end of the last active frame)."""
    f = move["frames"]
    return f["startup"] < frame <= f["startup"] + f["active"]


def hitboxes_at(rig, move, frame):
    """Live hitboxes at a frame as dicts: shape, from, to (world points), radius, guard, striking_part_region."""
    if not is_active(move, frame):
        return []
    w = rig.world(pose_at(move, frame))
    out = []
    for h in move["hitboxes"]:
        a = w[h.get("from", h.get("joint"))]
        b = w[h.get("to", h.get("joint"))]
        out.append({"shape": h["shape"], "from": a, "to": b, "radius": h["radius"], "guard": h["guard"],
                    "striking_part_region": h["striking_part_region"]})
    return out


def parts_at(rig_doc, rig, pose):
    """Hurtbox parts in the world under a pose: list of dicts with name, region, kind and geometry."""
    w = rig.world(pose)
    out = []
    for p in rig_doc.get("parts", []):
        j = p.get("joint") or p["from"]
        item = {"name": p["name"], "region": rig.region_of[j], "kind": p["shape"], "joint": j}
        if p["shape"] == "box":
            c = [w[p["joint"]][i] + p["offset"][i] for i in range(3)]
            item.update(center=c, half=[s / 2 for s in p["size"]])
        elif p["shape"] == "sphere":
            c = [w[p["joint"]][i] + p["offset"][i] for i in range(3)]
            item.update(a=c, b=c, ra=p["radius"], rb=p["radius"])
        else:
            item.update(a=w[p["from"]], b=w[p["to"]], ra=p["radius"], rb=p.get("radius_to", p["radius"]))
        out.append(item)
    return out
