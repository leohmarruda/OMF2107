#!/usr/bin/env python3
"""Pilot input layer for the headless fight simulation (draft, 2026-12-11).

Turns what a pilot does (keys held, a script, a recording, a bot's decision) into the per-tick inputs `fight_sim.Match`
takes, with the one shared control scheme of the first playable build: four strike buttons (S1, S2, C1, C2), forward and
back (relative to the mecha's facing), crouch, jump and guard. No mecha-specific remap: every mecha gets the same
buttons, and the move behind a button is whatever the mecha's data says for that button and stance.

Controls (`Controls`)
- forward / back / crouch / guard are held states. Jump and the four strike buttons act on the press (the tick the key
  goes down); a held key does not repeat.
- Input buffer: a strike pressed while the mecha is busy (in a move) is kept for BUFFER_TICKS ticks and fires on the first
  idle tick. Placeholder, set to 4 ticks (about 67 ms); 0 turns it off. The rulings do not fix a value.
- A strike pressed while guard is held is dropped (the sim ignores attacks while guarding).
- Special moves have no input sequences yet (R24 is not started): the key `special:<move id>` (for example
  `special:SP1_signature`) fires that move on press, as a stand-in.
- Jump is passed to the sim, which logs `input_unsupported` (jump arcs and air moves are not simulated yet).

Pilots (all return the set of keys down for a tick, from a `view` of the match)
- `ScriptPilot(text)`: lines "start[-end] key key ..." in ticks (inclusive, the first simulated tick is 1, '#' starts a
  comment), for drills.
- `RecordedPilot(key_sets)`: plays back recorded key sets.
- `BotPilot(style, seed)`: styles `pressure`, `poker`, `guarder`; deterministic for a given seed.
- `KeyboardPilot(keymap)`: a human at a Windows terminal. A terminal reports key presses, not releases, so a pressed
  movement, crouch or guard key counts as held for HOLD_TICKS ticks and refreshes while the key repeats.

Usage:
  python robots/pilot.py bots <mecha_a> <mecha_b> <style_a> <style_b> [--seed N] [--ticks N] [--out replay.json]
  python robots/pilot.py script <mecha_a> <mecha_b> <script_a.txt> <script_b.txt> [--ticks N] [--out replay.json]   (ends 60 ticks after the last scripted tick)
  python robots/pilot.py play <mecha_a> <mecha_b> [--a human|bot:<style>] [--b human|bot:<style>]   (Windows, real time)
  python robots/pilot.py verify <replay.json>                                                       re-run and compare the digest
"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fight_sim as fs  # noqa: E402

BUFFER_TICKS = 4
HOLD_TICKS = 10
STRIKES = ("S1", "S2", "C1", "C2")
HELD = ("forward", "back", "crouch", "guard")
KEYS = HELD + ("jump",) + STRIKES

DEFAULT_KEYMAPS = {
    "A": {"d": "forward", "a": "back", "s": "crouch", "w": "jump", "g": "guard", "u": "S1", "i": "S2", "j": "C1", "k": "C2"},
    "B": {"6": "forward", "4": "back", "5": "crouch", "8": "jump", "0": "guard", "7": "S1", "9": "S2", "1": "C1", "3": "C2"},
}


class Controls:
    """Keys down this tick -> one sim input dict, with edge detection and the input buffer."""

    def __init__(self, buffer_ticks=BUFFER_TICKS):
        self.buffer_ticks = buffer_ticks
        self.prev = set()
        self.pending = None   # [button or move id, ticks left]

    def step(self, down, busy):
        down = set(down)
        pressed = down - self.prev
        self.prev = down
        inp = {}
        direction = ("forward" in down) - ("back" in down)
        if direction:
            inp["move"] = direction
        if "crouch" in down:
            inp["crouch"] = True
        if "guard" in down:
            inp["guard"] = True
        if "jump" in pressed:
            inp["jump"] = True
        press = next((b for b in STRIKES if b in pressed), None) or next(
            (k.split(":", 1)[1] for k in sorted(pressed) if k.startswith("special:")), None)
        if press:
            self.pending = [press, self.buffer_ticks + 1]
        if self.pending:
            self.pending[1] -= 1
            if "guard" in down:
                self.pending = None
            elif not busy:
                inp["attack"] = self.pending[0]
                self.pending = None
            elif self.pending[1] <= 0:
                self.pending = None
        return inp


def view_of(match, side):
    """What a pilot may know: own and opponent state at the start of the tick."""
    me = match.a if side == "A" else match.b
    op = match.other(me)

    def threat(f):
        if not f.move:
            return None
        fr = f.move["frames"]
        return {"move": f.move["id"], "frame": f.frame, "startup_left": max(0, fr["startup"] - f.frame),
                "live": fr["startup"] < f.frame <= fr["startup"] + fr["active"],
                "guard": f.move["hitboxes"][0]["guard"]}
    return {"tick": match.tick, "gap": match.gap(), "busy": bool(me.move), "me": threat(me), "opp": threat(op),
            "integrity": {"me": me.integrity, "opp": op.integrity}, "charges": me.pool.available(match.tick),
            "reach": reach_table(me)}


_REACH = {}


def reach_table(f):
    """Per button, the stand and crouch move's reach beyond the standing pushbox front and its startup: {button: (reach, startup)}."""
    key = f.slug
    if key not in _REACH:
        front = f.front()
        out = {}
        for b in STRIKES:
            for prefix in ("", "c"):
                m = f.by_id.get(prefix + b)
                if m:
                    out[prefix + b] = (max(front - h["world_at_active"]["to"][2] for h in m["hitboxes"]), m["frames"]["startup"])
        _REACH[key] = out
    return _REACH[key]


class ScriptPilot:
    name = "script"

    def __init__(self, text):
        self.rows = []
        for n, line in enumerate(text.splitlines(), 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            head, *keys = line.split()
            a, _, b = head.partition("-")
            try:
                lo, hi = int(a), int(b or a)
            except ValueError:
                raise ValueError(f"script line {n}: expected 'start[-end] keys', got {line!r}")
            bad = [k for k in keys if k not in KEYS and not k.startswith("special:")]
            if bad or hi < lo:
                raise ValueError(f"script line {n}: unknown key or bad range: {bad or head}")
            self.rows.append((lo, hi, set(keys)))

    def keys(self, view):
        t = view["tick"] + 1  # the tick about to be simulated
        return set().union(*(k for lo, hi, k in self.rows if lo <= t <= hi)) if self.rows else set()


class RecordedPilot:
    name = "recorded"

    def __init__(self, key_sets):
        self.key_sets = [set(k) for k in key_sets]

    def keys(self, view):
        t = view["tick"]  # index of the tick about to be simulated
        return self.key_sets[t] if 0 <= t < len(self.key_sets) else set()


class BotPilot:
    """Distance-based bots, deterministic for a seed. They read only the view, never the sim internals."""

    STYLES = ("pressure", "poker", "guarder")

    def __init__(self, style="pressure", seed=0):
        if style not in self.STYLES:
            raise ValueError(f"bot style must be one of {self.STYLES}")
        self.style, self.rng, self.name = style, random.Random(seed), f"bot:{style}"
        self.cooldown = 0
        self.retreat = 0

    def _choose(self, view, crouch=False):
        """A button whose move reaches the gap, preferring the fastest startup; None if nothing reaches."""
        gap = view["gap"]
        ok = [(su, b) for b in STRIKES for key in [("c" if crouch else "") + b]
              for (r, su) in [view["reach"].get(key, (-1, 0))] if r >= gap]
        if not ok:
            return None
        ok.sort()
        return self.rng.choice(ok[: max(1, min(2, len(ok)))])[1]

    def keys(self, view):
        k = set()
        gap, opp, me = view["gap"], view["opp"], view["me"]
        best = max((r for r, _ in view["reach"].values()), default=0.5)
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.style == "guarder" and opp and (opp["live"] or opp["startup_left"] <= 8) and gap <= best + 1.5 and not view["busy"]:
            k.add("guard")
            if opp["guard"] == "low":
                k.add("crouch")
            return k
        if self.retreat > 0:
            self.retreat -= 1
            k.add("back")
            return k
        if view["busy"]:
            return k
        low = self.rng.random() < 0.2
        choice = self._choose(view, crouch=low)
        if choice and self.cooldown == 0:
            k.add(choice)
            if low:
                k.add("crouch")
            self.cooldown = self.rng.randint(8, 24)
            if self.style == "poker":
                self.retreat = self.rng.randint(15, 30)
            return k
        want = best + (0.25 if self.style == "poker" else -0.1)
        if gap > want:
            k.add("forward")
        elif self.style == "poker" and gap < want - 0.3:
            k.add("back")
        return k


class KeyboardPilot:
    """A human at a Windows terminal. `read_keys` returns the characters pressed since the last call (msvcrt by default)."""

    def __init__(self, side="A", keymap=None, read_keys=None):
        self.name = f"human:{side}"
        self.keymap = keymap or DEFAULT_KEYMAPS[side]
        self.read_keys = read_keys or self._msvcrt_keys
        self.hold = {}  # held key -> ticks left
        self.quit = False

    @staticmethod
    def _msvcrt_keys():
        import msvcrt
        out = []
        while msvcrt.kbhit():
            out.append(msvcrt.getwch())
        return out

    def keys(self, view):
        fresh = set()
        for ch in self.read_keys():
            if ch == "\x1b":
                self.quit = True
            key = self.keymap.get(ch.lower())
            if key in HELD:
                self.hold[key] = HOLD_TICKS
            elif key:
                fresh.add(key)  # jump and strikes: down for this tick only, so each press is one edge
        down = {k for k, n in self.hold.items() if n > 0} | fresh
        self.hold = {k: n - 1 for k, n in self.hold.items() if n > 1}
        return down


class RoundRunner:
    """One round, one tick at a time: pilots -> controls -> sim. `doc()` gives the replay."""

    def __init__(self, match, pilot_a, pilot_b, controls=(None, None)):
        self.match, self.pilots = match, (pilot_a, pilot_b)
        self.ctl = [controls[0] or Controls(), controls[1] or Controls()]
        self.recorded = {"A": [], "B": []}
        self.inputs = []

    @property
    def quit(self):
        return any(getattr(p, "quit", False) for p in self.pilots)

    def step(self):
        m = self.match
        views = {s: view_of(m, s) for s in "AB"}
        inp = {}
        for side, pilot, c in (("A", self.pilots[0], self.ctl[0]), ("B", self.pilots[1], self.ctl[1])):
            down = pilot.keys(views[side])
            self.recorded[side].append(sorted(down))
            inp[side] = c.step(down, views[side]["busy"])
        self.inputs.append(inp)
        m.step(inp)
        return inp

    def doc(self):
        d = fs.replay_doc(self.match, self.inputs)
        d["pilots"] = {"A": self.pilots[0].name, "B": self.pilots[1].name}
        d["controls"] = {"buffer_ticks": self.ctl[0].buffer_ticks, "hold_ticks": HOLD_TICKS}
        d["keys"] = self.recorded
        return d


def play_round(match, pilot_a, pilot_b, max_ticks=fs.ROUND_TICKS, controls=(None, None), on_tick=None):
    """Run a round with two pilots; returns (result, replay doc). The doc replays with fight_sim.run_replay."""
    run = RoundRunner(match, pilot_a, pilot_b, controls)
    while match.result is None and match.tick < max_ticks:
        inp = run.step()
        if on_tick:
            on_tick(match, inp)
        if run.quit:
            break
    return match.result, run.doc()


def summary(match):
    ev = match.log
    n = lambda t: sum(1 for e in ev if e["type"] == t)
    first = next((e for e in ev if e["type"] == "hit"), None)
    return {"result": match.result, "ticks": match.tick, "hits": n("hit"), "guards": n("guard"), "shots": n("shot"),
            "rejected_shots": n("shot_rejected"), "mixed_class_overlaps": n("mixed_class_overlap"),
            "first_clean_hit": None if not first else {k: first[k] for k in ("tick", "attacker", "move", "guard_class", "part")}}


def _render(match, inp):
    if match.tick % 6:
        return
    last = next((e for e in reversed(match.log) if e["type"] in ("hit", "guard", "shot", "shot_rejected", "mixed_class_overlap")), None)
    sys.stdout.write(f"\r t={match.tick/fs.TICK_HZ:5.1f}s  A {match.a.integrity:3d}  B {match.b.integrity:3d}  gap {match.gap():4.1f} m  "
                     f"{(last['type'] + ' ' + str(last.get('move', last.get('weapon', '')))) if last else '':<28}")
    sys.stdout.flush()


def make_pilot(spec, side, seed):
    if spec == "human":
        return KeyboardPilot(side)
    if spec.startswith("bot:"):
        return BotPilot(spec[4:], seed)
    raise SystemExit(f"unknown pilot {spec!r}: use human or bot:<style>")


def _opt(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main(argv):
    cmd, rest = (argv[0], argv[1:]) if argv else ("", [])
    out = _opt(rest, "--out")
    if cmd == "bots" and len(rest) >= 4:
        seed = int(_opt(rest, "--seed", 0))
        m = fs.Match(rest[0], rest[1])
        _, doc = play_round(m, BotPilot(rest[2], seed), BotPilot(rest[3], seed + 1), max_ticks=int(_opt(rest, "--ticks", fs.ROUND_TICKS)))
    elif cmd == "script" and len(rest) >= 4:
        m = fs.Match(rest[0], rest[1])
        sa, sb = (ScriptPilot(Path(f).read_text(encoding="utf-8")) for f in rest[2:4])
        # a drill ends 60 ticks (1 s) after its last scripted tick unless --ticks says otherwise
        last = max((hi for sp in (sa, sb) for _, hi, _ in sp.rows), default=0)
        _, doc = play_round(m, sa, sb, max_ticks=int(_opt(rest, "--ticks", min(fs.ROUND_TICKS, last + 60))))
    elif cmd == "play" and len(rest) >= 2:
        m = fs.Match(rest[0], rest[1])
        a, b = make_pilot(_opt(rest, "--a", "human"), "A", 0), make_pilot(_opt(rest, "--b", "bot:poker"), "B", 1)
        step = 1 / fs.TICK_HZ
        t0 = time.perf_counter()
        n = [0]

        def pace(match, inp):
            _render(match, inp)
            n[0] += 1
            wait = t0 + n[0] * step - time.perf_counter()
            if wait > 0:
                time.sleep(wait)
        _, doc = play_round(m, a, b, on_tick=pace)
        print()
    elif cmd == "verify" and len(rest) == 1:
        doc = json.loads(Path(rest[0]).read_text(encoding="utf-8"))
        ok = fs.run_replay(doc).digest() == doc["digest"]
        print("replay", "MATCHES" if ok else "DIFFERS")
        return 0 if ok else 1
    else:
        print(__doc__)
        return 2
    print(json.dumps(summary(m)))
    if out:
        Path(out).write_text(json.dumps(doc), encoding="utf-8")
        print("replay ->", out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
