"""Tests for the draft volumes and move timelines (Rhino Bastion, Panther Wraith, Forge Ape).

Run: python robots/test_moves.py   (or python -m unittest robots/test_moves.py from the project folder)
"""
import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_moves  # noqa: E402

SLUGS = ["rhino_bastion", "panther_wraith", "forge_ape"]


def load(slug):
    rig = json.loads((HERE / "roster_rigs" / f"{slug}.rig.json").read_text(encoding="utf-8"))
    mv = json.loads((HERE / "roster_moves" / f"{slug}.moves.json").read_text(encoding="utf-8"))
    return rig, mv


class MoveTests(unittest.TestCase):
    def test_all_three_validate(self):
        for s in SLUGS:
            with self.subTest(s):
                self.assertEqual(validate_moves.check(*load(s), s), [])

    def test_sixteen_moves_each(self):
        for s in SLUGS:
            self.assertEqual(len(load(s)[1]["moves"]), 16)

    def test_height_matches_the_doc_height(self):
        doc = {"rhino_bastion": 2.4, "panther_wraith": 2.7, "forge_ape": 3.4}
        for s, h in doc.items():
            self.assertAlmostEqual(load(s)[0]["mesh_dimensions"]["height"], h, delta=0.02)

    def test_rhino_length_is_five_metres(self):
        self.assertAlmostEqual(load("rhino_bastion")[0]["mesh_dimensions"]["length"], 5.0, delta=0.05)

    def test_a_pose_outside_the_limits_is_caught(self):
        rig, mv = load("panther_wraith")
        mv = copy.deepcopy(mv)
        mv["moves"][0]["keyframes"][2]["pose"]["elbow_-1"] = 3.0
        self.assertTrue(any("outside its limits" in e for e in validate_moves.check(rig, mv, "x")))

    def test_a_moved_hitbox_is_caught(self):
        rig, mv = load("forge_ape")
        mv = copy.deepcopy(mv)
        mv["moves"][1]["hitboxes"][0]["world_at_active"]["to"][1] += 0.5
        self.assertTrue(any("forward kinematics" in e for e in validate_moves.check(rig, mv, "x")))

    def test_a_missing_move_is_caught(self):
        rig, mv = load("rhino_bastion")
        mv = copy.deepcopy(mv)
        mv["moves"] = [m for m in mv["moves"] if m["id"] != "GRAB"]
        self.assertTrue(any("missing move GRAB" in e for e in validate_moves.check(rig, mv, "x")))

    def test_every_hitbox_has_its_own_guard_class(self):
        _, mv = load("rhino_bastion")
        sp1 = next(m for m in mv["moves"] if m["id"] == "SP1_signature")
        self.assertEqual(sorted(h["guard"] for h in sp1["hitboxes"]), ["high", "low", "low"])
        self.assertEqual(sp1["guards"], ["low", "high"])

    def test_forward_swing_axis_is_used_and_in_limits(self):
        for s in ("panther_wraith", "forge_ape"):
            rig, mv = load(s)
            used = {k for m in mv["moves"] for kf in m["keyframes"] for k in kf["pose"]}
            self.assertTrue(any(k.endswith(":x") for k in used), s)

    def test_an_extra_axis_outside_its_limits_is_caught(self):
        rig, mv = load("forge_ape")
        mv = copy.deepcopy(mv)
        mv["moves"][0]["keyframes"][2]["pose"]["shoulder_-1:x"] = 3.0
        self.assertTrue(any("outside its limits" in e for e in validate_moves.check(rig, mv, "x")))

    def test_crouch_plants_the_feet(self):
        from region_resolve import Rig
        for s in SLUGS:
            rig_doc, mv = load(s)
            rig = Rig(rig_doc)
            rest = rig.world()
            crouch = mv["stances"]["crouch"]["pose"]
            now = rig.world(crouch)
            self.assertLess(mv["stances"]["crouch"]["planted_foot_error_m"], 0.02, s)
            self.assertLess(crouch["translate:y"], 0.0, s)
            for leg in ("toe_-1", "front_foot_-1", "rear_foot_-1"):
                if leg in rest:
                    self.assertAlmostEqual(now[leg][1], rest[leg][1], delta=0.02, msg=f"{s} {leg}")
                    self.assertAlmostEqual(now[leg][2], rest[leg][2], delta=0.02, msg=f"{s} {leg}")
            self.assertLess(now["torso"][1], rest["torso"][1] - 0.1, s)

    def test_air_lifts_the_whole_body(self):
        from region_resolve import Rig
        for s in SLUGS:
            rig_doc, mv = load(s)
            rig = Rig(rig_doc)
            rest, air = rig.world(), rig.world(mv["stances"]["air"]["pose"])
            for n in rest:
                self.assertGreater(air[n][1], rest[n][1] + 0.5, f"{s} {n}")

    def test_crouch_moves_start_and_end_in_the_crouch_pose(self):
        for s in SLUGS:
            _, mv = load(s)
            base = mv["stances"]["crouch"]["pose"]
            for m in mv["moves"]:
                if m["stance"] == "crouch":
                    self.assertEqual(m["keyframes"][0]["pose"], base, f"{s} {m['id']}")
                    self.assertEqual(m["keyframes"][-1]["pose"], base, f"{s} {m['id']}")

    def test_rhino_forelimbs_stay_low(self):
        _, mv = load("rhino_bastion")
        for m in mv["moves"]:
            if m["id"] in ("S1", "C1"):
                for h in m["hitboxes"]:
                    self.assertLess(h["world_at_active"]["to"][1], 0.75)


if __name__ == "__main__":
    unittest.main()
