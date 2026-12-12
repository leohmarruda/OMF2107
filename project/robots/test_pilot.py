"""Tests for the pilot input layer (draft, 2026-12-11).

Run from the project folder: python -m unittest robots/test_pilot.py   (or python robots/test_pilot.py)
"""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fight_sim as fs  # noqa: E402
import pilot as pl  # noqa: E402


class ControlsTests(unittest.TestCase):
    def test_held_states_and_direction(self):
        c = pl.Controls()
        self.assertEqual(c.step({"forward", "crouch"}, False), {"move": 1, "crouch": True})
        self.assertEqual(c.step({"back", "guard"}, False), {"move": -1, "guard": True})
        self.assertEqual(c.step({"forward", "back"}, False), {})  # opposite directions cancel

    def test_strike_fires_on_press_only(self):
        c = pl.Controls()
        self.assertEqual(c.step({"S1"}, False), {"attack": "S1"})
        self.assertEqual(c.step({"S1"}, False), {})  # held, no repeat
        self.assertEqual(c.step(set(), False), {})
        self.assertEqual(c.step({"S1"}, False), {"attack": "S1"})

    def test_buffer_keeps_a_press_for_four_ticks_while_busy(self):
        c = pl.Controls()
        self.assertEqual(c.step({"C2"}, True), {})
        for _ in range(3):
            self.assertEqual(c.step(set(), True), {})
        self.assertEqual(c.step(set(), False), {"attack": "C2"})   # idle on the 4th tick after the press: fires
        c = pl.Controls()
        c.step({"C2"}, True)
        for _ in range(4):
            c.step(set(), True)
        self.assertEqual(c.step(set(), False), {})                 # too late: dropped
        c = pl.Controls(buffer_ticks=0)
        c.step({"S2"}, True)
        self.assertEqual(c.step(set(), False), {})

    def test_strike_while_guarding_is_dropped_and_special_and_jump(self):
        c = pl.Controls()
        self.assertEqual(c.step({"guard", "S1"}, False), {"guard": True})
        self.assertEqual(c.step({"guard"}, False), {"guard": True})
        c = pl.Controls()
        self.assertEqual(c.step({"special:SP1_signature"}, False), {"attack": "SP1_signature"})
        self.assertEqual(c.step({"jump"}, False), {"jump": True})
        self.assertEqual(c.step({"jump"}, False), {})


class ScriptTests(unittest.TestCase):
    def test_ranges_comments_and_first_tick_is_one(self):
        s = pl.ScriptPilot("# approach\n1-3 forward\n3 S1   # poke\n5 guard crouch\n")
        m = fs.Match("rhino_bastion", "panther_wraith")
        got = {}
        for _ in range(5):
            got[m.tick + 1] = s.keys(pl.view_of(m, "A"))
            m.step({})
        self.assertEqual(got[1], {"forward"})
        self.assertEqual(got[3], {"forward", "S1"})
        self.assertEqual(got[4], set())
        self.assertEqual(got[5], {"guard", "crouch"})

    def test_bad_scripts_are_rejected(self):
        with self.assertRaises(ValueError):
            pl.ScriptPilot("1-5 sprint")
        with self.assertRaises(ValueError):
            pl.ScriptPilot("9-5 forward")
        with self.assertRaises(ValueError):
            pl.ScriptPilot("x forward")


class BotTests(unittest.TestCase):
    def play(self, style_a, style_b, seed, ticks=900):
        m = fs.Match("rhino_bastion", "forge_ape")
        _, doc = pl.play_round(m, pl.BotPilot(style_a, seed), pl.BotPilot(style_b, seed + 1), max_ticks=ticks)
        return m, doc

    def test_same_seed_same_round_different_seed_differs(self):
        m1, _ = self.play("pressure", "poker", 7)
        m2, _ = self.play("pressure", "poker", 7)
        m3, _ = self.play("pressure", "poker", 8)
        self.assertEqual(m1.digest(), m2.digest())
        self.assertNotEqual(m1.digest(), m3.digest())

    def test_bots_actually_fight(self):
        m, _ = self.play("pressure", "pressure", 1)
        s = pl.summary(m)
        self.assertGreater(s["hits"] + s["guards"], 0)

    def test_unknown_style(self):
        with self.assertRaises(ValueError):
            pl.BotPilot("camper")

    def test_replay_doc_reruns_to_the_same_digest(self):
        m, doc = self.play("guarder", "poker", 4)
        doc = json.loads(json.dumps(doc))
        self.assertEqual(fs.run_replay(doc).digest(), doc["digest"])
        self.assertEqual(doc["pilots"], {"A": "bot:guarder", "B": "bot:poker"})
        self.assertEqual(len(doc["keys"]["A"]), len(doc["inputs"]))


class KeyboardTests(unittest.TestCase):
    def pilot(self, batches, side="A"):
        it = iter(batches)
        return pl.KeyboardPilot(side, read_keys=lambda: next(it, []))

    def test_movement_is_held_for_hold_ticks_and_refreshed_by_repeat(self):
        p = self.pilot([["d"]] + [[]] * 20)
        downs = [p.keys({}) for _ in range(pl.HOLD_TICKS + 2)]
        self.assertTrue(all("forward" in d for d in downs[: pl.HOLD_TICKS]))
        self.assertNotIn("forward", downs[pl.HOLD_TICKS])
        p = self.pilot([["d"], [], [], [], [], ["d"]] + [[]] * 30)
        downs = [p.keys({}) for _ in range(pl.HOLD_TICKS + 8)]
        self.assertTrue(all("forward" in d for d in downs[: pl.HOLD_TICKS + 5]))

    def test_strike_is_one_tick_and_keys_are_case_insensitive(self):
        p = self.pilot([["U"], [], ["u"]])
        self.assertEqual(p.keys({}), {"S1"})
        self.assertEqual(p.keys({}), set())
        self.assertEqual(p.keys({}), {"S1"})

    def test_side_b_default_keys_and_escape_quits(self):
        p = self.pilot([["6", "7"]], side="B")
        self.assertEqual(p.keys({}), {"forward", "S1"})
        p = self.pilot([["\x1b"]])
        p.keys({})
        self.assertTrue(p.quit)

    def test_a_human_round_through_the_fake_keyboard_hits(self):
        # walk forward by holding d, then press S2 at contact distance
        batches = [["d"] if i % 5 == 0 else [] for i in range(60)] + [["i"]] + [[]] * 30
        m = fs.Match("rhino_bastion", "panther_wraith", gap=0.3)
        pl.play_round(m, self.pilot(batches), pl.ScriptPilot(""), max_ticks=90)
        self.assertGreaterEqual(sum(1 for e in m.log if e["type"] == "hit"), 1)


class DrillTests(unittest.TestCase):
    def test_scripted_bulwark_drill_reproduces_the_mixed_class_overlap(self):
        a = pl.ScriptPilot("1-80 forward\n81 special:SP1_signature\n")
        b = pl.ScriptPilot("1-140 crouch\n")
        m = fs.Match("rhino_bastion", "forge_ape")
        _, doc = pl.play_round(m, a, b, max_ticks=140)
        kinds = [e["type"] for e in m.log if e["type"] in ("hit", "guard", "mixed_class_overlap")]
        self.assertEqual(kinds, ["mixed_class_overlap", "hit"])
        self.assertEqual(next(e for e in m.log if e["type"] == "hit")["guard_class"], "high")
        self.assertEqual(fs.run_replay(json.loads(json.dumps(doc))).digest(), doc["digest"])

    def test_jump_press_is_logged_as_unsupported_not_lost(self):
        m = fs.Match("panther_wraith", "forge_ape")
        pl.play_round(m, pl.ScriptPilot("3 jump\n"), pl.ScriptPilot(""), max_ticks=5)
        ev = [e for e in m.log if e["type"] == "input_unsupported"]
        self.assertEqual((len(ev), ev[0]["tick"], ev[0]["input"]), (1, 3, "jump"))

    def test_special_by_key_starts_the_move(self):
        m = fs.Match("forge_ape", "panther_wraith")
        pl.play_round(m, pl.ScriptPilot("2 special:SP2_offensive\n"), pl.ScriptPilot(""), max_ticks=3)
        self.assertIn(("move_start", "SP2_offensive"), [(e["type"], e.get("move")) for e in m.log])


if __name__ == "__main__":
    unittest.main()
