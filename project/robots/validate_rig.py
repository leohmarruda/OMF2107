#!/usr/bin/env python3
"""Validate rig specs against robots/rig.schema.json (schema v0, DEVPLAN R16) plus structural rules.

Usage: python robots/validate_rig.py [rig.json ...]

With no arguments it checks robots/rig.json and the Jaguar and Shadow rigs that build_rigged.rig() produces (so the
code-generated rigs must also fit the schema with no special cases).

Errors (exit 1): schema violations, duplicate joint names, missing parent, not exactly one root, cycles, a paired joint
(_-1/_+1) without its twin or with a pivot that is not mirrored in x, sockets/appendages naming unknown joints,
a root that is not at the origin, target_regions naming unknown joints, sharing a joint between two slots or leaving a joint in no slot, and the
old 'regions' or 'components' keys.
Gaps (reported, not errors): sections the draft schema leaves optional that the file does not yet have (limits, sockets,
target_regions, appendages). R16 decides which become required before the lock as v1.
"""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
SCHEMA = json.loads((ROOT / "rig.schema.json").read_text(encoding="utf-8"))
TOL = 1e-6


def check(doc: dict, label: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    for e in sorted(Draft202012Validator(SCHEMA).iter_errors(doc), key=lambda e: list(e.absolute_path)):
        path = "/".join(str(p) for p in e.absolute_path) or "(root)"
        errors.append(f"schema: {path}: {e.message}")
    joints = doc.get("joints", [])
    if not isinstance(joints, list) or not all(isinstance(j, dict) and "name" in j for j in joints):
        return [f"{label}: {m}" for m in errors], []
    names = [j["name"] for j in joints]
    by = {j["name"]: j for j in joints}
    for n in sorted({n for n in names if names.count(n) > 1}):
        errors.append(f"duplicate joint {n}")
    roots = [j["name"] for j in joints if j.get("parent") is None]
    if len(roots) != 1:
        errors.append(f"expected exactly one root joint, found {len(roots)}: {roots}")
    for j in joints:
        p = j.get("parent")
        if p is not None and p not in by:
            errors.append(f"{j['name']}: parent {p} is not a joint")
        seen, cur = set(), j["name"]
        while cur is not None and cur in by and cur not in seen:
            seen.add(cur)
            cur = by[cur].get("parent")
        if cur is not None and cur in seen:
            errors.append(f"{j['name']}: parent chain loops")
    if roots and len(roots) == 1 and isinstance(by[roots[0]].get("pivot"), list):
        if any(abs(v) > TOL for v in by[roots[0]]["pivot"]):
            errors.append(f"root {roots[0]} is not at the origin: {by[roots[0]]['pivot']}")
    for n in names:
        for side, other in (("_-1", "_+1"), ("_+1", "_-1")):
            if n.endswith(side):
                twin = n[: -len(side)] + other
                if twin not in by:
                    errors.append(f"{n} has no twin {twin}")
                elif side == "_-1" and isinstance(by[n].get("pivot"), list) and isinstance(by[twin].get("pivot"), list):
                    a, b = by[n]["pivot"], by[twin]["pivot"]
                    if len(a) == len(b) == 3 and (abs(a[0] + b[0]) > TOL or abs(a[1] - b[1]) > TOL or abs(a[2] - b[2]) > TOL):
                        errors.append(f"{n} and {twin} pivots are not mirrored in x: {a} vs {b}")
    for app in doc.get("appendages", []):
        for n in [app.get("attach"), *app.get("joints", [])]:
            if n not in by:
                errors.append(f"appendage {app.get('type')}: unknown joint {n}")
    for s in doc.get("sockets", []):
        if s.get("joint") not in by:
            errors.append(f"socket {s.get('name')}: unknown joint {s.get('joint')}")
    for old in ("regions", "components"):
        if old in doc:
            errors.append(f"'{old}' was merged into 'target_regions'")
    trs = doc.get("target_regions")
    if isinstance(trs, dict):
        covered: dict[str, str] = {}
        for slot, c in trs.items():
            for n in (c.get("joints", []) if isinstance(c, dict) else []):
                if n not in by:
                    errors.append(f"target region {slot}: unknown joint {n}")
                elif n in covered:
                    errors.append(f"joint {n} is in two target regions: {covered[n]} and {slot}")
                else:
                    covered[n] = slot
        for j in joints:
            if j["name"] not in covered:
                errors.append(f"{j['name']} is in no target region (every joint must be targetable)")
            tr = j.get("target_region")
            if tr is not None and j["name"] in covered and covered[j["name"]] != tr:
                errors.append(f"{j['name']}: target_region {tr} but listed under {covered[j['name']]}")
    gaps = []
    if not any("limits" in j for j in joints):
        gaps.append("no joint limits")
    for key in ("sockets", "target_regions", "appendages", "tolerances"):
        if not doc.get(key):
            gaps.append(f"no {key}")
    return [f"{label}: {m}" for m in errors], [f"{label}: {m}" for m in gaps]


def from_code(har: int) -> dict:
    import build_rigged
    pivots, parents = build_rigged.rig(har)
    return {
        "version": 1,
        "units": "rig units",
        "axes": {"up": "+y", "front": "-z", "lateral": "x"},
        "joints": [{"name": n, "parent": parents[n], "pivot": [round(float(v), 4) for v in p]} for n, p in pivots.items()],
    }


def main() -> int:
    errors: list[str] = []
    gaps: list[str] = []
    targets = [(Path(a).name, json.loads(Path(a).read_text(encoding="utf-8"))) for a in sys.argv[1:]]
    if not targets:
        targets = [("rig.json", json.loads((ROOT / "rig.json").read_text(encoding="utf-8"))),
                   ("code:jaguar", from_code(0)), ("code:shadow", from_code(1))]
    for label, doc in targets:
        e, g = check(doc, label)
        errors += e
        gaps += g
    if gaps:
        print("gaps (optional in the v0 draft):")
        print("\n".join("  " + g for g in gaps))
    if errors:
        print("\nINVALID:")
        print("\n".join("  " + e for e in errors))
        return 1
    print(f"{len(targets)} rig(s) valid against rig.schema.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
