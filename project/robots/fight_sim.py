#!/usr/bin/env python3
"""Headless, deterministic test-build simulation for the first playable match (draft, 2026-12-11).

Implements the rules of ML2100_FIRST_PLAYABLE_MATCH.md and the design rulings of 2026-12-11 on top of the draft rigs and
moves in robots/roster_rigs and robots/roster_moves, so the match plan can be run and replayed before the engine has them.
Python 3, no dependencies beyond the repo's own modules. It is a rules harness, not a game: no rendering, no animation
blending beyond what the move data holds, no sound.

Rules, as the design rulings state them
- Tick rate 60 Hz (the move data's frame rate). A round is 3,600 ticks (60 s).
- Each mecha starts with an integrity pool of 100. A resolved hit that lands removes 1 point per authored impact; a
  successful guard removes 0. Zero integrity ends the round. At timeout the higher integrity wins; equal integrity, or both
  reaching zero on the same tick, is a draw.
- Mirrored start: root z = +D/2 for A and -D/2 for B, facing each other, with `gap` metres between the standing pushbox
  fronts (default 3.0). The spawn distance, arena bounds and build id are written to the log header.
- One resolution per defender and impact (an impact is one execution of a move): the first frame on which any hitbox
  touches the defender decides it. If several hitboxes touch on that frame, the first in authored hitbox order is used
  (the prototype tie-break) and, if their guard classes differ, a `mixed_class_overlap` event is logged for design review.
- Projectile pool: 6 charges per mecha shared by all eligible weapons. A shot spends one charge, which returns 60 ticks
  (1 s) after that shot, independently of the others. An empty pool rejects the shot. Switching weapons keeps the count and
  the timers (the pool does not look at the weapon). Projectile flight and damage are not modelled: the pool and its
  events are.
- Hits resolve from true 3D capsule-against-part geometry, the struck part decides the region (approved rule), the hitbox
  carries its own guard class.

Assumptions the rulings did not fix (placeholders, all in RULES below; change them there)
- Guard: a mecha that is idle and holding guard blocks `high` and `mid` hitboxes when standing and `low` and `mid` hitboxes
  when crouching.
- Walk speed 2.0 m/s for every mecha; no jump, no air stance (air moves and the jump input are not simulated yet); no
  hitstun, knockback or recovery penalty for being hit; a move's root travel (travel_m) is applied to the position when the
  move ends; the fighters cannot overlap pushboxes; arena half-length 8.0 m.
- Grab moves resolve like other hitboxes; grab contacts are not modelled.

Inputs, per tick and fighter: {"move": -1|0|1 (1 = towards the opponent), "crouch": bool, "guard": bool,
"attack": null or "S1"|"S2"|"C1"|"C2"|<a move id>, "fire": null or a weapon name, "jump": bool (logged as
unsupported)}. The attack button resolves to the
move id for the current stance (cS1 when crouching, and so on); a move id is used as given.

Usage:
  python robots/fight_sim.py demo                  run a scripted demo round and print the log summary
  python robots/fight_sim.py replay <file.json>    re-run a saved replay and verify that the log digest matches
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from contact_probe import hit_vs_part, load  # noqa: E402
from move_frames import hitboxes_at, parts_at, pose_at  # noqa: E402

BUILD_ID = "ml2100-fightsim-0.1"
TICK_HZ = 60
ROUND_TICKS = 60 * TICK_HZ
START_INTEGRITY = 100
POOL_SIZE = 6
POOL_RECOVERY_TICKS = 1 * TICK_HZ
RULES = {
    "walk_speed_m_per_s": 2.0,
    "arena_half_length_m": 8.0,
    "guard_blocks": {"stand": ("high", "mid"), "crouch": ("low", "mid")},
}
BUTTONS = ("S1", "S2", "C1", "C2")
SUBSTEPS = 4  # hitbox samples per tick, as in contact_probe.py


class ProjectilePool:
    """Shared pool of charges, each returning POOL_RECOVERY_TICKS after the shot that spent it."""

    def __init__(self, size=POOL_SIZE, recovery=POOL_RECOVERY_TICKS):
        self.size, self.recovery, self.returns = size, recovery, []

    def available(self, tick):
        return self.size - sum(1 for r in self.returns if r > tick)

    def fire(self, tick):
        """Spend a charge at this tick; False (and no change) if the pool is empty."""
        self.returns = [r for r in self.returns if r > tick]
        if len(self.returns) >= self.size:
            return False
        self.returns.append(tick + self.recovery)
        return True


class Fighter:
    def __init__(self, side, slug, z, facing):
        self.side, self.slug, self.z, self.facing = side, slug, z, facing  # facing -1: model front (-z) towards world -z
        self.doc, self.rig, self.moves = load(slug)
        self.by_id = {m["id"]: m for m in self.moves["moves"]}
        self.integrity = START_INTEGRITY
        self.pool = ProjectilePool()
        self.move = None       # current move dict
        self.frame = 0
        self.resolved = False  # this execution has already resolved against the defender
        self.crouching = False
        self.guarding = False

    def front(self):
        return self.doc["pushboxes"]["stand"]["front"]

    def back(self):
        return self.doc["pushboxes"]["stand"]["back"]

    def place(self, p):
        """Model-space point to world (fight axis z): a fighter facing +z is mirrored in x and z."""
        return [p[0], p[1], p[2] + self.z] if self.facing < 0 else [-p[0], p[1], -p[2] + self.z]

    def pose(self):
        if self.move:
            return pose_at(self.move, self.frame)
        return self.moves["stances"]["crouch" if self.crouching else "stand"]["pose"]

    def parts_world(self):
        out = []
        for p in parts_at(self.doc, self.rig, self.pose()):
            q = dict(p)
            for k in ("a", "b", "center"):
                if k in q:
                    q[k] = self.place(q[k])
            out.append(q)
        return out

    def live_hitboxes_world(self, at=None):
        """Live hitboxes in world space at frame `at` (default: the current frame, a fraction is allowed)."""
        if not self.move:
            return []
        out = []
        for h in hitboxes_at(self.rig, self.move, self.frame if at is None else at):
            q = dict(h)
            q["from"], q["to"] = self.place(h["from"]), self.place(h["to"])
            out.append(q)
        return out


class Match:
    def __init__(self, slug_a, slug_b, gap=3.0, build_id=BUILD_ID, rules=None):
        self.rules = {**RULES, **(rules or {})}
        probe = {s: load(s)[0]["pushboxes"]["stand"]["front"] for s in (slug_a, slug_b)}
        dist = gap + abs(probe[slug_a]) + abs(probe[slug_b])
        self.a = Fighter("A", slug_a, +dist / 2, -1)
        self.b = Fighter("B", slug_b, -dist / 2, +1)
        self.fighters = (self.a, self.b)
        self.tick = 0
        self.result = None
        self.log = [{"tick": 0, "type": "round_start", "build": build_id, "tick_hz": TICK_HZ, "round_ticks": ROUND_TICKS,
                     "mecha": {"A": slug_a, "B": slug_b}, "spawn_distance_m": round(dist - abs(probe[slug_a]) - abs(probe[slug_b]), 3),
                     "root_z": {"A": round(self.a.z, 3), "B": round(self.b.z, 3)},
                     "arena_half_length_m": self.rules["arena_half_length_m"], "integrity": START_INTEGRITY,
                     "projectile_pool": POOL_SIZE, "pool_recovery_ticks": POOL_RECOVERY_TICKS}]

    # -- helpers ---------------------------------------------------------------------------------------------
    def other(self, f):
        return self.b if f is self.a else self.a

    def gap(self):
        return (self.a.z + self.a.front()) - (self.b.z - self.b.front())

    def emit(self, type_, **kw):
        self.log.append({"tick": self.tick, "type": type_, **kw})

    def move_id(self, f, attack):
        if attack in BUTTONS:
            return ("c" if f.crouching else "") + attack
        return attack

    # -- one tick -------------------------------------------------------------------------------------------
    def step(self, inputs):
        """Advance one tick. inputs = {"A": {...}, "B": {...}}. Returns the result dict once the round has ended."""
        if self.result:
            return self.result
        self.tick += 1
        for f in self.fighters:
            self._control(f, inputs.get(f.side, {}))
        hits = [self._contacts(f) for f in self.fighters]  # both resolved from the start-of-tick state
        for f, h in zip(self.fighters, hits):
            if h:
                self._resolve(f, h)
        self._end_checks()
        return self.result

    def _control(self, f, inp):
        if f.move:
            f.frame += 1
            if f.frame > f.move["frames"]["total"]:
                f.z += f.facing * f.move.get("travel_m", 0.0)  # advance toward the opponent (world direction = facing)
                f.move, f.frame, f.resolved = None, 0, False
        if not f.move:
            f.crouching = bool(inp.get("crouch"))
            f.guarding = bool(inp.get("guard"))
            attack = inp.get("attack")
            if attack and not f.guarding:
                mid = self.move_id(f, attack)
                if mid in f.by_id and (f.by_id[mid]["stance"] != "air"):
                    f.move, f.frame, f.resolved = f.by_id[mid], 0, False
                    self.emit("move_start", side=f.side, move=mid)
            if not f.move and not f.guarding and not f.crouching:
                self._walk(f, inp.get("move", 0))
        if inp.get("jump"):  # not simulated yet (no jump arcs or air moves); logged so a pilot's press is not silently lost
            self.emit("input_unsupported", side=f.side, input="jump")
        if inp.get("fire"):
            ok = f.pool.fire(self.tick)
            self.emit("shot" if ok else "shot_rejected", side=f.side, weapon=inp["fire"], charges_left=f.pool.available(self.tick))

    def _walk(self, f, direction):
        if not direction:
            return
        step = self.rules["walk_speed_m_per_s"] / TICK_HZ * (1 if direction > 0 else -1)
        old = f.z
        f.z += step * f.facing  # towards the opponent is the facing direction in world z
        if direction > 0 and self.gap() < 0:
            f.z = old
        bound = self.rules["arena_half_length_m"]
        back_surface = f.z + f.back() if f.facing < 0 else f.z - f.back()  # A's back is towards +z, B's towards -z
        if abs(back_surface) > bound:
            f.z = old

    def _contacts(self, f):
        """Contacts of this fighter's live hitboxes on the defender at this tick; None if nothing to resolve."""
        if not f.move or f.resolved:
            return None
        d = self.other(f)
        parts = None
        for k in range(SUBSTEPS):  # sub-frame samples inside this tick, so a fast move cannot step over a thin part
            at = f.frame - 1 + (k + 1) / SUBSTEPS
            hbs = f.live_hitboxes_world(at)
            if not hbs:
                continue
            parts = parts or d.parts_world()
            found = []
            for i, h in enumerate(hbs):
                best = min(((hit_vs_part(h, p), p) for p in parts), key=lambda t: t[0])
                if best[0] <= 0:
                    found.append({"hitbox": i, "guard": h["guard"], "part": best[1]["name"], "region": best[1]["region"],
                                  "margin_m": round(best[0], 3), "at": at})
            if found:
                return found  # the first sub-sample with any contact decides; its hitboxes are the same-frame set
        return None

    def _resolve(self, f, found):
        d = self.other(f)
        f.resolved = True
        chosen = found[0]  # authored hitbox order is the list order
        classes = sorted({c["guard"] for c in found})
        if len(classes) > 1:
            self.emit("mixed_class_overlap", attacker=f.side, move=f.move["id"], frame=f.frame, subframe=chosen["at"],
                      contacting=[(c["hitbox"], c["guard"]) for c in found], selected=chosen["hitbox"])
        blocked = d.guarding and not d.move and chosen["guard"] in self.rules["guard_blocks"]["crouch" if d.crouching else "stand"]
        if blocked:
            self.emit("guard", attacker=f.side, defender=d.side, move=f.move["id"], frame=f.frame, subframe=chosen["at"], hitbox=chosen["hitbox"],
                      guard_class=chosen["guard"], part=chosen["part"], region=chosen["region"], damage=0)
        else:
            d.integrity = max(0, d.integrity - 1)
            self.emit("hit", attacker=f.side, defender=d.side, move=f.move["id"], frame=f.frame, subframe=chosen["at"], hitbox=chosen["hitbox"],
                      guard_class=chosen["guard"], part=chosen["part"], region=chosen["region"], damage=1,
                      integrity={"A": self.a.integrity, "B": self.b.integrity})

    def _end_checks(self):
        ia, ib = self.a.integrity, self.b.integrity
        if ia == 0 or ib == 0:
            winner = "draw" if ia == ib else ("A" if ib == 0 else "B")
            self._finish(winner, "knockout")
        elif self.tick >= ROUND_TICKS:
            self._finish("draw" if ia == ib else ("A" if ia > ib else "B"), "timeout")

    def _finish(self, winner, reason):
        self.result = {"winner": winner, "reason": reason, "tick": self.tick, "integrity": {"A": self.a.integrity, "B": self.b.integrity}}
        self.emit("round_end", **{k: v for k, v in self.result.items() if k != "tick"})

    # -- replay -----------------------------------------------------------------------------------------------
    def run(self, inputs_by_tick):
        for inp in inputs_by_tick:
            if self.step(inp):
                break
        return self.result

    def digest(self):
        return hashlib.sha256(json.dumps(self.log, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def replay_doc(match, inputs):
    return {"build": BUILD_ID, "mecha": {"A": match.a.slug, "B": match.b.slug}, "gap": match.log[0]["spawn_distance_m"],
            "inputs": inputs, "digest": match.digest(), "result": match.result}


def run_replay(doc):
    m = Match(doc["mecha"]["A"], doc["mecha"]["B"], gap=doc["gap"], build_id=doc["build"])
    m.run(doc["inputs"])
    return m


def demo():
    """Rhino walks in and swings; Panther guards low, then fires; shows hits, a guard and the pool."""
    inputs = [{"A": {"move": 1}, "B": {"guard": True}} for _ in range(40)]
    inputs += [{"A": {"attack": "S1"}, "B": {"guard": True, "crouch": True}}] + [{}] * 30
    inputs += [{"A": {"attack": "S2"}, "B": {"fire": "rail" if i % 2 else "arc"}} for i in range(1)] + [{}] * 40
    m = Match("rhino_bastion", "panther_wraith")
    m.run(inputs)
    return m, inputs


def main(argv):
    if argv[:1] == ["demo"]:
        m, inputs = demo()
        for e in m.log:
            print(json.dumps(e))
        print("digest", m.digest())
        return 0
    if argv[:1] == ["replay"] and len(argv) == 2:
        doc = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        m = run_replay(doc)
        ok = m.digest() == doc["digest"]
        print("replay", "MATCHES" if ok else "DIFFERS", m.digest())
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
