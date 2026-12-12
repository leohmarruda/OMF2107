# Mecha Link 2100: pack for the robot design team, 2026-12-11

Start here. This pack bundles everything we have for the three prototype mechas (Rhino Bastion, Panther Wraith, Forge Ape), the documents that explain it, the tools to check it, and a short list of what we need back. **The design rulings below apply to the first playable build. Other rig and balance values remain provisional.**

## First playable build

| Area | Design ruling |
|---|---|
| Roster | Build Rhino Bastion, Panther Wraith, and Forge Ape first. |
| Rig | Approve Rhino’s split hull for blockout. Keep its current outer height and length. Use the narrowed joint limits and current crouch depths. If a move loses its intended range, revise the pose or move before widening a joint limit. |
| Move data | Use the current timing bands and Forge’s revised kicks. Test `C2`, `cC1`, and `cC2` at their intended spacing. If two kicks serve the same purpose, redesign one before restoring reach. |
| Guard | Use the authored guard class of each hitbox. For Bulwark, resolve the first contacting frame once per defender and impact. If multiple hitboxes contact on that frame, use the first in authored hitbox order as the prototype tie-break. Surface any mixed-class overlap for design review. |
| Projectiles | Give each mecha one pool of six charges shared by all eligible weapons. Each shot spends one charge, which recovers independently after one second. Reject a shot when the pool is empty. Switching weapons preserves the charge count and recovery timers. |
| Damage | Defer dedicated Explosive and Energy damage categories. The restrictions on explosive projectiles and continuous energy attacks still apply. Final armour and exposure values are deferred. |

## First playtest checks

| Check | Procedure and pass condition |
|---|---|
| Shared controls | On each prototype, exercise all four strike buttons, forward and back movement, guard, crouch, and jump. Each input produces the intended action from each supported state without a mecha-specific remap. Record one distinct use for each prototype that a player can demonstrate on the shared controls. |
| Rig and transitions | Replay all authored stances and moves and test the implemented transition and reaction paths. Report any reachable collision with the mecha, animation or transition, frame, and part pair. Resolve reachable self-collisions before rig acceptance. |
| Rhino Bulwark | Exercise each of the three hitboxes individually and at mixed-class overlaps. Log the selected hitbox, guard class, and result. Verify one resolution per defender and impact and repeatability with identical inputs. Review ambiguous guard outcomes with the animation visible. |
| Forge kicks | Test `C2`, `cC1`, and `cC2` against the same defender at close range, intended range, and just outside reach. Record contact, startup, recovery, and the situation in which each kick is useful. Flag redundant roles. |
| Projectile pool | Spend six charges before the first one recovers, verify the seventh request is rejected, and verify each charge returns one second after its shot at simulation-tick resolution. Repeat with weapon swaps during cooldown and verify a second mecha has its own pool. |

Dev and QA own the replay and logs. Design reviews readability, move roles, and any proposed changes to the approved prototype data.


## 1. What is new since the 2026-11-27 package

We ran the self-collision check you listed as gate G1. It found that the draft mechas pushed their own parts into each other, so we fixed the data and reran. The reported G1 run passes for every authored move and stance. A separate check found 79 colliding pairs at combined joint-limit extremes. Verify any reachable runtime poses outside the authored set, including blends or damage reactions if the engine adds them.

| Mecha | What collided | What we changed |
|---|---|---|
| Rhino Bastion | Knees and shins went into the single hull box in the crouch stance, `cC1` and `aS1` (up to 0.28 m) | The hull is split into an upper hull (y 1.25 to 2.0 m) and a narrow keel between the legs (0.7 m wide, y 0.9 to 1.25 m). Outer height and length are unchanged; 17 parts, 2,116 triangles |
| Panther Wraith | Forearms and blades grazed the thighs in `cS2` and `cC2` (up to 0.07 m) | Strike poses are now chosen so the whole move is clear |
| Forge Ape | Crouching punches drove the fists through the thighs; `S1`, `S2` and `SP1_signature` pushed the forearms into the torso (up to 0.26 m) | The crouch stance lifts both arms (shoulders forward 0.12 rad). Strike poses are chosen to be clear |

Other consequences:

- **Forward-swing limits are narrower**, to the point where the limb meets the body: Rhino front roots max 1.0 to 0.9 rad, rear roots 1.0 to 0.85 rad; Panther shoulders min -0.7 to -0.25 rad; Forge shoulders min -0.7 to -0.05 rad. Hips keep -0.5 to 1.2 rad.
- **Some reach was lost.** Most moves moved by a few centimetres. Forge's kicks lost the most: `C2` 1.08 to 1.00 m, `cC1` 1.11 to 1.00 m, `cC2` 1.24 to 1.04 m beyond the standing pushbox. The move tables in the data package are updated.
- **The contact matrix and golden fixtures were regenerated.** 655 of 1,152 swept cases now touch (was 661).
- **Rhino's ram moves now have a head nod.** The neck is a single pitch joint and the level head reaches furthest, so seven ram moves had no head motion. Each now winds up and nods to a strike angle inside the neck limits and the move's height band; reach changed by 0.02 to 0.10 m.
- **79 pairs still collide at combined joint-limit extremes** (Rhino 10, Panther 34, Forge 35), for example a hip at full swing reaching a hanging forearm. We treat joint limits as stops against the body and leave limb-against-limb to the animation, which the generated moves respect. If you disagree, `roster_moves/self_collision.csv` lists every pair.

## 2. Decisions still open

- Roster planning for the other candidates and whether to expand the prototype set after the first playtest.
- Final armour and exposure values, support for multiple rotation axes per joint, and measurement definitions for height, feet span, and arm reach.
- Final move timings, crouch depths, and whether to tuck the legs in the air stance. Use the current data for the first playtest and submit changes with replay evidence.
- Names of the dev and QA owners and any moves proposed for redesign, renaming, or removal.

## 3. What is in the pack

| Path | What it is |
|---|---|
| `docs/06_THREE_MECHA_DATA_PACKAGE.md` | The main document: how to read the data, what it says, the move tables, the self-collision section, the questions |
| `docs/05_CANDIDATE_ISSUES_FOR_DESIGN_TEAM.md` | Per-candidate questions for all 17 candidates and "what the project needs back" |
| `docs/PLAYTEST_RHINO_PANTHER_FORGE.md` | The playtest set and what it still lacks |
| `docs/ML2100_FIRST_PLAYABLE_MATCH.md` | The first playable match: build setup, pairings, session plan, evidence and exit conditions |
| `docs/RIG_SCHEMA_DESIGN_TEAM.md` | The rig schema and the data we need per mecha |
| `docs/BLOCKOUT_STYLE_BRIEF.md` | The blockout look, with nine open decisions |
| `robots/roster_rigs/<mecha>.rig.json` | Rigs with hurtbox parts, pushboxes and mesh dimensions |
| `robots/roster_moves/<mecha>.moves.json` | 16 moves each: frame timing, keyframed poses, hitboxes, stances |
| `robots/roster_moves/*.csv`, `golden_fixtures.json` | The 3D contact matrix, the golden fixtures and the self-collision results |
| `robots/roster_meshes/<mecha>-blockout.gltf` | Faceted blockout meshes at rest |
| `robots/rig.schema.json` | The rig schema |
| `robots/*.py` | Validators, the contact probe, the self-collision check, the generator and tests |
| `MANIFEST.txt` | Every file with its SHA-256 |

## 4. How to check it yourself

You need Python 3 and the `jsonschema` package. Run these commands from the pack folder. The contact probe rewrites the contact matrix. The strict self-collision check exits with status 1 on an authored move or stance collision. The swing-range checker prints the clear forward-swing range per joint.

```
python robots/validate_moves.py
python robots/self_collision.py --strict
python robots/clear_swing_ranges.py
python robots/contact_probe.py
python -m unittest discover -s robots -p "test_*.py"
```

`robots/author_three_mechas.py` regenerates the rigs' parts and all moves. The data files are generated, so change that script and rerun it instead of editing the JSON by hand.

## 5. What is not modelled

The defender in the contact probe is static; boxes do not turn with their joints; hurtboxes do not change during a move; jump arcs, walls, grab contacts and hitstop are not covered (M1.24 gate G4); damage, armour and health numbers wait for the attribute mapping. Self-collision is checked on the hurtbox parts, not on a skinned mesh.
