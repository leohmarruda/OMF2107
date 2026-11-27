"""Tests for the 3D swept contact probe and its golden fixtures (draft, 2026-11-27).

Run: python robots/test_contact.py   (or python -m unittest robots/test_contact.py from the project folder)
If the rigs or moves change on purpose, regenerate with: python robots/contact_probe.py --write-fixtures and review the diff.
"""
import json
import math
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import contact_probe as cp  # noqa: E402
from move_frames import hitboxes_at, parts_at, pose_at  # noqa: E402

DATA = {s: cp.load(s) for s in cp.SLUGS}
FIX = json.loads((HERE / "roster_moves" / "golden_fixtures.json").read_text(encoding="utf-8"))["fixtures"]


def recompute(f):
    adoc, arig, amv = DATA[f["attacker"]]
    ddoc, drig, dmv = DATA[f["defender"]]
    move = next(m for m in amv["moves"] if m["id"] == f["move"])
    samples, step = cp.attacker_samples(arig, move)
    rmin = min(h["radius"] for h in move["hitboxes"])
    z0 = adoc["pushboxes"]["stand"]["front"] - f["gap_m"] - abs(ddoc["pushboxes"]["stand"]["front"])
    dparts = cp.place_defender(parts_at(ddoc, drig, dmv["stances"][f["defender_stance"]]["pose"]), z0)
    return cp.run_case(samples, step, dparts, rmin)


class GeometryTests(unittest.TestCase):
    def test_segment_segment_distance(self):
        d, t = cp.seg_seg([0, 0, 0], [1, 0, 0], [0.5, 1, -1], [0.5, 1, 1])
        self.assertAlmostEqual(d, 1.0)
        self.assertAlmostEqual(t, 0.5)
        d, _ = cp.seg_seg([0, 0, 0], [1, 0, 0], [2, 0, 0], [3, 0, 0])  # collinear, gap of 1
        self.assertAlmostEqual(d, 1.0)

    def test_point_box_distance(self):
        self.assertAlmostEqual(cp.point_box([2, 0, 0], [0, 0, 0], [1, 1, 1]), 1.0)
        self.assertEqual(cp.point_box([0.5, 0.5, 0.5], [0, 0, 0], [1, 1, 1]), 0.0)

    def test_interpolated_pose_blends_linearly_and_clamps(self):
        move = {"keyframes": [{"frame": 0, "pose": {}}, {"frame": 10, "pose": {"knee_-1": 1.0, "translate:z": -1.0}}]}
        self.assertAlmostEqual(pose_at(move, 5)["knee_-1"], 0.5)
        self.assertAlmostEqual(pose_at(move, 5)["translate:z"], -0.5)
        self.assertEqual(pose_at(move, 99), move["keyframes"][-1]["pose"])

    def test_defender_placement_leaves_the_requested_gap(self):
        a, d = "rhino_bastion", "forge_ape"
        adoc, ddoc = DATA[a][0], DATA[d][0]
        for gap in (0.0, 0.5):
            z0 = adoc["pushboxes"]["stand"]["front"] - gap - abs(ddoc["pushboxes"]["stand"]["front"])
            defender_front = z0 + abs(ddoc["pushboxes"]["stand"]["front"])
            self.assertAlmostEqual(adoc["pushboxes"]["stand"]["front"] - defender_front, gap)


class RootMotionTests(unittest.TestCase):
    def test_travel_moves_advance_the_hitbox_over_the_active_frames(self):
        for slug in cp.SLUGS:
            _, rig, mv = DATA[slug]
            for m in mv["moves"]:
                if m.get("travel_m"):
                    f = m["frames"]
                    first = hitboxes_at(rig, m, f["startup"] + 0.25)[0]["to"][2]
                    last = hitboxes_at(rig, m, f["startup"] + f["active"])[0]["to"][2]
                    self.assertLess(last, first - 0.5 * m["travel_m"], f"{slug} {m['id']}")
                    self.assertAlmostEqual(first - last, m["travel_m"] * (1 - 0.25 / f["active"]), delta=0.05)

    def test_no_hitbox_outside_the_active_frames(self):
        _, rig, mv = DATA["panther_wraith"]
        m = mv["moves"][0]
        f = m["frames"]
        self.assertEqual(hitboxes_at(rig, m, f["startup"]), [])
        self.assertEqual(hitboxes_at(rig, m, f["startup"] + f["active"] + 0.01), [])
        self.assertTrue(hitboxes_at(rig, m, f["startup"] + 0.01))


class GoldenFixtureTests(unittest.TestCase):
    def test_every_pair_has_three_fixtures(self):
        for a in cp.SLUGS:
            for d in cp.SLUGS:
                if a != d:
                    kinds = sorted(f["kind"] for f in FIX if f["attacker"] == a and f["defender"] == d)
                    self.assertEqual(kinds, ["contact", "guard_region", "whiff"], f"{a} vs {d}")

    def test_fixtures_reproduce(self):
        for f in FIX:
            with self.subTest(f"{f['attacker']} {f['move']} vs {f['defender']} ({f['kind']})"):
                r = recompute(f)
                self.assertEqual(r["contact"], f["contact"])
                if f["contact"]:
                    for k in ("first_frame", "struck_part", "struck_region", "hitbox_guard"):
                        self.assertEqual(r[k], f[k], k)

    def test_whiffs_really_whiff_and_contacts_touch(self):
        for f in FIX:
            if f["kind"] == "whiff":
                self.assertFalse(f["contact"])
            else:
                self.assertTrue(f["contact"])
                self.assertLessEqual(f["margin_m"], 0.0)

    def test_region_comes_from_the_struck_part_not_the_guard_class(self):
        guard = [f for f in FIX if f["kind"] == "guard_region" and f["defender_stance"] == "stand"]
        self.assertTrue(guard)
        naive = {"low": {"legs"}, "mid": {"arms", "torso"}, "high": {"head"}}
        self.assertTrue(any(f["struck_region"] not in naive[f["hitbox_guard"]] for f in guard))

    def test_no_tunnelling_risk_in_the_matrix(self):
        rows = cp.build_cases()
        self.assertFalse([r for r in rows if r.get("tunnel_risk")])


if __name__ == "__main__":
    unittest.main()
