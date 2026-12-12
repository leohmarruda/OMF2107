"""Tests for the headless fight simulation (draft, 2026-12-11).

Run from the project folder: python -m unittest robots/test_fight_sim.py   (or python robots/test_fight_sim.py)
They check the rules of the first playable match: integrity, round end, projectile pool, one resolution per impact, the
same-frame tie-break, guard, mirrored spawn, determinism and replay.
"""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fight_sim as fs  # noqa: E402


def hold(inp, n):
    return [dict(inp) for _ in range(n)]


class PoolTests(unittest.TestCase):
    def test_six_charges_then_reject_then_recover_after_one_second(self):
        pool = fs.ProjectilePool()
        self.assertEqual([pool.fire(t) for t in range(1, 7)], [True] * 6)
        self.assertFalse(pool.fire(7))                  # seventh request is rejected
        self.assertEqual(pool.available(7), 0)
        self.assertFalse(pool.fire(60))                 # the first charge returns at tick 1 + 60 = 61
        self.assertTrue(pool.fire(61))
        self.assertTrue(pool.fire(62))                  # the second charge (spent at tick 2) returns at tick 62
        self.assertFalse(pool.fire(62))                 # but only one charge came back at 62, and it has been spent again
        self.assertEqual(pool.available(65), 3)         # spent: ticks 4, 5 and 6 (returning 64, 65, 66 are not yet all back), 61 and 62
        self.assertEqual(pool.available(66), 4)         # the charge spent at tick 6 is back at tick 66

    def test_each_charge_recovers_independently(self):
        pool = fs.ProjectilePool()
        for t in (10, 20, 30):
            self.assertTrue(pool.fire(t))
        self.assertEqual(pool.available(69), 3)         # none has returned yet
        self.assertEqual(pool.available(70), 4)         # the first returns at 70
        self.assertEqual(pool.available(80), 5)
        self.assertEqual(pool.available(90), 6)

    def test_weapon_swap_keeps_count_and_timers_and_mechas_have_own_pools(self):
        m = fs.Match("rhino_bastion", "panther_wraith")
        weapons = ["rail", "arc", "rail", "arc", "rail", "arc", "rail"]
        for w in weapons:
            m.step({"A": {"fire": w}})
        shots = [e for e in m.log if e["type"] == "shot"]
        rejected = [e for e in m.log if e["type"] == "shot_rejected"]
        self.assertEqual(len(shots), 6)
        self.assertEqual(len(rejected), 1)
        self.assertEqual(rejected[0]["weapon"], "rail")
        self.assertEqual([e["charges_left"] for e in shots], [5, 4, 3, 2, 1, 0])
        m.step({"B": {"fire": "arc"}})                  # the other mecha has a full pool of its own
        self.assertEqual([e for e in m.log if e["type"] == "shot"][-1]["charges_left"], 5)


class RoundTests(unittest.TestCase):
    def test_mirrored_spawn_and_header(self):
        m = fs.Match("rhino_bastion", "forge_ape")
        h = m.log[0]
        self.assertAlmostEqual(h["root_z"]["A"], -h["root_z"]["B"])
        self.assertEqual(h["spawn_distance_m"], 3.0)
        self.assertEqual((h["round_ticks"], h["integrity"], h["projectile_pool"], h["pool_recovery_ticks"]), (3600, 100, 6, 60))
        self.assertAlmostEqual(m.gap(), 3.0)
        self.assertEqual((m.a.facing, m.b.facing), (-1, 1))

    def test_idle_round_times_out_as_a_draw_at_3600_ticks(self):
        m = fs.Match("panther_wraith", "forge_ape")
        r = m.run([{}] * 4000)
        self.assertEqual((r["winner"], r["reason"], r["tick"]), ("draw", "timeout", 3600))

    def test_timeout_goes_to_higher_integrity_and_double_ko_is_a_draw(self):
        m = fs.Match("panther_wraith", "forge_ape")
        m.a.integrity, m.b.integrity, m.tick = 60, 59, 3600
        m._end_checks()
        self.assertEqual(m.result["winner"], "A")
        m = fs.Match("panther_wraith", "forge_ape")
        m.a.integrity = m.b.integrity = 0
        m._end_checks()
        self.assertEqual((m.result["winner"], m.result["reason"]), ("draw", "knockout"))
        m = fs.Match("panther_wraith", "forge_ape")
        m.b.integrity = 0
        m._end_checks()
        self.assertEqual(m.result["winner"], "A")

    def test_walking_stops_at_pushbox_contact_and_at_the_arena_wall(self):
        m = fs.Match("rhino_bastion", "panther_wraith")
        m.run(hold({"A": {"move": 1}}, 400))
        self.assertGreaterEqual(m.gap(), -1e-9)
        self.assertLess(m.gap(), 0.05)
        m = fs.Match("rhino_bastion", "panther_wraith")
        m.run(hold({"A": {"move": -1}}, 1000))
        self.assertLessEqual(m.a.z + m.a.back(), m.rules["arena_half_length_m"] + 1e-9)


class HitTests(unittest.TestCase):
    def run_hit(self, a, b, attack, b_input, gap=0.0, ticks=45):
        m = fs.Match(a, b, gap=gap)
        m.run([{"A": {"attack": attack}, "B": dict(b_input)}] + [{"B": dict(b_input)} for _ in range(ticks)])
        return m

    def test_one_hit_one_point_and_one_resolution_per_impact(self):
        m = self.run_hit("rhino_bastion", "panther_wraith", "S2", {}, gap=0.3)
        hits = [e for e in m.log if e["type"] == "hit"]
        self.assertEqual(len(hits), 1)                  # the active window is 4 frames; the impact resolves once
        self.assertEqual((hits[0]["damage"], hits[0]["guard_class"], hits[0]["region"]), (1, "mid", "torso"))
        self.assertEqual((m.a.integrity, m.b.integrity), (100, 99))

    def test_first_contact_is_at_the_first_active_subframe(self):
        m = self.run_hit("rhino_bastion", "panther_wraith", "S2", {}, gap=0.3)
        hit = next(e for e in m.log if e["type"] == "hit")
        startup = m.a.by_id["S2"]["frames"]["startup"]
        self.assertEqual(hit["frame"], startup + 1)
        self.assertGreater(hit["subframe"], startup)
        self.assertLessEqual(hit["subframe"], startup + 1)

    def test_guard_blocks_matching_class_and_costs_nothing(self):
        m = self.run_hit("rhino_bastion", "panther_wraith", "S2", {"guard": True}, gap=0.3)
        self.assertEqual([e["type"] for e in m.log if e["type"] in ("hit", "guard")], ["guard"])
        self.assertEqual(m.b.integrity, 100)
        m = self.run_hit("rhino_bastion", "panther_wraith", "S2", {"guard": True, "crouch": True}, gap=0.3)  # mid is blocked from both
        self.assertEqual([e["type"] for e in m.log if e["type"] in ("hit", "guard")], ["guard"])
        self.assertEqual(m.b.integrity, 100)

    def test_low_hit_beats_a_standing_guard_but_not_a_crouching_one(self):
        m = self.run_hit("panther_wraith", "forge_ape", "C1", {"guard": True})
        self.assertEqual((m.b.integrity, [e["type"] for e in m.log if e["type"] in ("hit", "guard")]), (99, ["hit"]))
        m = self.run_hit("panther_wraith", "forge_ape", "C1", {"guard": True, "crouch": True})
        self.assertEqual((m.b.integrity, [e["type"] for e in m.log if e["type"] in ("hit", "guard")]), (100, ["guard"]))

    def test_out_of_reach_whiffs(self):
        m = self.run_hit("rhino_bastion", "panther_wraith", "S1", {}, gap=1.5)
        self.assertEqual([e for e in m.log if e["type"] in ("hit", "guard")], [])
        self.assertEqual(m.b.integrity, 100)

    def test_same_frame_tie_break_uses_authored_hitbox_order_and_flags_mixed_classes(self):
        m = fs.Match("rhino_bastion", "forge_ape")
        m.a.move, m.a.frame = m.a.by_id["SP1_signature"], 21
        found = [{"hitbox": 1, "guard": "low", "part": "x", "region": "legs", "margin_m": -0.1, "at": 20.25},
                 {"hitbox": 0, "guard": "high", "part": "y", "region": "torso", "margin_m": -0.05, "at": 20.25}]
        found.sort(key=lambda c: c["hitbox"])           # _contacts returns authored order
        m.tick = 21
        m._resolve(m.a, found)
        kinds = [e["type"] for e in m.log[1:]]
        self.assertEqual(kinds, ["mixed_class_overlap", "hit"])
        self.assertEqual(m.log[-1]["hitbox"], 0)
        self.assertEqual(m.log[-1]["guard_class"], "high")
        self.assertEqual(m.log[1]["contacting"], [(0, "high"), (1, "low")])
        self.assertTrue(m.a.resolved)

    def test_bulwark_against_a_crouching_forge_is_a_mixed_class_overlap_decided_by_the_ram(self):
        # reproducible with a static defender: on the first contacting sub-frame the ram (high) and both forelimbs (low)
        # touch; the ram is first in authored order, so the high class decides although the forelimbs hit low
        m = self.run_hit("rhino_bastion", "forge_ape", "SP1_signature", {"crouch": True}, gap=0.25, ticks=45)
        kinds = [e["type"] for e in m.log if e["type"] in ("hit", "guard", "mixed_class_overlap")]
        self.assertEqual(kinds, ["mixed_class_overlap", "hit"])
        mixed = next(e for e in m.log if e["type"] == "mixed_class_overlap")
        self.assertEqual(mixed["contacting"], [(0, "high"), (1, "low"), (2, "low")])
        self.assertEqual(mixed["selected"], 0)
        hit = next(e for e in m.log if e["type"] == "hit")
        self.assertEqual((hit["hitbox"], hit["guard_class"], hit["part"]), (0, "high", "torso"))

    def test_bulwark_mixed_overlap_also_happens_in_the_mirror_match_and_a_crouching_guard_does_not_save_the_defender(self):
        m = self.run_hit("rhino_bastion", "rhino_bastion", "SP1_signature", {"crouch": True, "guard": True}, gap=0.25)
        kinds = [e["type"] for e in m.log if e["type"] in ("hit", "guard", "mixed_class_overlap")]
        self.assertEqual(kinds, ["mixed_class_overlap", "hit"])  # crouching guard blocks low and mid, the deciding class is high
        self.assertEqual(m.b.integrity, 99)
        m = self.run_hit("rhino_bastion", "rhino_bastion", "SP1_signature", {"guard": True}, gap=0.25)
        self.assertEqual([e["type"] for e in m.log if e["type"] in ("hit", "guard")], ["guard"])  # a standing guard blocks high
        self.assertEqual(m.b.integrity, 100)

    def test_bulwark_against_a_narrow_defender_resolves_on_the_ram_alone(self):
        m = self.run_hit("rhino_bastion", "panther_wraith", "SP1_signature", {}, gap=0.25)
        self.assertEqual([e["type"] for e in m.log if e["type"] in ("hit", "mixed_class_overlap")], ["hit"])

    def test_fast_travel_move_does_not_step_over_a_thin_defender(self):
        # Panther's Lunge thrust travels 2.0 m in 4 active frames (0.5 m a frame) against a body 0.5 m deep
        m = self.run_hit("panther_wraith", "forge_ape", "SP2_offensive", {}, gap=1.2, ticks=60)
        self.assertEqual(m.b.integrity, 99)


class ReplayTests(unittest.TestCase):
    def test_same_inputs_same_log_and_replay_round_trip(self):
        m1, inputs = fs.demo()
        m2 = fs.Match("rhino_bastion", "panther_wraith")
        m2.run(inputs)
        self.assertEqual(m1.digest(), m2.digest())
        doc = json.loads(json.dumps(fs.replay_doc(m1, inputs)))
        self.assertEqual(fs.run_replay(doc).digest(), doc["digest"])

    def test_different_inputs_change_the_digest(self):
        m1, inputs = fs.demo()
        m3 = fs.Match("rhino_bastion", "panther_wraith")
        m3.run(inputs[:-1] + [{"A": {"fire": "rail"}}])
        self.assertNotEqual(m1.digest(), m3.digest())


if __name__ == "__main__":
    unittest.main()
