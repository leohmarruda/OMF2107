"""Tests for the fight sim viewer (draft, 2026-12-11): scene building, PNG output and a hidden-window smoke run.

Run from the project folder: python -m unittest robots/test_viewer.py
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fight_sim as fs  # noqa: E402
import pilot as pl  # noqa: E402
import viewer as vw  # noqa: E402


def drill_match(ticks=103):
    a = pl.ScriptPilot("1-80 forward\n81 special:SP1_signature\n")
    b = pl.ScriptPilot("1-140 crouch\n")
    m = fs.Match("rhino_bastion", "forge_ape")
    _, doc = pl.play_round(m, a, b, max_ticks=ticks)
    return m, doc


class SceneTests(unittest.TestCase):
    def test_scene_has_bodies_hitboxes_hud_and_ticker(self):
        m, _ = drill_match()
        scene = vw.build_scene(m)
        texts = [p[3] for p in scene if p[0] == "text"]
        self.assertTrue(any("Rhino Bastion" in t and "SP1_signature" in t for t in texts))
        self.assertTrue(any("Forge Ape" in t and "CROUCH" in t for t in texts))
        self.assertTrue(any("MIXED" in t for t in texts))
        self.assertTrue(any(t.startswith("58.") for t in texts))                       # timer, seconds left
        rings = [p for p in scene if p[0] == "oval" and p[5] is None and p[7] == 3 and p[6] in vw.HITBOX_GUARD_COLORS.values()]  # hitbox rings: 3 hitboxes, 2 ends each
        self.assertEqual(len(rings), 6)
        self.assertEqual({p[6] for p in rings}, {vw.HITBOX_GUARD_COLORS["high"], vw.HITBOX_GUARD_COLORS["low"]})

    def test_side_a_is_drawn_left_of_side_b_and_every_primitive_is_well_formed(self):
        m = fs.Match("panther_wraith", "forge_ape")
        scene = vw.build_scene(m)
        names = {p[3].split("  ")[0]: p[1] for p in scene if p[0] == "text" and p[3].split("  ")[0] in ("Panther Wraith", "Forge Ape")}
        self.assertLess(names["Panther Wraith"], names["Forge Ape"])
        sizes = {"line": 9, "rect": 9, "oval": 8, "text": 8, "poly": 5}
        for p in scene:
            self.assertEqual(len(p), sizes[p[0]], p[0])

    def test_round_end_overlay_and_paused(self):
        m = fs.Match("panther_wraith", "forge_ape")
        m.b.integrity = 0
        m._end_checks()
        texts = [p[3] for p in vw.build_scene(m, paused=True) if p[0] == "text"]
        self.assertIn("A WINS", texts)
        self.assertIn("PAUSED", texts)

    def test_event_text_covers_every_event_type(self):
        m, _ = drill_match()
        m.step({"A": {"fire": "rail"}, "B": {"jump": True}})
        for e in m.log:
            self.assertIsInstance(vw.event_text(e), str)


class ReadabilityTests(unittest.TestCase):
    def ram_round(self, ticks):
        m = fs.Match("rhino_bastion", "forge_ape", gap=0.3)
        pl.play_round(m, pl.ScriptPilot("1-30 forward\n31 S2\n"), pl.ScriptPilot("1-200 crouch\n"), max_ticks=ticks)
        return m

    def test_striking_part_is_outlined_and_move_phase_is_shown(self):
        m = self.ram_round(40)                                    # S2 starts at tick 31: startup 14 frames, so mid-startup here
        scene = vw.build_scene(m)
        self.assertTrue(any(p[0] == "text" and "S2 startup" in p[3] for p in scene))
        gold = [p for p in scene if p[0] in ("rect", "poly", "oval") and vw.WARN in p[-3:]]
        self.assertGreaterEqual(len(gold), 2)                      # the head box and the ram horn
        m = self.ram_round(31 + 15)
        self.assertTrue(any(p[0] == "text" and "S2 ACTIVE" in p[3] for p in vw.build_scene(m)))

    def test_struck_part_is_outlined_white_with_a_damage_marker_after_a_hit(self):
        m = self.ram_round(31 + 15)
        self.assertEqual(sum(1 for e in m.log if e["type"] == "hit"), 1)
        scene = vw.build_scene(m)
        self.assertTrue(any(p[0] == "text" and p[3].startswith("-1") and "S2" in p[3] for p in scene))
        self.assertTrue(any(p[0] == "rect" and p[6] == "#ffffff" for p in scene))      # the struck torso
        m2 = self.ram_round(31 + 15 + 60)                                                 # the marker fades after 45 ticks
        self.assertFalse(any(p[0] == "text" and p[3].startswith("-1") for p in vw.build_scene(m2)))

    def test_tapered_limbs_are_polygons(self):
        m = fs.Match("rhino_bastion", "panther_wraith")
        self.assertTrue(any(p[0] == "poly" and len(p[1]) == 4 for p in vw.build_scene(m)))


class OutputTests(unittest.TestCase):
    def test_png_is_written_for_a_replay_frame(self):
        m, doc = drill_match()
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "frame.png"
            vw.draw_png(vw.build_scene(m), str(out))
            self.assertGreater(out.stat().st_size, 5000)
            self.assertEqual(out.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_hidden_window_runs_play_and_watch_without_error(self):
        try:
            import tkinter
            tkinter.Tk().destroy()
        except Exception as exc:  # no display, or no Tk
            self.skipTest(f"no usable Tk: {exc}")
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "play.json"
            vw.main(["play", "rhino_bastion", "panther_wraith", "--a", "bot:pressure", "--b", "bot:guarder", "--out", str(out), "--smoke", "400"])
            self.assertTrue(out.exists())
            doc = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(fs.run_replay(doc).digest(), doc["digest"])   # a window-run round replays exactly
            self.assertGreater(len(doc["inputs"]), 5)
            vw.main(["watch", str(out), "--smoke", "300"])


if __name__ == "__main__":
    unittest.main()
