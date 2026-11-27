#!/usr/bin/env python3
"""R03 spike: resolve which target region a hit damages from the struck part (not from attack height).

Given a rig (robots/*.rig.json with target_regions), a pose (joint -> angle in radians about the axis in the joint's
limits) and a contact point in rig space, forward kinematics gives each bone's world segment; the nearest bone decides
the joint and so the region. Attack height (low/mid/high) is passed through untouched for guarding.

Bones: a joint J with children C owns the segments pos(J) -> pos(C) (its mesh in build_rigged.py hangs off J). A joint
with no children is a point. The synthetic root is skipped. This is a spike: nearest bone, no radii, no swept volumes.
"""
import json
import math
import sys
from pathlib import Path

REGION_ORDER = ("arms", "legs", "torso", "head")


def _rot(axis, angle, p, c):
    """Rotate point p about the line through c along the given axis letter."""
    x, y, z = (p[i] - c[i] for i in range(3))
    s, k = math.sin(angle), math.cos(angle)
    if axis == "x":
        y, z = y * k - z * s, y * s + z * k
    elif axis == "y":
        x, z = x * k + z * s, -x * s + z * k
    else:
        x, y = x * k - y * s, x * s + y * k
    return (x + c[0], y + c[1], z + c[2])


class Rig:
    def __init__(self, doc):
        self.joints = {j["name"]: j for j in doc["joints"]}
        self.order = self._topological(doc["joints"])
        self.children = {n: [] for n in self.joints}
        for j in doc["joints"]:
            if j["parent"]:
                self.children[j["parent"]].append(j["name"])
        self.depth = {}
        for n in self.order:
            p = self.joints[n]["parent"]
            self.depth[n] = 0 if p is None else self.depth[p] + 1
        self.region_of = {}
        for region, tr in doc["target_regions"].items():
            for n in tr["joints"]:
                self.region_of[n] = region
        missing = set(self.joints) - set(self.region_of)
        if missing:
            raise ValueError(f"joints in no target region: {sorted(missing)}")

    def limits_of(self, key):
        """(min, max) for a pose key: 'joint' (primary axis) or 'joint:axis' (an extra axis); None if there is none."""
        name, _, axis = key.partition(":")
        if name == "translate":
            return (-3.0, 3.0)  # whole-body translation in metres (not a joint); a sanity range only
        j = self.joints.get(name)
        if j is None:
            return None
        if not axis:
            lim = j.get("limits")
            return (lim["min"], lim["max"]) if lim else None
        for ex in j.get("limits_extra", []):
            if ex["axis"] == axis:
                return (ex["min"], ex["max"])
        return None

    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    @staticmethod
    def _topological(joints):
        done, out = set(), []
        pending = list(joints)
        while pending:
            rest = []
            for j in pending:
                if j["parent"] is None or j["parent"] in done:
                    out.append(j["name"])
                    done.add(j["name"])
                else:
                    rest.append(j)
            if len(rest) == len(pending):
                raise ValueError("parent cycle")
            pending = rest
        return out

    def world(self, pose=None):
        """World position of every joint pivot under the pose."""
        pose = pose or {}
        # transform of a point at rest, as a list of (axis, angle, pivot) applied innermost first
        chain = {}
        pos = {}
        for n in self.order:
            j = self.joints[n]
            par = j["parent"]
            ancestors = chain[par] if par else []
            p = tuple(j["pivot"])
            for axis, ang, c in reversed(ancestors):  # parent chain, innermost (nearest parent) first
                p = _rot(axis, ang, p, c)
            pos[n] = p
            own = list(ancestors)
            # extra axes (limits_extra, added 2026-11-27) are keyed "joint:axis" in the pose; they are appended first,
            # so the primary axis rotates a child's point first and the extra axes then rotate it, all about the pivot
            for ex in j.get("limits_extra", []):
                a = pose.get(f"{n}:{ex['axis']}", 0.0)
                if a:
                    own.append((ex["axis"], a, tuple(j["pivot"])))
            ang = pose.get(n, 0.0)
            if ang:
                own.append(((j.get("limits") or {}).get("axis", "x"), ang, tuple(j["pivot"])))
            chain[n] = own
        # whole-body translation (stance: crouch lowers the pelvis, air lifts the body); pose keys translate:x|y|z, metres
        t = (pose.get("translate:x", 0.0), pose.get("translate:y", 0.0), pose.get("translate:z", 0.0))
        if any(t):
            pos = {n: (p[0] + t[0], p[1] + t[1], p[2] + t[2]) for n, p in pos.items()}
        return pos

    def bones(self, pose=None):
        pos = self.world(pose)
        out = []
        for n, kids in self.children.items():
            if n == "root":
                continue
            if kids:
                out += [(n, pos[n], pos[k]) for k in kids]
            else:
                out.append((n, pos[n], pos[n]))
        return out

    def resolve(self, point, pose=None, attack_height="mid"):
        best = None
        for n, a, b in self.bones(pose):
            d = _dist_point_segment(point, a, b)
            key = (round(d, 6), -self.depth[n])
            # a contact exactly at a joint touches the parent's bone and the joint's own bone at equal distance;
            # the deeper joint wins, so a leaf (head, hand, foot) can be reached at all
            if best is None or key < best[0]:
                best = (key, n, d)
        _, n, d = best
        return {"joint": n, "region": self.region_of[n], "distance": round(d, 4), "guard_height": attack_height}


def _dist_point_segment(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    ap = [p[i] - a[i] for i in range(3)]
    L2 = sum(v * v for v in ab)
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, sum(ap[i] * ab[i] for i in range(3)) / L2))
    q = [a[i] + t * ab[i] for i in range(3)]
    return math.dist(p, q)


def midpoint(a, b):
    return tuple((a[i] + b[i]) / 2 for i in range(3))


if __name__ == "__main__":
    rig = Rig.load(sys.argv[1])
    pt = tuple(float(v) for v in sys.argv[2:5])
    print(rig.resolve(pt, {}, sys.argv[5] if len(sys.argv) > 5 else "mid"))
