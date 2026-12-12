#!/usr/bin/env python3
"""Side-view window for the headless fight simulation (draft, 2026-12-11).

Draws the three draft mechas from the sim's own state: the hurtbox parts as they stand in the current pose, the live hitboxes
in red, the pushboxes as dashed outlines, integrity bars, the round timer, projectile charges, the guard and crouch state
and a ticker of the last events. The view is from the side: the fight axis (world z) runs left to right, side A starts on
the left facing right, the floor is y = 0 and the scale is in metres. Nothing here changes the rules; it only shows them.

One scene builder feeds two backends: a Tk window (live play with real key down and up events, or watching a replay) and a
PNG renderer (Pillow) so a frame can be checked or attached to a bug report without opening a window.

Keys (play): side A  d forward, a back, s crouch, w jump, g guard, u S1, i S2, j C1, k C2
             side B  6 forward, 4 back, 5 crouch, 8 jump, 0 guard, 7 S1, 9 S2, 1 C1, 3 C2
             P or Space pause, Esc quit.  (Watch: P or Space pause, Left/Right step 10 ticks while paused, Up/Down speed.)

Usage:
  python robots/viewer.py play <mecha_a> <mecha_b> [--a human|bot:<style>] [--b human|bot:<style>] [--seed N] [--out replay.json]
  python robots/viewer.py watch <replay.json>
  python robots/viewer.py shot <replay.json> <tick> <out.png>      render one frame to a PNG
"""
import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fight_sim as fs  # noqa: E402
import pilot as pl  # noqa: E402

W, H = 1280, 720
BG, FLOOR, GRID = "#14161c", "#2b2f3a", "#20242d"
COLORS = {"A": ("#4aa3ff", "#2a6db3"), "B": ("#ff9f43", "#b36b1f")}  # fill, darker (far-side limbs)
LIGHT = {"A": "#a6d2ff", "B": "#ffd0a0"}  # top-edge highlight per side
SKY_TOP, SKY_BOTTOM = (10, 12, 18), (30, 36, 52)
HIT, TEXT, DIM, OK, WARN = "#ff4d4d", "#e6e6e6", "#8b93a3", "#5fd38d", "#ffd166"
HITBOX_GUARD_COLORS = {"high": "#ff4d4d", "mid": "#ffd166", "low": "#6ee7ff"}
EVENT_TYPES = ("hit", "guard", "shot", "shot_rejected", "mixed_class_overlap", "input_unsupported", "round_end")


# ---------------------------------------------------------------------------------------------------------------------
# Scene: a list of primitives, independent of the backend
#   ("line", x1, y1, x2, y2, width, color, round_caps, dash)   ("rect", x1, y1, x2, y2, fill, outline, width, dash)
#   ("oval", x1, y1, x2, y2, fill, outline, width)               ("text", x, y, string, color, size, anchor, bold)
#   ("poly", [(x, y), ...], fill, outline, width)
# ---------------------------------------------------------------------------------------------------------------------
def event_text(e):
    t = e["type"]
    who = e.get("attacker") or e.get("side") or ""
    if t in ("hit", "guard"):
        return f"{e['tick']:5d}  {t.upper():5s} {e['attacker']}->{e['defender']} {e['move']} {e['guard_class']} on {e['part']}"
    if t == "mixed_class_overlap":
        return f"{e['tick']:5d}  MIXED {who} {e['move']}: touching {e['contacting']}, hitbox {e['selected']} decides"
    if t in ("shot", "shot_rejected"):
        return f"{e['tick']:5d}  {'SHOT' if t == 'shot' else 'NO CHARGE'} {who} {e['weapon']} ({e['charges_left']} left)"
    if t == "input_unsupported":
        return f"{e['tick']:5d}  {who} {e['input']} is not simulated yet"
    if t == "round_end":
        return f"{e['tick']:5d}  ROUND OVER: {e['winner']} ({e['reason']})"
    return f"{e['tick']:5d}  {t}"


def build_scene(match, w=W, h=H, labels=("A", "B"), paused=False, controls_hint=""):
    a, b = match.a, match.b
    mid_z = (a.z + b.z) / 2
    half = max(abs(a.z - b.z) / 2 + 3.2, 5.5)
    scale = min(w / (2 * half), h * 0.62 / 4.0)
    ground = h * 0.80

    def sx(z):
        return w / 2 - (z - mid_z) * scale   # +z is to the left of the screen, so A (at +z, facing -z) is on the left facing right

    def sy(y):
        return ground - y * scale

    out = [("rect", 0, 0, w, h, BG, None, 0, None)]
    bands = 24                                      # vertical gradient made of flat bands
    for i in range(bands):
        t = i / (bands - 1)
        col = "#%02x%02x%02x" % tuple(int(SKY_TOP[c] + (SKY_BOTTOM[c] - SKY_TOP[c]) * t) for c in range(3))
        out.append(("rect", 0, ground * i / bands, w, ground * (i + 1) / bands + 1, col, None, 0, None))
    out += [("rect", 0, ground, w, h, FLOOR, None, 0, None), ("rect", 0, ground, w, ground + 3, "#3b4150", None, 0, None),
            ("line", 0, ground, w, ground, 2, "#566075", False, None)]
    k = -int(half * 2)
    while k <= int(half * 2):                      # one-metre ticks on the floor
        x = sx(mid_z + k)
        out.append(("line", x, ground, x, ground + (10 if k % 5 == 0 else 5), 1, DIM if k % 5 == 0 else GRID, False, None))
        k += 1
    wall = match.rules["arena_half_length_m"]
    for z in (wall, -wall):
        if abs(sx(z) - w / 2) < w / 2:
            out.append(("line", sx(z), ground - 4 * scale, sx(z), ground, 3, WARN, False, (6, 4)))

    def part_prims(p, fill, outline, ow, hi=None):
        """Primitives for one hurtbox part: boxes as rectangles, spheres as circles, limbs as tapered shapes (a capsule also
        gets round ends), seen from the side."""
        if p["kind"] == "box":
            cz, cy = p["center"][2], p["center"][1]
            x1, y1, x2, y2 = sx(cz + p["half"][2]), sy(cy + p["half"][1]), sx(cz - p["half"][2]), sy(cy - p["half"][1])
            prim = [("rect", x1, y1, x2, y2, fill, outline, ow, None)]
            if hi and fill and y2 - y1 > 6 and x2 - x1 > 6:   # lit top edge
                prim.append(("line", x1 + 2, y1 + 2, x2 - 2, y1 + 2, 2, hi, False, None))
            return prim
        if p["kind"] == "sphere":
            r = p["ra"] * scale
            return [("oval", sx(p["a"][2]) - r, sy(p["a"][1]) - r, sx(p["a"][2]) + r, sy(p["a"][1]) + r, fill, outline, ow)]
        ax, ay, bx, by = sx(p["a"][2]), sy(p["a"][1]), sx(p["b"][2]), sy(p["b"][1])
        ra, rb = max(1.5, p["ra"] * scale), max(1.5, p["rb"] * scale)
        dx, dy = bx - ax, by - ay
        n = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / n, dx / n
        prims = [("poly", [(ax + nx * ra, ay + ny * ra), (bx + nx * rb, by + ny * rb), (bx - nx * rb, by - ny * rb), (ax - nx * ra, ay - ny * ra)],
                  fill, outline, ow)]
        if p["kind"] == "capsule":
            prims += [("oval", ax - ra, ay - ra, ax + ra, ay + ra, fill, outline, ow), ("oval", bx - rb, by - rb, bx + rb, by + rb, fill, outline, ow)]
        return prims

    def part_center(p):
        if p["kind"] == "box":
            return p["center"]
        return [(p["a"][i] + p["b"][i]) / 2 for i in range(3)]

    recent = [e for e in match.log if e["type"] in ("hit", "guard") and 0 <= match.tick - e["tick"] <= 45]
    order = sorted((a, b), key=lambda f: bool(f.live_hitboxes_world()))   # the fighter that is striking is drawn last, on top
    overlay = []
    for f in order:
        fill, far = COLORS[f.side]
        pb = f.doc["pushboxes"]["crouch" if f.crouching and not f.move else "stand"]
        z1, z2 = f.place([0, 0, pb["front"]])[2], f.place([0, 0, pb["back"]])[2]
        out.append(("rect", sx(max(z1, z2)), sy(pb["height"]), sx(min(z1, z2)), sy(0), None, DIM, 1, (3, 3)))
        parts = f.parts_world()
        sw = abs(sx(z1) - sx(z2)) * 0.5
        out.append(("oval", sx(f.z) - sw, ground - 7, sx(f.z) + sw, ground + 9, "#0c0e13", None, 0))
        for p in sorted(parts, key=lambda q: 0 if "_-1" in q["name"] else 1):
            out += part_prims(p, far if "_-1" in p["name"] else fill, "#0d0f14" if p["kind"] != "capsule" else None, 1,
                                   None if "_-1" in p["name"] else LIGHT[f.side])
        for e in recent:                                # the part that was struck, outlined in white for 45 ticks
            if e["defender"] == f.side:
                struck = next((q for q in parts if q["name"] == e["part"]), None)
                if struck:
                    overlay += part_prims(struck, None, "#ffffff", 3)
                    z, y = part_center(struck)[2], part_center(struck)[1]
                    age = match.tick - e["tick"]
                    if age <= 12:                       # short burst: ring and spokes (red for a hit, green for a guard)
                        bc = HIT if e["type"] == "hit" else "#9be37f"
                        r0 = (0.12 + age * 0.035) * scale
                        out_x, out_y = sx(z), sy(y)
                        overlay.append(("oval", out_x - r0, out_y - r0, out_x + r0, out_y + r0, None, bc, 2))
                        for k in range(8):
                            ang = k * math.pi / 4
                            overlay.append(("line", out_x + math.cos(ang) * r0 * 1.15, out_y + math.sin(ang) * r0 * 1.15,
                                            out_x + math.cos(ang) * r0 * 1.7, out_y + math.sin(ang) * r0 * 1.7, 2, bc, True, None))
                    txt = ("-1" if e["type"] == "hit" else "BLOCKED") + f"   {e['move']} ({e['guard_class']}) -> {e['part']}"
                    top = f.doc["pushboxes"]["stand"]["height"]
                    overlay.append(("text", sx(f.z), sy(top) - 38 - age * 0.8, txt, HIT if e["type"] == "hit" else "#9be37f", 15, "s", True))
        if f.move:                                      # the parts the move strikes with, outlined in gold for the whole move
            weapon = {j for hb in f.move["hitboxes"] for j in (hb.get("from"), hb.get("to"), hb.get("joint")) if j}
            for q in parts:
                if q["joint"] in weapon:
                    overlay += part_prims(q, None, WARN, 2)
        for hb in f.live_hitboxes_world():
            c = HITBOX_GUARD_COLORS[hb["guard"]]
            r = hb["radius"] * scale
            for end in ("from", "to"):
                overlay.append(("oval", sx(hb[end][2]) - r, sy(hb[end][1]) - r, sx(hb[end][2]) + r, sy(hb[end][1]) + r, None, c, 3))
            overlay.append(("line", sx(hb["from"][2]), sy(hb["from"][1]), sx(hb["to"][2]), sy(hb["to"][1]), 2, c, False, None))
            overlay.append(("text", sx(hb["to"][2]), sy(hb["to"][1]) - r - 4, f"{hb['striking_part_region']} hitbox ({hb['guard']})", c, 11, "s", True))
        if f.move:
            fr = f.move["frames"]
            phase = (f"startup {f.frame}/{fr['startup']}" if f.frame <= fr["startup"]
                     else ("ACTIVE" if f.frame <= fr["startup"] + fr["active"] else f"recovery {f.frame - fr['startup'] - fr['active']}/{fr['recovery']}"))
            mark = f"{f.move['id']} {phase}"
        else:
            mark = "GUARD" if f.guarding else ("CROUCH" if f.crouching else "")
        if f.guarding and not f.move:
            gz = sx(f.place([0, 0, f.front() - 0.05])[2])
            overlay.append(("rect", gz - 5, sy(pb["height"] * 0.9), gz + 5, sy(0.1), None, "#9be37f", 4, None))
        overlay.append(("text", sx(f.z), sy(pb["height"]) - 10, f"{f.slug.replace('_', ' ').title()}  {mark}", fill, 14, "s", True))
    out += overlay

    # HUD
    bw = w * 0.38
    for f, x0, label in ((a, 24, labels[0]), (b, w - 24 - bw, labels[1])):
        fill, _ = COLORS[f.side]
        frac = f.integrity / fs.START_INTEGRITY
        bx1 = x0 + bw * frac if f is a else x0 + bw - bw * frac
        bx0 = x0 if f is a else bx1
        bx1 = bx1 if f is a else x0 + bw
        out += [("rect", x0 - 3, 17, x0 + bw + 3, 47, "#0d0f14", "#3a4050", 1, None),
                ("rect", x0, 20, x0 + bw, 44, "#232733", None, 0, None),
                ("rect", bx0, 20, bx1, 44, fill, None, 0, None),
                ("rect", bx0, 20, bx1, 26, LIGHT[f.side], None, 0, None),
                *[("line", x0 + bw * q / 10, 20, x0 + bw * q / 10, 44, 1, "#0d0f14", False, None) for q in range(1, 10)],
                ("text", x0, 50, f"{f.side}  {f.slug.replace('_', ' ').title()}  ({label})", fill, 13, "nw", True),
                ("text", x0 + bw, 50, f"{f.integrity}", TEXT, 13, "ne", True)]
        for i in range(fs.POOL_SIZE):
            have = i < f.pool.available(match.tick)
            px = x0 + i * 20 if f is a else x0 + bw - 14 - i * 20
            out.append(("oval", px, 71, px + 14, 85, fill if have else "#232733", fill, 1))
        out.append(("text", x0 if f is a else x0 + bw, 90, "charges", DIM, 10, "nw" if f is a else "ne", False))
    left = max(0, fs.ROUND_TICKS - match.tick) / fs.TICK_HZ
    out += [("rect", w / 2 - 54, 12, w / 2 + 54, 58, "#0d0f14", "#3a4050", 1, None),
            ("text", w / 2, 18, f"{left:4.1f}", TEXT, 30, "n", True),
            ("text", w / 2, 62, f"gap {match.gap():.2f} m", DIM, 12, "n", False)]

    xa, xb = sx(a.z), sx(b.z)
    out += [("line", xa, ground + 24, xb, ground + 24, 1, DIM, False, (4, 3)),
            ("line", xa, ground + 18, xa, ground + 26, 1, DIM, False, None), ("line", xb, ground + 18, xb, ground + 26, 1, DIM, False, None)]
    out.append(("rect", 14, h - 104, w * 0.5, h - 8, "#0d0f14", "#2a2f3b", 1, None))
    log = [e for e in match.log if e["type"] in EVENT_TYPES][-6:]
    for i, e in enumerate(log):
        col = HIT if e["type"] == "hit" else ("#9be37f" if e["type"] == "guard" else (WARN if e["type"] in ("mixed_class_overlap", "shot_rejected") else TEXT))
        out.append(("text", 24, h - 98 + i * 15, event_text(e), col, 11, "nw", False))
    out.append(("text", 300, ground + 8, "gold outline = striking part", WARN, 10, "nw", False))
    out.append(("text", 24, ground + 8, "hitbox rings:  high", HIT, 10, "nw", False))
    out.append(("text", 180, ground + 8, "mid", WARN, 10, "nw", False))
    out.append(("text", 215, ground + 8, "low", "#6ee7ff", 10, "nw", False))
    if controls_hint:
        out.append(("text", w - 24, h - 24, controls_hint, DIM, 10, "se", False))
    if paused:
        out.append(("text", w / 2, h * 0.30, "PAUSED", WARN, 36, "center", True))
    if match.result:
        r = match.result
        msg = "DRAW" if r["winner"] == "draw" else f"{r['winner']} WINS"
        out += [("text", w / 2, h * 0.22, msg, TEXT, 44, "center", True),
                ("text", w / 2, h * 0.22 + 44, f"{r['reason']}  ·  A {r['integrity']['A']}  B {r['integrity']['B']}  ·  Esc to close", DIM, 14, "center", False)]
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Backends
# ---------------------------------------------------------------------------------------------------------------------
def draw_png(scene, path, w=W, h=H):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)

    def font(size, bold):
        for name in (("consolab.ttf" if bold else "consola.ttf"), "arial.ttf"):
            try:
                return ImageFont.truetype(name, int(size * 1.3))
            except OSError:
                continue
        return ImageFont.load_default()
    anchors = {"n": "mt", "s": "ms", "nw": "lt", "ne": "rt", "se": "rb", "center": "mm"}
    for p in scene:
        kind = p[0]
        if kind == "rect":
            _, x1, y1, x2, y2, fill, outline, width, dash = p
            d.rectangle([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=fill, outline=outline, width=max(1, int(width)) if outline else 0)
        elif kind == "oval":
            _, x1, y1, x2, y2, fill, outline, width = p
            d.ellipse([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=fill, outline=outline, width=max(1, int(width)) if outline else 0)
        elif kind == "line":
            _, x1, y1, x2, y2, width, color, rnd, dash = p
            d.line([x1, y1, x2, y2], fill=color, width=max(1, int(width)))
            if rnd and width > 3:
                r = width / 2
                for x, y in ((x1, y1), (x2, y2)):
                    d.ellipse([x - r, y - r, x + r, y + r], fill=color)
        elif kind == "poly":
            _, pts, fill, outline, width = p
            d.polygon(pts, fill=fill, outline=outline if outline else None)
        elif kind == "text":
            _, x, y, s, color, size, anchor, bold = p
            d.text((x, y), s, fill=color, font=font(size, bold), anchor=anchors[anchor])
    img.save(path)


def draw_tk(canvas, scene):
    canvas.delete("all")
    anchors = {"n": "n", "s": "s", "nw": "nw", "ne": "ne", "se": "se", "center": "center"}
    for p in scene:
        kind = p[0]
        if kind == "rect":
            _, x1, y1, x2, y2, fill, outline, width, dash = p
            canvas.create_rectangle(x1, y1, x2, y2, fill=fill or "", outline=outline or "", width=width, dash=dash)
        elif kind == "oval":
            _, x1, y1, x2, y2, fill, outline, width = p
            canvas.create_oval(x1, y1, x2, y2, fill=fill or "", outline=outline or "", width=width)
        elif kind == "line":
            _, x1, y1, x2, y2, width, color, rnd, dash = p
            canvas.create_line(x1, y1, x2, y2, width=width, fill=color, capstyle="round" if rnd else "butt", dash=dash)
        elif kind == "poly":
            _, pts, fill, outline, width = p
            canvas.create_polygon([c for pt in pts for c in pt], fill=fill or "", outline=outline or "", width=width)
        elif kind == "text":
            _, x, y, s, color, size, anchor, bold = p
            canvas.create_text(x, y, text=s, fill=color, anchor=anchors[anchor], font=("Consolas", size, "bold" if bold else "normal"))


# ---------------------------------------------------------------------------------------------------------------------
# Tk window: live play and replay watching
# ---------------------------------------------------------------------------------------------------------------------
class TkKeys:
    """Real key state from Tk events (down and up), by lower-case key symbol."""

    def __init__(self, root):
        self.held = set()
        root.bind("<KeyRelease>", lambda e: self.held.discard(e.keysym.lower()))
        root.bind("<FocusOut>", lambda e: self.held.clear())


class TkPilot:
    def __init__(self, side, tk_keys, keymap=None):
        self.name, self.keys_state, self.keymap = f"human:{side}", tk_keys, keymap or pl.DEFAULT_KEYMAPS[side]
        self.quit = False

    def keys(self, view):
        return {self.keymap[k] for k in self.keys_state.held if k in self.keymap}


def keymap_hint(side, keymap):
    inv = {v: k for k, v in keymap.items()}
    return f"{side}: fwd {inv['forward']}  back {inv['back']}  crouch {inv['crouch']}  jump {inv['jump']}  guard {inv['guard']}  " \
           f"S1 {inv['S1']}  S2 {inv['S2']}  C1 {inv['C1']}  C2 {inv['C2']}"


def run_window(match, pilots, mode, replay_inputs=None, out_path=None, title="ML2100 fight sim", smoke_ms=None):
    """smoke_ms: open the window hidden and close it after that many milliseconds (for tests)."""
    import tkinter as tk
    root = tk.Tk()
    if smoke_ms:
        root.withdraw()
        root.after(smoke_ms, lambda: finish())
    root.title(title)
    canvas = tk.Canvas(root, width=W, height=H, bg=BG, highlightthickness=0)
    canvas.pack()
    keys = TkKeys(root)
    state = {"paused": False, "speed": 1.0, "ticks_due": 0.0, "last": time.perf_counter(), "saved": False, "runner": None, "i": 0}
    if mode == "play":
        pa = pilots[0](keys) if callable(pilots[0]) else pilots[0]
        pb = pilots[1](keys) if callable(pilots[1]) else pilots[1]
        state["runner"] = pl.RoundRunner(match, pa, pb)
        names = (pa.name, pb.name)
        hint = "   ".join(keymap_hint(s, p.keymap) for s, p in (("A", pa), ("B", pb)) if isinstance(p, TkPilot)) + "   P pause  Esc quit"
    else:
        names, hint = ("replay", "replay"), "P/Space pause   Left/Right step 10 ticks (paused)   Up/Down speed   Esc quit"

    def advance(n):
        for _ in range(n):
            if match.result:
                return
            if mode == "play":
                state["runner"].step()
            elif state["i"] < len(replay_inputs):
                match.step(replay_inputs[state["i"]])
                state["i"] += 1
            else:
                return

    def toggle(_e=None):
        state["paused"] = not state["paused"]

    def key_down(e):
        k = e.keysym
        if k == "Escape":
            finish()
        elif k.lower() in ("p", "space") and k.lower() not in keys.held:  # not on key repeat
            toggle()
        elif mode == "watch" and k in ("Right", "Left") and state["paused"]:
            if k == "Right":
                advance(10)
        elif mode == "watch" and k == "Up":
            state["speed"] = min(8.0, state["speed"] * 2)
        elif mode == "watch" and k == "Down":
            state["speed"] = max(0.125, state["speed"] / 2)

    def finish():
        if mode == "play" and out_path and not state["saved"]:
            state["saved"] = True
            doc = state["runner"].doc()
            Path(out_path).parent.mkdir(parents=True, exist_ok=True)
            Path(out_path).write_text(json.dumps(doc), encoding="utf-8")
            print("replay ->", out_path, " result:", json.dumps(match.result))
        root.destroy()

    def frame():
        now = time.perf_counter()
        dt, state["last"] = now - state["last"], now
        if not state["paused"] and not match.result:
            state["ticks_due"] += min(dt, 0.1) * fs.TICK_HZ * (state["speed"] if mode == "watch" else 1.0)
            n = int(state["ticks_due"])
            state["ticks_due"] -= n
            advance(n)
        draw_tk(canvas, build_scene(match, W, H, names, state["paused"], hint))
        if match.result and mode == "play" and out_path and not state["saved"]:
            state["saved"] = True
            doc = state["runner"].doc()
            Path(out_path).parent.mkdir(parents=True, exist_ok=True)
            Path(out_path).write_text(json.dumps(doc), encoding="utf-8")
            print("replay ->", out_path, " result:", json.dumps(match.result))
        root.after(8, frame)

    root.bind("<KeyPress>", lambda e: (key_down(e), keys.held.add(e.keysym.lower())))
    root.protocol("WM_DELETE_WINDOW", finish)
    root.focus_force()
    frame()
    root.mainloop()


# ---------------------------------------------------------------------------------------------------------------------
def _opt(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main(argv):
    cmd, rest = (argv[0], argv[1:]) if argv else ("", [])
    if cmd == "play" and len(rest) >= 2:
        match = fs.Match(rest[0], rest[1])
        seed = int(_opt(rest, "--seed", 0))
        specs = (_opt(rest, "--a", "human"), _opt(rest, "--b", "bot:poker"))

        def maker(spec, side, s):
            if spec == "human":
                return lambda keys: TkPilot(side, keys)
            return pl.make_pilot(spec, side, s)
        out = _opt(rest, "--out")
        if out is None:
            out = str(HERE.parent / "dist" / "fightsim" / f"replay-{time.strftime('%Y%m%d-%H%M%S')}-{rest[0]}-vs-{rest[1]}.json")
        run_window(match, (maker(specs[0], "A", seed), maker(specs[1], "B", seed + 1)), "play", out_path=out,
                   title=f"ML2100 fight sim: {rest[0]} vs {rest[1]}", smoke_ms=int(_opt(rest, "--smoke", 0)) or None)
        return 0
    if cmd == "watch" and len(rest) >= 1:
        doc = json.loads(Path(rest[0]).read_text(encoding="utf-8"))
        match = fs.Match(doc["mecha"]["A"], doc["mecha"]["B"], gap=doc["gap"], build_id=doc["build"])
        run_window(match, None, "watch", replay_inputs=doc["inputs"], title=f"ML2100 replay: {Path(rest[0]).name}",
                   smoke_ms=int(_opt(rest, "--smoke", 0)) or None)
        return 0
    if cmd == "shot" and len(rest) == 3:
        doc = json.loads(Path(rest[0]).read_text(encoding="utf-8"))
        match = fs.Match(doc["mecha"]["A"], doc["mecha"]["B"], gap=doc["gap"], build_id=doc["build"])
        for inp in doc["inputs"][: int(rest[1])]:
            match.step(inp)
        draw_png(build_scene(match, W, H, tuple((doc.get("pilots") or {"A": "A", "B": "B"}).values()), False, ""), rest[2])
        print("frame", match.tick, "->", rest[2])
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
