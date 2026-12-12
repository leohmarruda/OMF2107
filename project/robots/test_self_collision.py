"""Tests for the self-collision check, gate G1 (draft, 2026-12-10).

Run: python robots/test_self_collision.py
These test the geometry and the pair rules, not the findings: the findings are data for the design team.
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import self_collision as sc  # noqa: E402
from move_frames import parts_at  # noqa: E402


def box(c, h):
    return {"kind": "box", "center": c, "half": h}


def cap(a, b, ra, rb=None):
    return {"kind": "capsule", "a": a, "b": b, "ra": ra, "rb": ra if rb is None else rb}


class GeometryTests(unittest.TestCase):
    def test_signed_point_box(self):
        self.assertAlmostEqual(sc.signed_point_box([2, 0, 0], [0, 0, 0], [1, 1, 1]), 1.0)
        self.assertAlmostEqual(sc.signed_point_box([0.5, 0, 0], [0, 0, 0], [1, 1, 1]), -0.5)
        self.assertAlmostEqual(sc.signed_point_box([0, 0, 0], [0, 0, 0], [1, 2, 3]), -1.0)

    def test_box_box(self):
        self.assertAlmostEqual(sc.box_box(box([0, 0, 0], [1, 1, 1]), box([3, 0, 0], [1, 1, 1])), 1.0)
        self.assertAlmostEqual(sc.box_box(box([0, 0, 0], [1, 1, 1]), box([1.5, 0, 0], [1, 1, 1])), -0.5)

    def test_capsule_box(self):
        c = cap([3, -1, 0], [3, 1, 0], 0.5)
        self.assertAlmostEqual(sc.margin(c, box([0, 0, 0], [1, 1, 1])), 1.5)
        c = cap([1.2, -1, 0], [1.2, 1, 0], 0.5)
        self.assertAlmostEqual(sc.margin(box([0, 0, 0], [1, 1, 1]), c), -0.3)

    def test_capsule_capsule_taper(self):
        a = cap([0, 0, 0], [0, 2, 0], 0.1)
        b = cap([1, 0, -1], [1, 0, 1], 0.2, 0.2)
        self.assertAlmostEqual(sc.margin(a, b), 0.7)
        t = cap([1, 0, 0], [1, 2, 0], 0.0, 0.4)  # radius 0 at y=0, 0.4 at y=2; nearest point to a is y=0
        self.assertAlmostEqual(sc.margin(cap([0, 0, 0], [0, 0, 0], 0.1), t), 0.9)


class PairRuleTests(unittest.TestCase):
    def test_adjacency_and_rest_pose(self):
        for slug in sc.SLUGS:
            doc, rig, _ = sc.load(slug)
            pairs, rest_overlap, n_adj = sc.checked_pairs(doc, rig)
            n = len(doc["parts"])
            self.assertEqual(len(pairs) + len(rest_overlap) + n_adj, n * (n - 1) // 2, slug)
            # the rest pose produces no finding by construction
            self.assertEqual(sc.scan(doc, rig, [("rest", {})], pairs, rest_overlap), [], slug)
            # consecutive segments of one limb are adjacent, so never checked
            names = [p["name"] for p in doc["parts"]]
            checked = {frozenset((names[i], names[k])) for i, k, _ in pairs + rest_overlap}
            for p, q in zip(doc["parts"], doc["parts"][1:]):
                if p["shape"] != "box" and q["shape"] != "box" and p.get("to") and p.get("to") == q.get("from"):
                    self.assertNotIn(frozenset((p["name"], q["name"])), checked, slug)

    def test_limit_poses_stay_in_limits(self):
        doc, rig, mv = sc.load("forge_ape")
        for label, pose in sc.limit_poses(rig, mv["stances"]["stand"]["pose"]):
            for k, v in pose.items():
                lim = rig.limits_of(k)
                if lim and not k.startswith("translate"):
                    self.assertGreaterEqual(v, lim[0] - 1e-9, label)
                    self.assertLessEqual(v, lim[1] + 1e-9, label)
            parts_at(doc, rig, pose)  # forward kinematics runs for every generated pose


if __name__ == "__main__":
    unittest.main()
