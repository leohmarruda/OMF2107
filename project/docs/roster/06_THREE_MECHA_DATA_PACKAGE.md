# Data package for Rhino Bastion, Panther Wraith and Forge Ape

Draft 2026-11-26, revised 2026-11-27 (forward-swing axes, per-hitbox guard class, joint-correct crouch and air stances). This answers the design team's request for animation timelines, hitboxes, hurtboxes, pushboxes and mesh dimensions for the three prototype mechas. **Everything here is a project proposal for you to correct. None of it is approved, and none of it comes from the original game's data.** The rigs are your own seed rigs (proposed, not approved); every pose below is inside their joint limits.

## What is in the package

| Item | Where | Notes |
|---|---|---|
| Rigs with hurtbox parts, pushboxes and mesh dimensions | `roster_rigs/<mecha>.rig.json` (new keys `parts`, `pushboxes`, `mesh_dimensions`) | Same joints as your seed rigs, unchanged |
| Animation timelines and hitboxes | `roster_moves/<mecha>.moves.json` | 16 moves each: frame timing, keyframed pose timeline, hitboxes |
| Blockout meshes | `roster_meshes/<mecha>-blockout.gltf` | Faceted boxes, cylinders and spheres built from the parts, rest pose, no skeleton |
| Schema | `rig.schema.json` | Now also describes `parts`, `pushboxes`, `mesh_dimensions` and `limits_extra` (a second rotation axis per joint) |
| 3D contact matrix and golden fixtures | `roster_moves/contact_matrix_3d.csv`, `roster_moves/golden_fixtures.json` | 1,152 swept cases, 18 fixtures (3 per directed pairing), see "Root motion and the contact probe" |
| Tools | `validate_moves.py`, `test_moves.py`, `move_frames.py`, `contact_probe.py`, `test_contact.py`, `author_three_mechas.py`, `export_blockout.py` | Need Python 3 and the `jsonschema` package |

## How to read the data

- **Units and axes:** metres, floor at y = 0, root at the origin, the mecha faces **negative z**, x is sideways. Angles are radians about each joint's own axis; a pose key such as `shoulder_-1:x` names an extra axis (`limits_extra`) of that joint, which rotates after the primary one.
- **Frames:** 60 per second (a proposal; the engine rate is still to be confirmed). A move is startup, then active, then recovery. Active frames are numbered from startup + 1.
- **Timeline:** `keyframes` lists poses at frame 0 (rest), about half of startup (a small wind-up), the end of startup (the strike pose), the end of the active frames (held) and the last frame (rest again). Poses are blended in a straight line between keyframes. An empty pose means rest.
- **Hitboxes:** each lists its shape (a capsule from one joint to another, or a sphere for grabs), radius, active frames, guard class and its position in world metres at the strike pose. They exist only during the active frames.
- **Hurtboxes:** every entry in `parts` is a hurtbox, and the part decides which of the four regions takes the damage (the approved rule). Hurtboxes do not change during a move in this draft.
- **Pushboxes:** one solid body per stance (stand, crouch, air) in the fight plane: front and back along z and a height. Arms, blades and the horn are left out so they never block movement.
- **Stances (joint-correct since 2026-11-27):** each moves file has a `stances` section with a base pose per stance. Crouch lowers the pelvis (`translate:y`, a whole-body translation in metres, not a joint) and bends every leg by two-joint IK so the feet stay planted; `planted_foot_error_m` is the worst miss (under 0.01 m). Air lifts the whole body by 0.8 m with the legs unchanged. Keyframes are full poses: the stance base pose plus the striking joints, so a crouch move starts and ends in the crouch. Hit positions come straight from forward kinematics of the full pose. Jump arcs and other root motion are not authored yet.

## What the data says (read this first)

1. **Every move fits inside the seed rigs, but the rigs shape the move set.** Strike poses come from the seed joint limits, so reach and height are whatever those limits allow. Several moves therefore share a pose and differ only in timing and guard class (for example Rhino S1, cS1 and aS1 swing the same foreleg). Real animation would vary them.
2. **Forward swing added (2026-11-27, answering M1.24 finding P1).** In the seed rigs the shoulders and hips rotate only about the z axis, sideways in the side view, so arms and legs reached forward only through elbows, wrists and knees. Each of those joints (Rhino: the front leg roots) now has a second axis, x, for forward and back swing, in a new `limits_extra` field. The limits are a project proposal: shoulders -0.7 to 1.75 rad, hips -0.5 to 1.2 rad, Rhino front roots -0.5 to 1.0 rad. Reach beyond the standing pushbox grew from 0.18 to 0.25 m to 0.25 to 0.47 m (Rhino forelimbs), from about 0.8 m to about 1.0 m (Panther blades) and from 0.47 m to 0.8 to 1.1 m (Forge). Strikes still stay in the side view: sideways and yaw axes are left at rest.
3. **Rhino's forelimbs are still short range.** Even with forward swing they reach only 0.25 to 0.47 m beyond the hull front. All of Rhino's long reach comes from the ram, about 1.0 m beyond the hull.
4. **Guard class is now set per hitbox (decided 2026-11-27, answering M1.24 item 5).** Each hitbox carries its own class, and a move's `guards` list is a summary. Rhino's Bulwark slam is high on the ram and low on both forelimbs. The classes remain the project's assignment, following your rule that class is functional, not literal height, so please check them.
5. **The seed leg limits cap how deep a crouch can be.** With the feet planted, the deepest pelvis drops the legs allow are 0.23 m for Rhino, 0.48 m for Panther and 0.59 m for Forge, so the crouch drops are 0.22, 0.46 and 0.56 m (the first draft assumed 0.3, 0.7 and 0.9 m, which the rigs cannot do). Panther's crouch height is now 2.24 m (was 2.0 m) and Forge's 2.84 m (was 2.5 m). If you want deeper crouches, the knee and hip limits (or leg proportions) are the lever.
6. **The traits have no moves here.** Shield, Camouflage and the rest are not animated, and flight is not used.
7. **Mesh cost:** the blockout meshes are 2,104 (Rhino), 2,840 (Panther) and 2,456 (Forge) triangles, above the 1,500 target in the style brief (its 3,000 ceiling is for many-limb bodies). Each capsule limb is a cylinder plus two small spheres. Fewer segments or hemispheres would cut this.

## Root motion and the contact probe (added 2026-11-27)

- **Root motion.** A move with `travel_m` (Rhino's Ram charge 2.5 m, Panther's Lunge thrust 2.0 m and Slide kick 1.8 m, Forge's Piston rush 1.5 m) now advances the root forward over its active frames through the pose key `translate:z`, and stays there through recovery. Hitboxes carry `world_at_active` (first active frame) and `world_at_last_active` (includes the travel).
- **Per-frame sampling.** `move_frames.py` gives the blended pose, the live hitboxes and the hurtbox parts at any frame, including fractions of a frame.
- **3D swept probe.** `contact_probe.py` samples each hitbox 4 times per active frame, places the defender facing the attacker with the standing pushboxes 0, 0.25, 0.5 or 1.0 m apart, in its stand, crouch or air pose, and counts a contact when a hit capsule is closer to a defender part than the two radii. Sideways separation counts (it is true 3D, not a side-view projection). The struck part decides the region and the hitbox carries its own guard class.
- **Result.** 661 of 1,152 cases touch (stand 234 of 384, crouch 236, air 191). The struck part is the torso in 515 contacts, legs 62, arms 43 and head 41, because the torso boxes are the largest parts. These numbers are geometry facts from our draft moves; they are not comparable with the M1.24 counts, since the moves, axes and stances changed, and they are not balance results.
- **Golden fixtures.** `golden_fixtures.json` holds, for each of the six directed pairings, a contact, a whiff and a guard-region case (a contact whose struck region differs from what the guard class suggests, for example a high hit that lands on the torso). `test_contact.py` recomputes every fixture and compares part, region, guard and first contact frame.
- **Error bound.** The largest distance a hitbox end moves between samples is 0.125 m, well under the thinnest target part, so the sampling cannot step over a part. **Caveat:** the strike pose is reached at the end of startup and held through the active frames (only the root travel moves), so the sweep through the extension itself, which happens during startup, is not tested. A real animation that is still moving during the active frames needs a smaller step.
- **Not modelled.** The defender does not move, guard, get pushed or react; boxes do not turn with their joints; no damage, armour or hitstop; no self-collision (M1.24 gate G1 is still open).

## Mesh dimensions (rest pose)

| Mecha | Width (x) | Height (y) | Length (z) | Parts | Triangles | Doc height |
|---|---|---|---|---|---|---|
| Rhino Bastion | 2.24 m | 2.40 m | 5.05 m | 16 | 2104 | 2.4 (5.0 long) m |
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
| S2 | Ram butt | S2 (strong punch) | stand | mid | 14 | 4 | 22 | 1.78 | 1.00 |  |
| C1 | Hoof stomp | C1 (light kick) | stand | low | 8 | 3 | 12 | 0.31 | 0.29 |  |
| C2 | Horn lift | C2 (strong kick) | stand | high | 16 | 5 | 26 | 1.95 | 0.98 | anti-air |
| cS1 | Crouching swipe | S1 (light punch) | crouch | low | 7 | 3 | 11 | 0.39 | 0.53 |  |
| cS2 | Low ram | S2 (strong punch) | crouch | mid | 14 | 4 | 22 | 1.42 | 1.00 |  |
| cC1 | Hoof sweep | C1 (light kick) | crouch | low | 8 | 3 | 12 | 0.26 | 0.44 |  |
| cC2 | Rising horn | C2 (strong kick) | crouch | high | 15 | 5 | 24 | 1.56 | 1.00 | anti-air |
| aS1 | Air foreleg | S1 (light punch) | air | mid | 7 | 4 | 12 | 1.32 | 0.47 |  |
| aS2 | Air ram | S2 (strong punch) | air | high | 12 | 5 | 20 | 2.58 | 1.00 |  |
| aC1 | Air stomp | C1 (light kick) | air | mid | 8 | 4 | 14 | 1.19 | 0.37 |  |
| aC2 | Diving horn | C2 (strong kick) | air | high | 14 | 6 | 24 | 2.44 | 1.00 |  |
| GRAB | Horn hook | S1+C1 | stand | mid | 8 | 3 | 28 | 1.78 | 1.00 | grab |
| SP1_signature | Bulwark slam | Down + S1 + S2 | stand | low + high | 20 | 6 | 32 | 0.48, 1.95 | 0.98 | 3 hitboxes; Signature technique. Per-hitbox guard: the ram is high, the forelimbs are low. Shield trait: draft idea only, the shield is a guard state, not part of this move. |
| SP2_offensive | Ram charge | Down, Down-Forward, Forward + S1 or S2 | stand | mid | 18 | 10 | 30 | 1.78 | 1.00 | travels 2.5 m |
| SP3_mobility_control | Quake stomp | Down, Down-Back, Back + C1 or C2 | stand | low | 22 | 4 | 34 | 0.27 | 0.25 | 2 hitboxes; Control: low hit that knocks the target down. |

## Panther Wraith: moves

Frames at 60 per second. Reach is how far the farthest hit point is beyond the standing pushbox front. Heights are world metres at the strike pose.

| Move | Name | Input | Stance | Guard | Start | Active | Recover | Hit height | Reach | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Blade jab | S1 (light punch) | stand | mid | 4 | 2 | 8 | 1.68 | 1.03 |  |
| S2 | Rising slash | S2 (strong punch) | stand | high | 9 | 3 | 16 | 1.92 | 1.09 | anti-air |
| C1 | Shin kick | C1 (light kick) | stand | low | 5 | 2 | 9 | 0.37 | 0.81 |  |
| C2 | Sweep kick | C2 (strong kick) | stand | low | 11 | 3 | 18 | 0.59 | 0.85 |  |
| cS1 | Crouching jab | S1 (light punch) | crouch | low | 4 | 2 | 9 | 0.78 | 0.77 |  |
| cS2 | Crouching slash | S2 (strong punch) | crouch | mid | 9 | 3 | 17 | 1.35 | 1.07 |  |
| cC1 | Crouching kick | C1 (light kick) | crouch | low | 5 | 2 | 9 | 0.35 | 1.01 |  |
| cC2 | Crouching sweep | C2 (strong kick) | crouch | low | 11 | 3 | 18 | 0.57 | 1.12 |  |
| aS1 | Air jab | S1 (light punch) | air | mid | 4 | 3 | 10 | 2.28 | 0.94 |  |
| aS2 | Air slash | S2 (strong punch) | air | high | 8 | 4 | 14 | 2.72 | 1.09 |  |
| aC1 | Air kick | C1 (light kick) | air | mid | 5 | 3 | 11 | 1.17 | 0.81 |  |
| aC2 | Air heavy kick | C2 (strong kick) | air | mid | 9 | 4 | 16 | 1.39 | 0.85 |  |
| GRAB | Blade grapple | S1+C1 | stand | mid | 6 | 3 | 26 | 1.68 | 1.03 | grab |
| SP1_signature | Phantom flurry | Down + S1 + S2 | stand | mid | 14 | 8 | 26 | 1.74 | 1.06 | 2 hitboxes; Signature technique. Camouflage trait: draft idea only, not part of this move. |
| SP2_offensive | Lunge thrust | Down, Down-Forward, Forward + S1 or S2 | stand | mid | 12 | 4 | 24 | 1.68 | 1.03 | travels 2.0 m |
| SP3_mobility_control | Slide kick | Down, Down-Back, Back + C1 or C2 | stand | low | 10 | 6 | 24 | 0.28 | 0.63 | travels 1.8 m |

## Forge Ape: moves

Frames at 60 per second. Reach is how far the farthest hit point is beyond the standing pushbox front. Heights are world metres at the strike pose.

| Move | Name | Input | Stance | Guard | Start | Active | Recover | Hit height | Reach | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | Piston jab | S1 (light punch) | stand | mid | 7 | 3 | 13 | 2.3 | 0.82 |  |
| S2 | Overhead hammer | S2 (strong punch) | stand | high | 16 | 5 | 28 | 2.36 | 0.84 | anti-air |
| C1 | Stomp kick | C1 (light kick) | stand | low | 8 | 3 | 14 | 0.48 | 0.83 |  |
| C2 | Heavy kick | C2 (strong kick) | stand | mid | 15 | 4 | 26 | 0.83 | 1.08 |  |
| cS1 | Crouching jab | S1 (light punch) | crouch | low | 7 | 3 | 13 | 1.15 | 0.47 |  |
| cS2 | Rising fist | S2 (strong punch) | crouch | mid | 16 | 5 | 28 | 1.62 | 0.75 | anti-air |
| cC1 | Crouching stomp | C1 (light kick) | crouch | low | 8 | 3 | 14 | 0.42 | 1.11 |  |
| cC2 | Crouching heavy kick | C2 (strong kick) | crouch | low | 15 | 4 | 26 | 0.76 | 1.24 |  |
| aS1 | Air jab | S1 (light punch) | air | mid | 8 | 4 | 14 | 2.71 | 0.66 |  |
| aS2 | Air hammer | S2 (strong punch) | air | high | 14 | 5 | 24 | 3.16 | 0.84 |  |
| aC1 | Air stomp | C1 (light kick) | air | mid | 8 | 4 | 15 | 1.28 | 0.83 |  |
| aC2 | Air heavy kick | C2 (strong kick) | air | mid | 14 | 5 | 22 | 1.58 | 1.00 |  |
| GRAB | Bear grab | S1+C1 | stand | mid | 9 | 3 | 30 | 2.3 | 0.82 | grab |
| SP1_signature | Forge hammer | Down + S1 + S2 | stand | high | 22 | 6 | 36 | 2.36 | 0.84 | 2 hitboxes; Signature technique. The Explosive subtype is withheld until the ruling on the explosive ban. |
| SP2_offensive | Piston rush | Down, Down-Forward, Forward + S1 or S2 | stand | mid | 14 | 6 | 28 | 2.3 | 0.82 | travels 1.5 m |
| SP3_mobility_control | Quake kick | Down, Down-Back, Back + C1 or C2 | stand | low | 16 | 4 | 30 | 0.48 | 0.83 | Control: low hit that knocks the target down. |

## What is not in the package

- **Walk, jump, crouch entry and exit, block, hitstun, knockdown and getting-up timelines.** Only the 16 attack moves per mecha are authored.
- **Jump arcs, walls, grab contacts and hitstop** (M1.24 gate G4), and self-collision checks (gate G1). The defender in the probe is static, and the sweep through an extending strike is not tested because the strike pose is reached during startup.
- **Damage, stun and health numbers.** These wait for the attribute mapping (R25).
- **Hurtbox changes during a move** (a striking limb extending), and hurtboxes per stance.
- **A skeleton and skinning in the glTF.** The meshes are static, one node per part.
- **Edge lines.** They are drawn by the viewer; see the blockout style brief, still awaiting approval.
- **The Explosive subtype and the Shield and Camouflage traits.** Withheld or left out until the open rulings.

## Questions for the design team

1. Are the timing classes right? Light normals use 4 to 9 startup frames, strong ones 9 to 16, specials 12 to 22 (Panther fastest, Forge slowest, Rhino between).
2. Are the proposed forward-swing limits acceptable (shoulders -0.7 to 1.75 rad, hips -0.5 to 1.2 rad, Rhino front roots -0.5 to 1.0 rad)? They need mechanical review and skin interpenetration checks (M1.24 gate G1), which are not done.
3. Are the per-hitbox guard classes right, especially the three hitboxes of Rhino's Bulwark slam?
4. Are the crouch depths acceptable (0.22, 0.46 and 0.56 m), or do you want deeper crouches with wider knee and hip limits? Should the air stance get tucked legs?
5. Which of these moves should be dropped, renamed or redesigned first?
