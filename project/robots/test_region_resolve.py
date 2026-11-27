"""R03 spike tests: the struck part decides the region; attack height only rides along for guarding.

Run: python -m unittest robots/test_region_resolve.py   (from the project folder) or python robots/test_region_resolve.py
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from region_resolve import Rig, midpoint  # noqa: E402

RIGS = HERE / "roster_rigs"


def load(slug):
    return Rig.load(RIGS / f"{slug}.rig.json")


def bone_mid(rig, a, b, pose=None):
    w = rig.world(pose)
    return midpoint(w[a], w[b])


class RegionResolveTests(unittest.TestCase):
    def test_a_low_strike_on_lowered_arms_part_damages_arms_and_keeps_low_guard(self):
        rig = load("mantis_reaver")
        # lower the left scythe as far as its limits allow (grid search over the four arm joints)
        names = ("shoulder_-1", "elbow_-1", "wrist_-1", "scythe_hinge_-1")
        grids = []
        for n in names:
            lim = rig.joints[n]["limits"]
            grids.append([lim["min"] + (lim["max"] - lim["min"]) * i / 4 for i in range(5)])
        lowest = None
        for a in grids[0]:
            for b in grids[1]:
                for c in grids[2]:
                    for d in grids[3]:
                        pose_try = dict(zip(names, (a, b, c, d)))
                        y = rig.world(pose_try)["scythe_tip_-1"][1]
                        if lowest is None or y < lowest[0]:
                            lowest = (y, pose_try)
        pose = lowest[1]
        self.assertLess(lowest[0], 1.0, "the scythe should reach below hip height")
        self.assertLess(lowest[0], rig.world()["scythe_tip_-1"][1], "pose must lower the scythe")
        pt = bone_mid(rig, "scythe_hinge_-1", "scythe_tip_-1", pose)
        hit = rig.resolve(pt, pose, attack_height="low")
        self.assertEqual(hit["region"], "arms")
        self.assertEqual(hit["guard_height"], "low")  # the low-attack guard rules still apply
        self.assertIn(hit["joint"], ("scythe_hinge_-1", "scythe_tip_-1"))

    def test_b_four_arms_share_one_region(self):
        rig = load("arena_goliath")
        for a, b in (("elbow_-1", "wrist_-1"), ("elbow_+1", "wrist_+1"),
                     ("lower_elbow_-1", "lower_gripper_-1"), ("lower_elbow_+1", "lower_gripper_+1")):
            hit = rig.resolve(bone_mid(rig, a, b))
            self.assertEqual(hit["region"], "arms", (a, b, hit))
        self.assertEqual({rig.region_of[n] for n in ("lower_elbow_-1", "lower_gripper_+1", "wrist_-1")}, {"arms"})

    def test_c_eight_legs_share_one_region(self):
        rig = load("widow_engineer")
        n = 0
        for k in (1, 2, 3, 4):
            for s in ("-1", "+1"):
                hit = rig.resolve(bone_mid(rig, f"leg{k}_elbow_{s}", f"leg{k}_foot_{s}"))
                self.assertEqual(hit["region"], "legs", (k, s, hit))
                n += 1
        self.assertEqual(n, 8)

    def test_d_raptor_tail_contact_damages_legs(self):
        rig = load("raptor_fang")
        for a, b in (("tail_1", "tail_2"), ("tail_2", "tail_3"), ("tail_3", "tail_4")):
            self.assertEqual(rig.resolve(bone_mid(rig, a, b))["region"], "legs")

    def test_e_viper_regions_fixed_while_coiling(self):
        rig = load("viper_coil")
        before = dict(rig.region_of)
        segs = [f"segment_{i:02d}" for i in range(1, 17)]
        pose = {s: 0.35 for s in segs}  # coil: every segment yaws
        for a, b in zip(segs, segs[1:]):
            hit = rig.resolve(bone_mid(rig, a, b, pose), pose)
            self.assertEqual(hit["region"], before[a], (a, hit))
        self.assertEqual(before, rig.region_of)

    def test_f_pterosaur_ground_contact_wing_part_is_arms(self):
        rig = load("pterosaur_striker")
        w = rig.world()
        self.assertEqual(rig.resolve(w["wing_foot_-1"])["region"], "arms")

    def test_g_forelimb_contact_near_ground_is_arms_not_legs(self):
        rig = load("rhino_bastion")
        w = rig.world()
        low_front = (w["front_foot_-1"][0], 0.05, w["front_foot_-1"][2])
        self.assertEqual(rig.resolve(low_front, attack_height="low")["region"], "arms")
        low_rear = (w["rear_foot_-1"][0], 0.05, w["rear_foot_-1"][2])
        self.assertEqual(rig.resolve(low_rear, attack_height="low")["region"], "legs")

    def test_every_rig_resolves_every_joint_to_its_own_region(self):
        for p in sorted(RIGS.glob("*.rig.json")) + [HERE / "rig.json"]:
            rig = Rig.load(p)
            w = rig.world()
            for n, j in rig.joints.items():
                if n == "root":
                    continue
                self.assertEqual(rig.resolve(w[n])["region"], rig.region_of[n],
                                 f"{p.name}:{n} resolved to a different region at its own pivot")


if __name__ == "__main__":
    unittest.main()
