# Data package for Rhino Bastion, Panther Wraith and Forge Ape

Draft 2026-11-26, revised 2026-11-27 (forward-swing axes, per-hitbox guard class, joint-correct crouch and air stances) and 2026-12-10 (self-collision check, gate G1: split Rhino hull, Forge crouch arms, narrowed forward-swing ranges, collision-free moves). This answers the design team's request for animation timelines, hitboxes, hurtboxes, pushboxes and mesh dimensions for the three prototype mechas. **Everything here is a project proposal for you to correct. None of it is approved, and none of it comes from the original game's data.** The rigs are your own seed rigs (proposed, not approved); every pose below is inside their joint limits.

## What is in the package

| Item | Where | Notes |
|---|---|---|
| Rigs with hurtbox parts, pushboxes and mesh dimensions | `roster_rigs/<mecha>.rig.json` (new keys `parts`, `pushboxes`, `mesh_dimensions`) | Same joints as your seed rigs, unchanged |
| Animation timelines and hitboxes | `roster_moves/<mecha>.moves.json` | 16 moves each: frame timing, keyframed pose timeline, hitboxes |
| Blockout meshes | `roster_meshes/<mecha>-blockout.gltf` | Faceted boxes, cylinders and spheres built from the parts, rest pose, no skeleton |
| Schema | `rig.schema.json` | Now also describes `parts`, `pushboxes`, `mesh_dimensions` and `limits_extra` (a second rotation axis per joint) |
| 3D contact matrix and golden fixtures | `roster_moves/contact_matrix_3d.csv`, `roster_moves/golden_fixtures.json` | 1,152 swept cases, 18 fixtures (3 per directed pairing), see "Root motion and the contact probe" |
| Self-collision results | `roster_moves/self_collision.csv` | Every pair that overlaps in authored motion (none) or at combined joint-limit extremes (79 pairs), see "Self-collision check" |
| Tools | `validate_moves.py`, `test_moves.py`, `move_frames.py`, `contact_probe.py`, `test_contact.py`, `self_collision.py`, `test_self_collision.py`, `clear_swing_ranges.py`, `author_three_mechas.py`, `export_blockout.py` | Need Python 3 and the `jsonschema` package |

## How to read the data

- **Units and axes:** metres, floor at y = 0, root at the origin, the mecha faces **negative z**, x is sideways. Angles are radians about each joint's own axis; a pose key such as `shoulder_-1:x` names an extra axis (`limits_extra`) of that joint, which rotates after the primary one.
- **Frames:** 60 per second (a proposal; the engine rate is still to be confirmed). A move is startup, then active, then recovery. Active frames are numbered from startup + 1.
- **Timeline:** `keyframes` lists poses at frame 0 (rest), about half of startup (a small wind-up), the end of startup (the strike pose), the end of the active frames (held) and the last frame (rest again). Poses are blended in a straight line between keyframes. An empty pose means rest.
- **Hitboxes:** each lists its shape (a capsule from one joint to another, or a sphere for grabs), radius, active frames, guard class and its position in world metres at the strike pose. They exist only during the active frames.
- **Hurtboxes:** every entry in `parts` is a hurtbox, and the part decides which of the four regions takes the damage (the approved rule). Hurtboxes do not change during a move in this draft.
- **Pushboxes:** one solid body per stance (stand, crouch, air) in the fight plane: front and back along z and a height. Arms, blades and the horn are left out so they never block movement.
- **Stances (joint-correct since 2026-11-27):** each moves file has a `stances` section with a base pose per stance. Crouch lowers the pelvis (`translate:y`, a whole-body translation in metres, not a joint) and bends every leg by two-joint IK so the feet stay planted; `planted_foot_error_m` is the worst miss (under 0.01 m). Air lifts the whole body by 0.8 m with the legs unchanged. Keyframes are full poses: the stance base pose plus the striking joints, so a crouch move starts and ends in the crouch. Hit positions come straight from forward kinematics of the full pose. Jump arcs and other root motion are not authored yet.

## What the data says (read this first)

1. **Every move fits inside the seed rigs, but the rigs shape the move set.** Strike poses come from the seed joint limits, so reach and height are whatever those limits allow. Several moves therefore share a pose and differ only in timing and guard class (for example Rhino S1, cS1 and aS1 swing the same foreleg). Real animation would vary them. **Rhino's ram moves have an authored head nod (2026-12-11).** The rig's neck is a single pitch joint, so the level head reaches furthest and the pose search alone left seven ram moves (`S2`, `cS2`, `cC2`, `aS2`, `aC2`, `GRAB`, `SP2_offensive`) with no head motion at all. Each now winds the neck up or down at half of startup and nods to a strike angle at the end of startup (for example `S2`: neck +0.45 rad, then -0.25 rad), kept inside the neck limits and the move's height band. Reach changed by 0.02 to 0.10 m (`S2` 1.00 to 0.98 m, `cC2` 1.00 to 0.90 m).
2. **Forward swing added (2026-11-27, answering M1.24 finding P1).** In the seed rigs the shoulders and hips rotate only about the z axis, sideways in the side view, so arms and legs reached forward only through elbows, wrists and knees. Each of those joints (Rhino: the front leg roots) now has a second axis, x, for forward and back swing, in a new `limits_extra` field. The limits are a project proposal: shoulders -0.7 to 1.75 rad, hips -0.5 to 1.2 rad, Rhino front roots -0.5 to 1.0 rad. Reach beyond the standing pushbox grew from 0.18 to 0.25 m to 0.25 to 0.47 m (Rhino forelimbs), from about 0.8 m to about 1.0 m (Panther blades) and from 0.47 m to 0.8 to 1.1 m (Forge). Strikes still stay in the side view: sideways and yaw axes are left at rest. **Narrowed 2026-12-10** after the self-collision check (see below): Rhino front roots -0.5 to 0.9 rad and rear roots -0.5 to 0.85 rad (the leg meets the hull), Panther shoulders -0.25 to 1.75 rad, Forge shoulders -0.05 to 1.75 rad (the forearm meets the torso); hips unchanged at -0.5 to 1.2 rad.
3. **Rhino's forelimbs are still short range.** Even with forward swing they reach only 0.22 to 0.54 m beyond the hull front. All of Rhino's long reach comes from the ram, about 1.0 m beyond the hull.
4. **Guard class is now set per hitbox (decided 2026-11-27, answering M1.24 item 5).** Each hitbox carries its own class, and a move's `guards` list is a summary. Rhino's Bulwark slam is high on the ram and low on both forelimbs. The classes remain the project's assignment, following your rule that class is functional, not literal height, so please check them.
5. **The seed leg limits cap how deep a crouch can be.** With the feet planted, the deepest pelvis drops the legs allow are 0.23 m for Rhino, 0.48 m for Panther and 0.59 m for Forge, so the crouch drops are 0.22, 0.46 and 0.56 m (the first draft assumed 0.3, 0.7 and 0.9 m, which the rigs cannot do). Panther's crouch height is now 2.24 m (was 2.0 m) and Forge's 2.84 m (was 2.5 m). If you want deeper crouches, the knee and hip limits (or leg proportions) are the lever.
6. **The traits have no moves here.** Shield, Camouflage and the rest are not animated, and flight is not used.
7. **Mesh cost:** the blockout meshes are 2,116 (Rhino, with the split hull), 2,840 (Panther) and 2,456 (Forge) triangles, above the 1,500 target in the style brief (its 3,000 ceiling is for many-limb bodies). Each capsule limb is a cylinder plus two small spheres. Fewer segments or hemispheres would cut this.

## Root motion and the contact probe (added 2026-11-27)

- **Root motion.** A move with `travel_m` (Rhino's Ram charge 2.5 m, Panther's Lunge thrust 2.0 m and Slide kick 1.8 m, Forge's Piston rush 1.5 m) now advances the root forward over its active frames through the pose key `translate:z`, and stays there through recovery. Hitboxes carry `world_at_active` (first active frame) and `world_at_last_active` (includes the travel).
- **Per-frame sampling.** `move_frames.py` gives the blended pose, the live hitboxes and the hurtbox parts at any frame, including fractions of a frame.
- **3D swept probe.** `contact_probe.py` samples each hitbox 4 times per active frame, places the defender facing the attacker with the standing pushboxes 0, 0.25, 0.5 or 1.0 m apart, in its stand, crouch or air pose, and counts a contact when a hit capsule is closer to a defender part than the two radii. Sideways separation counts (it is true 3D, not a side-view projection). The struck part decides the region and the hitbox carries its own guard class.
- **Result (rerun 2026-12-10 after the self-collision fixes).** 655 of 1,152 cases touch (stand 235 of 384, crouch 241, air 179). The struck part is the torso in 498 contacts, legs 72, arms 48 and head 37, because the torso boxes are the largest parts. These numbers are geometry facts from our draft moves; they are not comparable with the M1.24 counts, since the moves, axes and stances changed, and they are not balance results.
- **Golden fixtures.** `golden_fixtures.json` holds, for each of the six directed pairings, a contact, a whiff and a guard-region case (a contact whose struck region differs from what the guard class suggests, for example a high hit that lands on the torso). `test_contact.py` recomputes every fixture and compares part, region, guard and first contact frame.
- **Error bound.** The largest distance a hitbox end moves between samples is 0.125 m, well under the thinnest target part, so the sampling cannot step over a part. **Caveat:** the strike pose is reached at the end of startup and held through the active frames (only the root travel moves), so the sweep through the extension itself, which happens during startup, is not tested. A real animation that is still moving during the active frames needs a smaller step.
- **Not modelled.** The defender does not move, guard, get pushed or react; boxes do not turn with their joints; no damage, armour or hitstop; no self-collision (checked separately, see the next section).

## Self-collision check (gate G1, added 2026-12-10)

- **What is checked.** `self_collision.py` takes every pair of hurtbox parts on one mecha, except pairs that share a joint or hang from each other (a limb against the body it attaches to, consecutive segments of one limb). It looks for interpenetration over the three stances, every frame of every move at 4 samples per frame (startup and recovery included, so the extension sweep is covered), and the joint-limit extremes: each axis at its min and max alone from each stance, plus the four corners of each joint's primary and forward-swing axes. Two pairs that already overlap at rest (Forge's forearms and torso, 0.06 m) are tracked and reported only if they get more than 0.05 m deeper. Overlaps under 0.01 m are ignored.
- **First run (2026-12-10): all three failed on their authored motion.** Rhino 4 pairs (knees and shins into the single 1.9 x 1.1 x 4.0 m hull box in the crouch stance, `cC1` and `aS1`, up to 0.28 m), Panther 9 (forearms and blades grazing the thighs in `cS2` and `cC2`, up to 0.07 m), Forge 13 (fists through the thighs in `cS2` and `cC2`, forearms into the torso in `S1`, `S2` and `SP1_signature`, up to 0.26 m).
- **Fixes (same day).**
  - *Rhino's hull is split* into an upper hull (y 1.25 to 2.0 m, full width) and a narrow keel between the legs (y 0.9 to 1.25 m, 0.7 m wide), leaving open leg wells. Outer height and length are unchanged; Rhino now has 17 parts.
  - *Forge's crouch lifts its arms.* Its arms hang to knee height, so the crouch drove the knees into the fists; the crouch stance now swings both shoulders forward by 0.12 rad, the smallest swing that clears.
  - *Moves are generated collision-free.* `author_three_mechas.py` keeps a strike pose only if the whole timeline (wind-up, blends, recovery) is clear, and shrinks the wind-up before giving up reach. Most reaches moved by a few centimetres; Forge's kicks lost the most (`C2` 1.08 to 1.00 m, `cC1` 1.11 to 1.00 m, `cC2` 1.24 to 1.04 m). The move tables below are updated.
  - *Forward-swing ranges narrowed to where the limb meets the body* (`clear_swing_ranges.py`: from the standing pose, each forward-swing axis swept until the limb touches a torso or head part): Rhino front roots max 1.0 to 0.9 rad, rear roots 1.0 to 0.85 rad; Panther shoulders min -0.7 to -0.25 rad; Forge shoulders min -0.7 to -0.05 rad. Hips keep -0.5 to 1.2 rad.
- **Result now: gate G1 passes for the authored motion** (`self_collision.py --strict` exits 0).

| Mecha | Pairs checked | Pairs that collide in authored motion | Pairs that collide only at combined joint-limit extremes |
|---|---|---|---|
| Rhino Bastion | 110 | 0 | 10 |
| Panther Wraith | 145 | 0 | 34 |
| Forge Ape | 112 | 0 | 35 |

- **Reading it.** The remaining pairs are limb against limb at combined extremes (for example a hip at its full sideways and forward swing reaching the hanging forearm). Joint limits are mechanical stops against the body; keeping one limb out of another's way is the animation's job, and the generator now does it. They are listed in `roster_moves/self_collision.csv` for your review, not counted as failures.
- **Not modelled.** Only the hurtbox parts, not the mesh skin. Boxes do not turn with their joints. Extremes of different joints are not combined, except a joint's primary and forward-swing axes. Sideways and yaw axes are not used.

## Mesh dimensions (rest pose)

| Mecha | Width (x) | Height (y) | Length (z) | Parts | Triangles | Doc height |
|---|---|---|---|---|---|---|
| Rhino Bastion | 2.24 m | 2.40 m | 5.05 m | 17 | 2116 | 2.4 (5.0 long) m |
| Panther Wraith | 0.86 m | 2.70 m | 1.11 m | 19 | 2840 | 2.7 m |
| Forge Ape | 1.68 m | 3.40 m | 1.44 m | 17 | 2456 | 3.4 m |

Heights match the playtest document by construction (the head box top was set to it). Per-part sizes are in each rig's `mesh_dimensions.parts`.

## Pushboxes (metres, relative to the root)

| Mecha | Stance | Front (z) | Back (z) | Height |
|---|---|---|---|---|
| Rhino Bastion | stand | -2.00 | 2.00 | 2.00 |
| Rhino Bastion | crouch | -2.00 | 2.00 | 1.78 |
| Rhino Bastion | air | -2.00 | 2.00 | 2.00 |
| Panther Wraith | stand | -0.25 | 0.25 | 2.70 |
| Panther Wraith | crouch | -0.25 | 0.25 | 2.24 |
| Panther Wraith | air | -0.25 | 0.25 | 2.70 |
| Forge Ape | stand | -0.50 | 0.50 | 3.40 |
| Forge Ape | crouch | -0.50 | 0.50 | 2.84 |
| Forge Ape | air | -0.50 | 0.50 | 3.40 |

## Rhino Bastion: moves

Frames at 60 per second. Reach is how far the farthest hit point is beyond the standing pushbox front. Heights are world metres at the strike pose.

| Move | Name | Input | Stance | Guard | Start | Active | Recover | Hit height | Reach | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Foreleg swipe | S1 (light punch) | stand | low | 7 | 3 | 11 | 0.52 | 0.47 |  |
| S2 | Ram butt | S2 (strong punch) | stand | mid | 14 | 4 | 22 | 1.52 | 0.98 |  |
| C1 | Hoof stomp | C1 (light kick) | stand | low | 8 | 3 | 12 | 0.32 | 0.31 |  |
| C2 | Horn lift | C2 (strong kick) | stand | high | 16 | 5 | 26 | 2.14 | 0.92 | anti-air |
| cS1 | Crouching swipe | S1 (light punch) | crouch | low | 7 | 3 | 11 | 0.43 | 0.54 |  |
| cS2 | Low ram | S2 (strong punch) | crouch | mid | 14 | 4 | 22 | 1.30 | 0.98 |  |
| cC1 | Hoof sweep | C1 (light kick) | crouch | low | 8 | 3 | 12 | 0.30 | 0.47 |  |
| cC2 | Rising horn | C2 (strong kick) | crouch | high | 15 | 5 | 24 | 1.96 | 0.90 | anti-air |
| aS1 | Air foreleg | S1 (light punch) | air | mid | 7 | 4 | 12 | 1.32 | 0.47 |  |
| aS2 | Air ram | S2 (strong punch) | air | high | 12 | 5 | 20 | 2.32 | 0.98 |  |
| aC1 | Air stomp | C1 (light kick) | air | mid | 8 | 4 | 14 | 1.12 | 0.31 |  |
| aC2 | Diving horn | C2 (strong kick) | air | high | 14 | 6 | 24 | 2.17 | 0.94 |  |
| GRAB | Horn hook | S1+C1 | stand | mid | 8 | 3 | 28 | 1.47 | 0.97 | grab |
| SP1_signature | Bulwark slam | Down + S1 + S2 | stand | low + high | 20 | 6 | 32 | 0.43, 1.95 | 0.98 | 3 hitboxes; Signature technique. Per-hitbox guard: the ram is high, the forelimbs are low. Shield trait: draft idea only, the shield is a guard state, not part of this move. |
| SP2_offensive | Ram charge | Down, Down-Forward, Forward + S1 or S2 | stand | mid | 18 | 10 | 30 | 1.47 | 0.97 | travels 2.5 m |
| SP3_mobility_control | Quake stomp | Down, Down-Back, Back + C1 or C2 | stand | low | 22 | 4 | 34 | 0.25 | 0.22 | 2 hitboxes; Control: low hit that knocks the target down. |

## Panther Wraith: moves

Frames at 60 per second. Reach is how far the farthest hit point is beyond the standing pushbox front. Heights are world metres at the strike pose.

| Move | Name | Input | Stance | Guard | Start | Active | Recover | Hit height | Reach | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Blade jab | S1 (light punch) | stand | mid | 4 | 2 | 8 | 1.68 | 1.04 |  |
| S2 | Rising slash | S2 (strong punch) | stand | high | 9 | 3 | 16 | 2.08 | 1.12 | anti-air |
| C1 | Shin kick | C1 (light kick) | stand | low | 5 | 2 | 9 | 0.37 | 0.81 |  |
| C2 | Sweep kick | C2 (strong kick) | stand | low | 11 | 3 | 18 | 0.59 | 0.85 |  |
| cS1 | Crouching jab | S1 (light punch) | crouch | low | 4 | 2 | 9 | 0.77 | 0.76 |  |
| cS2 | Crouching slash | S2 (strong punch) | crouch | mid | 9 | 3 | 17 | 1.34 | 1.06 |  |
| cC1 | Crouching kick | C1 (light kick) | crouch | low | 5 | 2 | 9 | 0.24 | 1.00 |  |
| cC2 | Crouching sweep | C2 (strong kick) | crouch | low | 11 | 3 | 18 | 0.50 | 1.06 |  |
| aS1 | Air jab | S1 (light punch) | air | mid | 4 | 3 | 10 | 2.24 | 0.92 |  |
| aS2 | Air slash | S2 (strong punch) | air | high | 8 | 4 | 14 | 2.80 | 1.11 |  |
| aC1 | Air kick | C1 (light kick) | air | mid | 5 | 3 | 11 | 1.17 | 0.81 |  |
| aC2 | Air heavy kick | C2 (strong kick) | air | mid | 9 | 4 | 16 | 1.39 | 0.85 |  |
| GRAB | Blade grapple | S1+C1 | stand | mid | 6 | 3 | 26 | 1.68 | 1.04 | grab |
| SP1_signature | Phantom flurry | Down + S1 + S2 | stand | mid | 14 | 8 | 26 | 1.80 | 1.06 | 2 hitboxes; Signature technique. Camouflage trait: draft idea only, not part of this move. |
| SP2_offensive | Lunge thrust | Down, Down-Forward, Forward + S1 or S2 | stand | mid | 12 | 4 | 24 | 1.68 | 1.04 | travels 2.0 m |
| SP3_mobility_control | Slide kick | Down, Down-Back, Back + C1 or C2 | stand | low | 10 | 6 | 24 | 0.28 | 0.63 | travels 1.8 m |

## Forge Ape: moves

Frames at 60 per second. Reach is how far the farthest hit point is beyond the standing pushbox front. Heights are world metres at the strike pose.

| Move | Name | Input | Stance | Guard | Start | Active | Recover | Hit height | Reach | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Piston jab | S1 (light punch) | stand | mid | 7 | 3 | 13 | 2.24 | 0.79 |  |
| S2 | Overhead hammer | S2 (strong punch) | stand | high | 16 | 5 | 28 | 2.38 | 0.84 | anti-air |
| C1 | Stomp kick | C1 (light kick) | stand | low | 8 | 3 | 14 | 0.48 | 0.83 |  |
| C2 | Heavy kick | C2 (strong kick) | stand | mid | 15 | 4 | 26 | 0.78 | 1.00 |  |
| cS1 | Crouching jab | S1 (light punch) | crouch | low | 7 | 3 | 13 | 1.20 | 0.54 |  |
| cS2 | Rising fist | S2 (strong punch) | crouch | mid | 16 | 5 | 28 | 1.68 | 0.79 | anti-air |
| cC1 | Crouching stomp | C1 (light kick) | crouch | low | 8 | 3 | 14 | 0.22 | 1.00 |  |
| cC2 | Crouching heavy kick | C2 (strong kick) | crouch | low | 15 | 4 | 26 | 0.56 | 1.04 |  |
| aS1 | Air jab | S1 (light punch) | air | mid | 8 | 4 | 14 | 2.80 | 0.70 |  |
| aS2 | Air hammer | S2 (strong punch) | air | high | 14 | 5 | 24 | 3.18 | 0.84 |  |
| aC1 | Air stomp | C1 (light kick) | air | mid | 8 | 4 | 15 | 1.28 | 0.83 |  |
| aC2 | Air heavy kick | C2 (strong kick) | air | mid | 14 | 5 | 22 | 1.58 | 1.00 |  |
| GRAB | Bear grab | S1+C1 | stand | mid | 9 | 3 | 30 | 2.24 | 0.79 | grab |
| SP1_signature | Forge hammer | Down + S1 + S2 | stand | high | 22 | 6 | 36 | 2.38 | 0.84 | 2 hitboxes; Signature technique. The Explosive subtype is withheld until the ruling on the explosive ban. |
| SP2_offensive | Piston rush | Down, Down-Forward, Forward + S1 or S2 | stand | mid | 14 | 6 | 28 | 2.24 | 0.79 | travels 1.5 m |
| SP3_mobility_control | Quake kick | Down, Down-Back, Back + C1 or C2 | stand | low | 16 | 4 | 30 | 0.48 | 0.83 | Control: low hit that knocks the target down. |

## What is not in the package

- **Walk, jump, crouch entry and exit, block, hitstun, knockdown and getting-up timelines.** Only the 16 attack moves per mecha are authored.
- **Jump arcs, walls, grab contacts and hitstop** (M1.24 gate G4). Self-collision (gate G1) is now checked and passes for the authored motion; see above. The defender in the probe is static, and the sweep through an extending strike is not tested because the strike pose is reached during startup.
- **Damage, stun and health numbers.** These wait for the attribute mapping (R25).
- **Hurtbox changes during a move** (a striking limb extending), and hurtboxes per stance.
- **A skeleton and skinning in the glTF.** The meshes are static, one node per part.
- **Edge lines.** They are drawn by the viewer; see the blockout style brief, still awaiting approval.
- **The Explosive subtype and the Shield and Camouflage traits.** Withheld or left out until the open rulings.

## Questions for the design team

**Status 2026-12-11:** for the first playable build, the rulings in the pack cover note (`00_START_HERE.md`) answer questions 1 to 4: keep the current timing bands, the narrowed forward-swing limits and the split Rhino hull, the current crouch depths and the per-hitbox guard classes. Final values stay provisional and change only with replay evidence. Question 5 (which moves to drop, rename or redesign) is open.

1. Are the timing classes right? Light normals use 4 to 9 startup frames, strong ones 9 to 16, specials 12 to 22 (Panther fastest, Forge slowest, Rhino between).
2. Are the forward-swing limits acceptable, as narrowed by the self-collision check (gate G1) on 2026-12-10: shoulders -0.25 to 1.75 rad (Panther) and -0.05 to 1.75 rad (Forge), hips -0.5 to 1.2 rad, Rhino front roots -0.5 to 0.9 rad and rear roots -0.5 to 0.85 rad? They still need mechanical review. Is the split Rhino hull (upper hull plus keel) an acceptable shape?
3. Are the per-hitbox guard classes right, especially the three hitboxes of Rhino's Bulwark slam?
4. Are the crouch depths acceptable (0.22, 0.46 and 0.56 m), or do you want deeper crouches with wider knee and hip limits? Should the air stance get tucked legs?
5. Which of these moves should be dropped, renamed or redesigned first?
