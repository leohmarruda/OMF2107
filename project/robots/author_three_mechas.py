#!/usr/bin/env python3
"""Author the first-draft volumes and move timelines for Rhino Bastion, Panther Wraith and Forge Ape.

DRAFT PROPOSAL, written by the project for the design team to correct. None of these numbers is approved and none comes
from the original game's files. The rigs are the design team's seed rigs (proposed, not approved).

Writes (all generated; edit this file and run it again, do not hand-edit the outputs):
  roster_rigs/<slug>.rig.json   adds "parts" (mesh primitives that double as hurtboxes), "pushboxes", "mesh_dimensions"
  roster_moves/<slug>.moves.json  16 moves each: timing in frames, guard class, keyframed pose timeline, hitboxes

Poses are found by a grid search inside the rig's joint limits (single-axis joints, so the reach is what the seed rig
allows, no more): for each striking chain, the pose that reaches furthest forward while the tip stays inside the move's
height band. A move whose band the rig cannot reach stops the script with an error, which is a finding for the design team.

Usage: python robots/author_three_mechas.py
"""
import itertools
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from region_resolve import Rig  # noqa: E402

FPS = 60  # proposal: frame timing is in 1/60 s; to confirm with the engine tick rate (R24)
STEPS = 8

SPECIAL_INPUTS = {
    "SP1_signature": "Down + S1 + S2",
    "SP2_offensive": "Down, Down-Forward, Forward + S1 or S2",
    "SP3_mobility_control": "Down, Down-Back, Back + C1 or C2",
}
BUTTON_NAMES = {"S1": "light punch", "S2": "strong punch", "C1": "light kick", "C2": "strong kick"}

# ---------------------------------------------------------------------------------------------------------------------
# Per-mecha data
# ---------------------------------------------------------------------------------------------------------------------
# chains: key -> joints that move, tip joint, kind (upper = follows a crouch, lower = legs stay on the floor), hit radius
# moves: (id, name, button, stance, [(chain, (y_lo, y_hi)), ...], guard, (startup, active, recovery), subtypes, extras)
LIGHT = None

MECHAS = {
    "rhino_bastion": {
        "title": "Rhino Bastion",
        "extra_axes_x": {"front_root": (-0.5, 1.0), "rear_root": (-0.5, 1.0)},
        "legs": [dict(hip=f"{p}_root_{s}", knee=f"{p}_knee_{s}", foot=f"{p}_foot_{s}", plant=f"{p}_foot_{s}") for p in ("front", "rear") for s in ("-1", "+1")],
        "crouch_drop": 0.22,
        "air_lift": 0.80,
        "chains": {
            "forelimb_L": dict(joints=["front_root_-1", "front_knee_-1", "front_foot_-1"], tip="front_foot_-1", kind="lower", radius=0.22),
            "forelimb_R": dict(joints=["front_root_+1", "front_knee_+1", "front_foot_+1"], tip="front_foot_+1", kind="lower", radius=0.22),
            "ram": dict(joints=["neck", "head"], tip="ram_tip", kind="upper", radius=0.25),
        },
        "moves": [
            ("S1", "Foreleg swipe", "S1", "stand", [("forelimb_L", (0.05, 0.60))], "low", (7, 3, 11), ["impact"], {}),
            ("S2", "Ram butt", "S2", "stand", [("ram", (1.40, 1.90))], "mid", (14, 4, 22), ["impact", "concussive"], {}),
            ("C1", "Hoof stomp", "C1", "stand", [("forelimb_R", (0.00, 0.35))], "low", (8, 3, 12), ["impact"], {}),
            ("C2", "Horn lift", "C2", "stand", [("ram", (1.90, 2.37))], "high", (16, 5, 26), ["concussive"], {"anti_air": True}),
            ("cS1", "Crouching swipe", "S1", "crouch", [("forelimb_L", (0.05, 0.45))], "low", (7, 3, 11), ["impact"], {}),
            ("cS2", "Low ram", "S2", "crouch", [("ram", (1.05, 1.50))], "mid", (14, 4, 22), ["impact", "concussive"], {}),
            ("cC1", "Hoof sweep", "C1", "crouch", [("forelimb_R", (0.00, 0.30))], "low", (8, 3, 12), ["impact"], {}),
            ("cC2", "Rising horn", "C2", "crouch", [("ram", (1.50, 2.00))], "high", (15, 5, 24), ["concussive"], {"anti_air": True}),
            ("aS1", "Air foreleg", "S1", "air", [("forelimb_L", (0.80, 1.40))], "mid", (7, 4, 12), ["impact"], {}),
            ("aS2", "Air ram", "S2", "air", [("ram", (2.20, 2.80))], "high", (12, 5, 20), ["impact"], {}),
            ("aC1", "Air stomp", "C1", "air", [("forelimb_R", (0.80, 1.20))], "mid", (8, 4, 14), ["impact"], {}),
            ("aC2", "Diving horn", "C2", "air", [("ram", (2.10, 2.50))], "high", (14, 6, 24), ["concussive"], {}),
            ("GRAB", "Horn hook", "S1+C1", "stand", [("ram", (1.40, 1.90))], "mid", (8, 3, 28), [], {"grab": True, "radius": 0.50}),
            ("SP1_signature", "Bulwark slam", "S1+S2", "stand", [("ram", (1.90, 2.37), "high"), ("forelimb_L", (0.05, 0.50), "low"), ("forelimb_R", (0.05, 0.50), "low")], "high", (20, 6, 32), ["impact", "concussive"],
             {"notes": "Signature technique. Per-hitbox guard: the ram is high, the forelimbs are low. Shield trait: draft idea only, the shield is a guard state, not part of this move."}),
            ("SP2_offensive", "Ram charge", "S1 or S2", "stand", [("ram", (1.40, 1.90))], "mid", (18, 10, 30), ["impact", "concussive"], {"travel_m": 2.5}),
            ("SP3_mobility_control", "Quake stomp", "C1 or C2", "stand", [("forelimb_L", (0.00, 0.30)), ("forelimb_R", (0.00, 0.30))], "low", (22, 4, 34), ["impact"],
             {"notes": "Control: low hit that knocks the target down."}),
        ],
        "parts": {
            "radius": {"neck": 0.30, "front_root": 0.24, "front_knee": 0.22, "rear_root": 0.26, "rear_knee": 0.24},
            "leaf": {"front_foot": 0.18, "rear_foot": 0.20},
            "boxes": [
                dict(name="hull", joint="torso", offset=[0.0, 0.08, 0.0], size=[1.9, 1.1, 4.0]),
                dict(name="head", joint="head", offset=[0.0, 0.0, 0.0], size=[0.8, 0.72, 0.7]),
            ],
            "cylinders": [dict(name="ram_horn", frm="head", to="ram_tip", radius=0.25, radius_to=0.08)],
            "skip_capsule": ["torso", "head"],
            "skip_leaf": ["ram_tip"],
        },
        "pushboxes": {"stand": (-2.0, 2.0, 2.0), "crouch": (-2.0, 2.0, 1.78), "air": (-2.0, 2.0, 2.0)},
    },
    "panther_wraith": {
        "title": "Panther Wraith",
        "extra_axes_x": {"shoulder": (-0.7, 1.75), "hip": (-0.5, 1.2)},
        "legs": [dict(hip=f"hip_{s}", knee=f"knee_{s}", foot=f"ankle_{s}", plant=f"toe_{s}") for s in ("-1", "+1")],
        "crouch_drop": 0.46,
        "air_lift": 0.80,
        "chains": {
            "blade_arm_L": dict(joints=["shoulder_-1", "elbow_-1", "wrist_-1", "blade_-1"], tip="blade_-1", kind="upper", radius=0.07),
            "blade_arm_R": dict(joints=["shoulder_+1", "elbow_+1", "wrist_+1", "blade_+1"], tip="blade_+1", kind="upper", radius=0.07),
            "kick_L": dict(joints=["hip_-1", "knee_-1", "ankle_-1"], tip="toe_-1", kind="lower", radius=0.12),
        },
        "moves": [
            ("S1", "Blade jab", "S1", "stand", [("blade_arm_L", (1.30, 1.70))], "mid", (4, 2, 8), ["cutting"], {}),
            ("S2", "Rising slash", "S2", "stand", [("blade_arm_R", (1.80, 2.09))], "high", (9, 3, 16), ["cutting", "penetration"], {"anti_air": True}),
            ("C1", "Shin kick", "C1", "stand", [("kick_L", (0.00, 0.40))], "low", (5, 2, 9), ["kinetic"], {}),
            ("C2", "Sweep kick", "C2", "stand", [("kick_L", (0.10, 0.60))], "low", (11, 3, 18), ["kinetic"], {}),
            ("cS1", "Crouching jab", "S1", "crouch", [("blade_arm_L", (0.30, 0.80))], "low", (4, 2, 9), ["cutting"], {}),
            ("cS2", "Crouching slash", "S2", "crouch", [("blade_arm_R", (0.90, 1.35))], "mid", (9, 3, 17), ["cutting", "penetration"], {}),
            ("cC1", "Crouching kick", "C1", "crouch", [("kick_L", (0.00, 0.35))], "low", (5, 2, 9), ["kinetic"], {}),
            ("cC2", "Crouching sweep", "C2", "crouch", [("kick_L", (0.10, 0.60))], "low", (11, 3, 18), ["kinetic"], {}),
            ("aS1", "Air jab", "S1", "air", [("blade_arm_L", (1.80, 2.30))], "mid", (4, 3, 10), ["cutting"], {}),
            ("aS2", "Air slash", "S2", "air", [("blade_arm_R", (2.40, 2.85))], "high", (8, 4, 14), ["cutting", "penetration"], {}),
            ("aC1", "Air kick", "C1", "air", [("kick_L", (0.80, 1.20))], "mid", (5, 3, 11), ["kinetic"], {}),
            ("aC2", "Air heavy kick", "C2", "air", [("kick_L", (0.90, 1.40))], "mid", (9, 4, 16), ["kinetic"], {}),
            ("GRAB", "Blade grapple", "S1+C1", "stand", [("blade_arm_L", (1.20, 1.70))], "mid", (6, 3, 26), [], {"grab": True, "radius": 0.45}),
            ("SP1_signature", "Phantom flurry", "S1+S2", "stand", [("blade_arm_L", (1.30, 1.80)), ("blade_arm_R", (1.30, 1.80))], "mid", (14, 8, 26), ["cutting", "penetration"],
             {"notes": "Signature technique. Camouflage trait: draft idea only, not part of this move."}),
            ("SP2_offensive", "Lunge thrust", "S1 or S2", "stand", [("blade_arm_R", (1.30, 1.70))], "mid", (12, 4, 24), ["penetration"], {"travel_m": 2.0}),
            ("SP3_mobility_control", "Slide kick", "C1 or C2", "stand", [("kick_L", (0.00, 0.30))], "low", (10, 6, 24), ["kinetic"], {"travel_m": 1.8}),
        ],
        "parts": {
            "radius": {"neck": 0.08, "shoulder": 0.09, "elbow": 0.08, "wrist": 0.07, "hip": 0.12, "knee": 0.10, "ankle": 0.08},
            "leaf": {"toe": 0.06, "blade": 0.05},
            "boxes": [
                dict(name="torso", joint="torso", offset=[0.0, 0.26, 0.0], size=[0.62, 1.0, 0.40]),
                dict(name="head", joint="head", offset=[0.0, 0.0, 0.0], size=[0.26, 0.28, 0.30]),
            ],
            "cylinders": [],
            "skip_capsule": ["torso", "head"],
            "skip_leaf": [],
        },
        "pushboxes": {"stand": (-0.25, 0.25, 2.70), "crouch": (-0.25, 0.25, 2.24), "air": (-0.25, 0.25, 2.70)},
    },
    "forge_ape": {
        "title": "Forge Ape",
        "extra_axes_x": {"shoulder": (-0.7, 1.75), "hip": (-0.5, 1.2)},
        "legs": [dict(hip=f"hip_{s}", knee=f"knee_{s}", foot=f"ankle_{s}", plant=f"toe_{s}") for s in ("-1", "+1")],
        "crouch_drop": 0.56,
        "air_lift": 0.80,
        "chains": {
            "arm_L": dict(joints=["shoulder_-1", "elbow_-1", "wrist_-1"], tip="wrist_-1", kind="upper", radius=0.25),
            "arm_R": dict(joints=["shoulder_+1", "elbow_+1", "wrist_+1"], tip="wrist_+1", kind="upper", radius=0.25),
            "kick_L": dict(joints=["hip_-1", "knee_-1", "ankle_-1"], tip="toe_-1", kind="lower", radius=0.22),
        },
        "moves": [
            ("S1", "Piston jab", "S1", "stand", [("arm_L", (1.80, 2.30))], "mid", (7, 3, 13), ["kinetic"], {}),
            ("S2", "Overhead hammer", "S2", "stand", [("arm_R", (2.20, 2.60))], "high", (16, 5, 28), ["kinetic", "thermal"], {"anti_air": True}),
            ("C1", "Stomp kick", "C1", "stand", [("kick_L", (0.00, 0.50))], "low", (8, 3, 14), ["kinetic"], {}),
            ("C2", "Heavy kick", "C2", "stand", [("kick_L", (0.10, 0.86))], "mid", (15, 4, 26), ["kinetic"], {}),
            ("cS1", "Crouching jab", "S1", "crouch", [("arm_L", (0.70, 1.20))], "low", (7, 3, 13), ["kinetic"], {}),
            ("cS2", "Rising fist", "S2", "crouch", [("arm_R", (1.20, 1.70))], "mid", (16, 5, 28), ["kinetic", "thermal"], {"anti_air": True}),
            ("cC1", "Crouching stomp", "C1", "crouch", [("kick_L", (0.00, 0.45))], "low", (8, 3, 14), ["kinetic"], {}),
            ("cC2", "Crouching heavy kick", "C2", "crouch", [("kick_L", (0.10, 0.80))], "low", (15, 4, 26), ["kinetic"], {}),
            ("aS1", "Air jab", "S1", "air", [("arm_L", (2.30, 2.80))], "mid", (8, 4, 14), ["kinetic"], {}),
            ("aS2", "Air hammer", "S2", "air", [("arm_R", (2.80, 3.40))], "high", (14, 5, 24), ["kinetic", "thermal"], {}),
            ("aC1", "Air stomp", "C1", "air", [("kick_L", (0.80, 1.30))], "mid", (8, 4, 15), ["kinetic"], {}),
            ("aC2", "Air heavy kick", "C2", "air", [("kick_L", (0.90, 1.60))], "mid", (14, 5, 22), ["kinetic"], {}),
            ("GRAB", "Bear grab", "S1+C1", "stand", [("arm_L", (1.80, 2.30))], "mid", (9, 3, 30), [], {"grab": True, "radius": 0.55}),
            ("SP1_signature", "Forge hammer", "S1+S2", "stand", [("arm_L", (2.20, 2.60)), ("arm_R", (2.20, 2.60))], "high", (22, 6, 36), ["kinetic", "thermal"],
             {"notes": "Signature technique. The Explosive subtype is withheld until the ruling on the explosive ban."}),
            ("SP2_offensive", "Piston rush", "S1 or S2", "stand", [("arm_L", (1.80, 2.30))], "mid", (14, 6, 28), ["kinetic"], {"travel_m": 1.5}),
            ("SP3_mobility_control", "Quake kick", "C1 or C2", "stand", [("kick_L", (0.00, 0.50))], "low", (16, 4, 30), ["kinetic"],
             {"notes": "Control: low hit that knocks the target down."}),
        ],
        "parts": {
            "radius": {"neck": 0.15, "shoulder": 0.22, "elbow": 0.20, "hip": 0.22, "knee": 0.22, "ankle": 0.14},
            "leaf": {"toe": 0.12, "wrist": 0.26},
            "boxes": [
                dict(name="torso", joint="torso", offset=[0.0, 0.36, 0.0], size=[1.1, 1.5, 0.8]),
                dict(name="head", joint="head", offset=[0.0, 0.0, 0.0], size=[0.5, 0.35, 0.45]),
            ],
            "cylinders": [],
            "skip_capsule": ["torso", "head"],
            "skip_leaf": [],
        },
        "pushboxes": {"stand": (-0.50, 0.50, 3.40), "crouch": (-0.50, 0.50, 2.84), "air": (-0.50, 0.50, 3.40)},
    },
}


# ---------------------------------------------------------------------------------------------------------------------
# Poses
# ---------------------------------------------------------------------------------------------------------------------
def base_name(joint):
    return joint[:-3] if joint.endswith(("_-1", "_+1")) else joint


def prefix_name(joint):
    """front_knee_-1 -> front_knee; shoulder_+1 -> shoulder."""
    return base_name(joint)


def dofs(rig, joints):
    """Pose keys that swing in the fight plane (x axis): a joint's primary axis if it is x, and any extra x axis.
    Sideways (z) and yaw (y) axes are left at rest: strikes here stay in the side view."""
    keys = []
    for n in joints:
        j = rig.joints[n]
        lim = j.get("limits")
        if lim and lim.get("axis", "x") == "x" and not lim.get("continuous"):
            keys.append(n)
        for ex in j.get("limits_extra", []):
            if ex["axis"] == "x":
                keys.append(f"{n}:x")
    return keys


def grid(rig, keys):
    axes = []
    for k in keys:
        lo, hi = rig.limits_of(k)
        vals = [lo + (hi - lo) * i / (STEPS - 1) for i in range(STEPS)]
        if lo < 0.0 < hi:
            vals.append(0.0)
        axes.append(vals)
    for combo in itertools.product(*axes):
        yield dict(zip(keys, combo))


def solve_leg(rig, leg, dy, rest_world):
    """Bend one leg so that its planted point stays where it was at rest while the whole body is translated by dy.
    Unknowns: the hip (or leg root) x angle and the knee; the foot joint takes the angle that keeps the foot flat
    (minus the sum of the two, clamped to its limits). Grid search then two refinements, in the fight plane (y, z)."""
    hip, knee, foot, plant = leg["hip"] + ":x", leg["knee"], leg["foot"], leg["plant"]
    target = rest_world[plant]
    flo, fhi = rig.limits_of(foot)

    def pose_for(a, b):
        return {"translate:y": dy, hip: a, knee: b, foot: max(flo, min(fhi, -(a + b)))}

    def err(a, b):
        p = rig.world(pose_for(a, b))[plant]
        return math.hypot(p[1] - target[1], p[2] - target[2])

    (alo, ahi), (blo, bhi) = rig.limits_of(hip), rig.limits_of(knee)
    best = None
    n = 24
    for _ in range(3):
        for i in range(n + 1):
            a = alo + (ahi - alo) * i / n
            for k in range(n + 1):
                b = blo + (bhi - blo) * k / n
                e = err(a, b)
                if best is None or e < best[0]:
                    best = (e, a, b)
        e, a, b = best
        wa, wb = (ahi - alo) / n * 2, (bhi - blo) / n * 2
        alo, ahi = max(rig.limits_of(hip)[0], a - wa), min(rig.limits_of(hip)[1], a + wa)
        blo, bhi = max(rig.limits_of(knee)[0], b - wb), min(rig.limits_of(knee)[1], b + wb)
    e, a, b = best
    return pose_for(a, b), e


def stance_poses(rig, spec):
    """Joint-correct stance base poses. Stand is the rest pose. Crouch lowers the pelvis by crouch_drop and bends every
    leg (IK) so the feet stay planted. Air lifts the whole body by air_lift, legs unchanged (a jump arc is root motion,
    not authored here). Returns {stance: (pose, worst planted-foot error in metres)}."""
    rest = rig.world()
    crouch, worst = {"translate:y": -spec["crouch_drop"]}, 0.0
    for leg in spec["legs"]:
        p, e = solve_leg(rig, leg, -spec["crouch_drop"], rest)
        crouch.update({k: v for k, v in p.items() if k != "translate:y"})
        worst = max(worst, e)
    return {"stand": ({}, 0.0), "crouch": ({k: r4(v) for k, v in crouch.items()}, worst), "air": ({"translate:y": spec["air_lift"]}, 0.0)}


def find_pose(rig, chain, band, base):
    """Pose of the chain whose tip stays in the band (world y, with the stance base pose applied) and reaches furthest
    forward. The chain's own joints replace the base pose for those joints."""
    lo, hi = band
    best = None
    for pose in grid(rig, dofs(rig, chain["joints"])):
        p = rig.world({**base, **pose})[chain["tip"]]
        if lo <= p[1] <= hi:
            cost = sum(abs(a) for a in pose.values())
            key = (round(-p[2] / 0.03), -cost)
            if best is None or key > best[0]:
                best = (key, pose, p)
    return best


def clamp(rig, key, angle):
    lim = rig.limits_of(key)
    if not lim:
        return 0.0
    return max(lim[0], min(lim[1], angle))


def r4(x):
    return round(x + 0.0, 4)


def build_moves(slug, rig, spec, stances):
    out = []
    problems = []
    for mid, name, button, stance, parts, move_guard, timing, subtypes, extra in spec["moves"]:
        startup, active, recovery = timing
        total = startup + active + recovery
        base = stances[stance][0]
        pose, hitboxes, regions = {}, [], []
        for part in parts:
            chain_key, band = part[0], part[1]
            guard = part[2] if len(part) > 2 else move_guard  # decided 2026-11-27: every hitbox carries its own guard class
            chain = spec["chains"][chain_key]
            found = find_pose(rig, chain, band, base)
            if not found:
                problems.append(f"{slug} {mid}: chain {chain_key} cannot put its tip in y {band} from the {stance} stance; limits allow no such pose")
                continue
            _, cpose, tip = found
            pose.update(cpose)
            w = rig.world({**base, **pose})
            tipj = chain["tip"]
            parent = rig.joints[tipj]["parent"]
            if extra.get("grab"):
                shape = {"shape": "sphere", "joint": tipj, "radius": extra["radius"]}
                a = b = w[tipj]
            else:
                shape = {"shape": "capsule", "from": parent, "to": tipj, "radius": chain["radius"]}
                a, b = w[parent], w[tipj]
            shape["world_at_active"] = {
                "from": [r4(a[0]), r4(a[1]), r4(a[2])],
                "to": [r4(b[0]), r4(b[1]), r4(b[2])],
            }
            shape["striking_part_region"] = rig.region_of[tipj]
            shape["target_region_hit_by_this"] = "decided by the struck part of the defender (R03), not by this field"
            shape["active_frames"] = [startup + 1, startup + active]
            shape["guard"] = guard
            hitboxes.append(shape)
            regions.append(rig.region_of[tipj])
        if len(hitboxes) != len(parts):
            continue
        # full poses: the stance base pose plus the striking chain's joints (wind-up: a small swing the other way)
        ant = {**base, **{j: r4(clamp(rig, j, base.get(j, 0.0) - 0.3 * (a - base.get(j, 0.0)))) for j, a in pose.items()}}
        act = {**base, **{j: r4(a) for j, a in pose.items()}}
        # root motion (added 2026-11-27): a move with travel_m advances the root forward (-z) evenly over its active
        # frames and stays there through recovery; the key translate:z is a whole-body translation in metres
        travel = extra.get("travel_m", 0.0)
        end_act = {**act, "translate:z": r4(-travel)} if travel else act
        end_base = {**base, "translate:z": r4(-travel)} if travel else dict(base)
        keys = [
            {"frame": 0, "pose": dict(base)},
            {"frame": max(1, startup // 2), "pose": ant},
            {"frame": startup, "pose": act},
            {"frame": startup + active, "pose": end_act},
            {"frame": total, "pose": end_base},
        ]
        if travel:  # hit positions at the last active frame include the root travel
            w_end = rig.world({**base, **pose, "translate:z": -travel})
            for h in hitboxes:
                a2, b2 = w_end[h.get("from", h.get("joint"))], w_end[h.get("to", h.get("joint"))]
                h["world_at_last_active"] = {"from": [r4(v) for v in a2], "to": [r4(v) for v in b2]}
        else:
            for h in hitboxes:
                h["world_at_last_active"] = dict(h["world_at_active"])
        move = {
            "id": mid,
            "name": name,
            "button": button,
            "input": SPECIAL_INPUTS.get(mid, button if "+" in button or " or " in button else f"{button} ({BUTTON_NAMES[button]})"),
            "stance": stance,
            "guards": sorted({h["guard"] for h in hitboxes}, key=("low", "mid", "high").index),
            "frames": {"startup": startup, "active": active, "recovery": recovery, "total": total},
            "subtypes": subtypes,
            "keyframes": keys,
            "hitboxes": hitboxes,
        }
        move.update({k: v for k, v in extra.items() if k not in ("radius",)})
        out.append(move)
    return out, problems


# ---------------------------------------------------------------------------------------------------------------------
# Volumes
# ---------------------------------------------------------------------------------------------------------------------
def build_parts(rig, spec):
    p = spec["parts"]
    parts = []
    for jn, j in rig.joints.items():
        if jn == "root":
            continue
        kids = rig.children[jn]
        pre = prefix_name(jn)
        if kids:
            if jn in p["skip_capsule"] or base_name(jn) in p["skip_capsule"]:
                continue
            r = p["radius"].get(pre)
            if r is None:
                continue
            for k in kids:
                parts.append({"name": f"{jn}__{k}", "shape": "capsule", "from": jn, "to": k, "radius": r})
        else:
            if jn in p["skip_leaf"]:
                continue
            r = p["leaf"].get(pre)
            if r is None:
                continue
            parts.append({"name": f"{jn}_end", "shape": "sphere", "joint": jn, "offset": [0.0, 0.0, 0.0], "radius": r})
    for b in p["boxes"]:
        parts.append({"name": b["name"], "shape": "box", "joint": b["joint"], "offset": b["offset"], "size": b["size"]})
    for c in p["cylinders"]:
        parts.append({"name": c["name"], "shape": "cylinder", "from": c["frm"], "to": c["to"], "radius": c["radius"], "radius_to": c["radius_to"]})
    return parts


def part_region(rig, part):
    return rig.region_of[part.get("joint") or part["from"]]


def part_bbox(rig, part, w):
    if part["shape"] == "box":
        c = [w[part["joint"]][i] + part["offset"][i] for i in range(3)]
        h = [s / 2 for s in part["size"]]
        return [c[i] - h[i] for i in range(3)], [c[i] + h[i] for i in range(3)]
    if part["shape"] == "sphere":
        c = [w[part["joint"]][i] + part["offset"][i] for i in range(3)]
        r = part["radius"]
        return [v - r for v in c], [v + r for v in c]
    a, b = w[part["from"]], w[part["to"]]
    ra, rb = part["radius"], part.get("radius_to", part["radius"])
    if part["shape"] == "cylinder":  # flat end caps: growth only across the axis, per end
        d = [b[i] - a[i] for i in range(3)]
        n = math.sqrt(sum(v * v for v in d)) or 1.0
        s = [math.sqrt(max(0.0, 1 - (d[i] / n) ** 2)) for i in range(3)]
    else:
        s = [1.0] * 3
    lo = [min(a[i] - ra * s[i], b[i] - rb * s[i]) for i in range(3)]
    hi = [max(a[i] + ra * s[i], b[i] + rb * s[i]) for i in range(3)]
    return lo, hi


def mesh_dimensions(rig, parts):
    w = rig.world()
    lo, hi = [1e9] * 3, [-1e9] * 3
    per = []
    for p in parts:
        a, b = part_bbox(rig, p, w)
        per.append({"part": p["name"], "region": part_region(rig, p), "size_xyz": [r4(b[i] - a[i]) for i in range(3)]})
        lo = [min(lo[i], a[i]) for i in range(3)]
        hi = [max(hi[i], b[i]) for i in range(3)]
    lo[1] = max(lo[1], 0.0)  # feet and toe spheres dip a few centimetres below the floor; the box starts at the floor
    return {
        "note": "Bounding box of the parts at the rest pose, metres, clipped at the floor (foot parts dip a few centimetres below it). x is width, y is height above the floor, z is length (front is -z).",
        "bbox_min": [r4(v) for v in lo],
        "bbox_max": [r4(v) for v in hi],
        "width": r4(hi[0] - lo[0]),
        "height": r4(hi[1] - lo[1]),
        "length": r4(hi[2] - lo[2]),
        "parts": per,
    }


def main():
    problems = []
    for slug, spec in MECHAS.items():
        path = HERE / "roster_rigs" / f"{slug}.rig.json"
        doc = json.loads(path.read_text(encoding="utf-8"))
        for jn, (lo, hi) in spec["extra_axes_x"].items():  # forward swing in the fight plane (project proposal, 2026-11-27)
            for j in doc["joints"]:
                if base_name(j["name"]) == jn:
                    j["limits_extra"] = [{"axis": "x", "min": lo, "max": hi}]
        rig = Rig(doc)
        parts = build_parts(rig, spec)
        doc["parts"] = parts
        doc["pushboxes"] = {
            "note": "DRAFT, project proposal. Solid body in the fight plane (z along the fight, y up), metres, relative to the root. Omits arms, blades, horn and tail so appendages never block movement.",
            **{st: {"front": v[0], "back": v[1], "height": v[2]} for st, v in spec["pushboxes"].items()},
        }
        doc["mesh_dimensions"] = mesh_dimensions(rig, parts)
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        stances = stance_poses(rig, spec)
        for st, (_, err) in stances.items():
            if err > 0.02:
                problems.append(f"{slug}: the {st} stance cannot keep its feet planted (error {err:.3f} m); the leg limits do not allow a drop of {spec['crouch_drop']} m")
        moves, probs = build_moves(slug, rig, spec, stances)
        problems += probs
        mdoc = {
            "mecha": spec["title"],
            "rig": f"roster_rigs/{slug}.rig.json",
            "status": "DRAFT PROPOSAL from the project for the design team to correct. Not approved. Not derived from the original game's data.",
            "frame_rate_hz": FPS,
            "frame_note": "Timing in frames at 60 per second (proposal, to confirm with the engine tick rate). Active frames are numbered from startup + 1. Keyframe poses are joint angles in radians about each joint's own axis, linearly interpolated between keyframes; an empty pose means the rest pose.",
            "stance_note": "Updated 2026-11-27. Keyframe poses are now full poses: the stance base pose plus the striking joints. The key 'translate:y' is a whole-body translation in metres (not a joint). Crouch lowers the pelvis and bends every leg by two-joint IK so the feet stay planted (planted_foot_error_m is the worst miss). Air lifts the body with the legs unchanged. Jump arcs and other root motion are not authored yet.",
            "stances": {
                st: {"pose": pose, "planted_foot_error_m": r4(err)} for st, (pose, err) in stances.items()
            },
            "moves": moves,
        }
        out = HERE / "roster_moves"
        out.mkdir(exist_ok=True)
        (out / f"{slug}.moves.json").write_text(json.dumps(mdoc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{slug}: {len(parts)} parts, {len(moves)}/{len(spec['moves'])} moves; mesh {doc['mesh_dimensions']['width']} x {doc['mesh_dimensions']['height']} x {doc['mesh_dimensions']['length']} m")
    if problems:
        print("\nPROBLEMS (moves the seed rigs cannot do as specified):")
        for m in problems:
            print("  " + m)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
