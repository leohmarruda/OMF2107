# Mecha Link 2100 — Rig pivots, limits, and tolerances: provisional design-team response

> **Status: proposed geometric seed data, NOT approved dimensions or validated rigs.** The mapping of joints to four damage regions follows the approved 2026-11-24 rules; coordinate values, joint ranges, and tolerances are newly proposed.

## What developers can use now

This package supplies **explicit world-rest coordinates, one primary angular axis and range per joint, named appendages, symmetry notes, and candidate pre-production QA tolerances** for all 17 characters. It is sufficient to replace pure arbitrary placeholders for an initial review/prototype, **not** to lock production rig geometry or gameplay collision.

**Critical compatibility limitation:** We have not been given `project/robots/rig.schema.json` or the 17 working rig JSON files, so the included JSON is an **independent interchange format**, not a proven drop-in import. Developers must convert it to their schema and check coordinate conventions.

## Conventions

- Right-handed X horizontal fighting-forward, Y vertical (up), Z rendering depth/transverse; values in metres. Coordinate positions are **absolute rest-pose world coordinates**, not parent-relative offsets; obtain local offsets by subtracting the parent pivot in the same rest pose.
- Character forward is +X. Left leg/arm uses negative Z, right uses positive Z. `primary_axis` describes the anatomical joint’s proposed dominant motion: Z pitch in XY, Y yaw in XZ, X roll in YZ. Confirm axis and rotation sign with engine implementation before importing.
- A single `primary_axis` per entry is intentionally a **reduced-DOF preliminary rig**; 3D shoulders, hips and wings usually require additional DOFs for a final rig. Do not interpret one-axis entries as a statement of engineering sufficiency.
- **Continuous rotary joints:** Monowheel wheel/axle and the Tripod rotating core have `rotation_mode: continuous`; their numerical −180°…180° intervals are only angular display wraps, **not finite hard stops**. Unlimited Tripod rotation additionally needs a feasible power/signal routing solution; otherwise specify a finite stop.
- The root is always Torso and every joint has exactly one immutable region. Appendages reference their terminal joint. Other joint groups inherit their slot from each row.
- Height is representative standing height except Viper (elevated pose) and Manta (body/hover elevation); wingspans and foot spans are predominantly Z-space, not X-axis hitboxes.
- `armour` and `exposure` are deliberately **null**, because their scale and effects have not been supplied; inventing values would misrepresent balance.
- A physically shared limb assigned to Arms can support walking; the existing Arms state does not affect movement. Flight is unchanged by wing damage. Ground movement, regardless of mode, follows the approved Legs rule.

## Proposed tolerances — for pre-production review only

| Test | Proposed threshold | Important exclusion |
|---|---|---|
| Rest-pivot matching | clamp(0.002 × standing height, 5 mm, 20 mm) | Geometry QA, not tolerable gameplay misalignment |
| Rest-angle matching | ±0.5° | Not an animation keyframe target |
| Joint-limit comparison | ±0.5° | Not a physical stop/compliance model |
| Self-clearance goal | clamp(0.01 × height, 15 mm, 50 mm) | Adjacent linked parts, intended armor overlap/contact excluded |
| Mirrored-part rest positions | Same as pivot matching | Exclude Tower, Tripod and intentional asymmetry |

**Do not use these values as physics-engine collision penetration tolerances, CCD tolerances, contact slop, or solver convergence thresholds.** Those need the actual physics implementation, stable timestep, mesh scale and collision geometry. Hardware strength, actuator torque, speed, and load limits likewise remain unmeasured.

## Approved anatomical region rules (unchanged)

1. Pterosaur wing/forelimbs wholly Arms, even at ground contacts; no special flight degradation.
2. All four Goliath arms Arms; all eight Widow legs Legs (no per-limb meter).
3. Raptor Fang tail wholly Legs; Viper: posterior locomotion Legs, middle structural Torso, anterior fangs/offense Arms, sensor Head.
4. Manta thrusters / Monowheel wheel / Viper traction are Legs. Degraded Legs slows ordinary player-controlled ground-plane movement, not jumps, powered flight, scripted attack displacement or knockback.
5. The physical part struck determines damaged region; **attack height independently determines guard interactions**.

## Per-mecha proposal sheets

### 01. Rhino Bastion
**Scale (proposal):** H 2.40 m; X-extent reference 5.00 m; Z-extent reference 2.00 m. **Architecture:** armored quadruped.
**Symmetry:** bilateral except named non-mirrored components. **Constraints:** Wide ram and head-in-torso load path; forelegs map arms for damage, while locomotion remains unaffected.
**QA targets:** pivot ±0.005 m; angle ±0.5°; clearance target 0.024 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (-0.50, 1.37, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (1.45, 1.73, 0.00) | Z | -25…35 |
| `head` | `neck` | head | (2.15, 2.04, 0.00) | Y | -60…60 |
| `L_front_root` | `root` | torso | (0.90, 1.25, -0.60) | X | -25…25 |
| `L_front_knee` | `L_front_root` | arms | (1.07, 0.67, -0.76) | Z | -65…65 |
| `L_front_foot` | `L_front_knee` | arms | (1.25, 0.00, -0.88) | Z | -30…35 |
| `L_rear_root` | `root` | torso | (-1.80, 1.25, -0.60) | X | -25…25 |
| `L_rear_knee` | `L_rear_root` | legs | (-1.62, 0.67, -0.76) | Z | -65…65 |
| `L_rear_foot` | `L_rear_knee` | legs | (-1.45, 0.00, -0.88) | Z | -30…35 |
| `R_front_root` | `root` | torso | (0.90, 1.25, 0.60) | X | -25…25 |
| `R_front_knee` | `R_front_root` | arms | (1.07, 0.67, 0.76) | Z | -65…65 |
| `R_front_foot` | `R_front_knee` | arms | (1.25, 0.00, 0.88) | Z | -30…35 |
| `R_rear_root` | `root` | torso | (-1.80, 1.25, 0.60) | X | -25…25 |
| `R_rear_knee` | `R_rear_root` | legs | (-1.62, 0.67, 0.76) | Z | -65…65 |
| `R_rear_foot` | `R_rear_knee` | legs | (-1.45, 0.00, 0.88) | Z | -30…35 |
| `ram_tip` | `head` | head | (2.50, 1.78, 0.00) | Z | -10…10 |

**Appendages (proposal):** head and ram → `head` [head; gameplay]; L_front_limb → `L_front_foot` [arms; gameplay]; L_rear_limb → `L_rear_foot` [legs; gameplay]; R_front_limb → `R_front_foot` [arms; gameplay]; R_rear_limb → `R_rear_foot` [legs; gameplay]; broad horn ram → `ram_tip` [head; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 02. Panther Wraith
**Scale (proposal):** H 2.70 m; X-extent reference 1.35 m; Z-extent reference 1.00 m. **Architecture:** stealth humanoid.
**Symmetry:** bilateral. **Constraints:** Long slim legs; weapon deployed only during authored attacks.
**QA targets:** pivot ±0.005 m; angle ±0.5°; clearance target 0.027 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.54, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.00, 2.27, 0.00) | Z | -25…25 |
| `head` | `neck` | head | (0.00, 2.56, 0.00) | Y | -70…70 |
| `L_hip` | `root` | torso | (0.00, 1.32, -0.18) | X | -18…18 |
| `L_knee` | `L_hip` | legs | (0.22, 0.68, -0.21) | Z | -85…65 |
| `L_ankle` | `L_knee` | legs | (0.11, 0.18, -0.24) | Z | -35…35 |
| `L_toe` | `L_ankle` | legs | (0.35, 0.05, -0.24) | Z | -25…35 |
| `L_shoulder` | `root` | torso | (0.00, 2.11, -0.28) | X | -65…75 |
| `L_elbow` | `L_shoulder` | arms | (0.43, 1.57, -0.34) | Z | -130…30 |
| `L_wrist` | `L_elbow` | arms | (0.62, 1.22, -0.34) | Z | -50…50 |
| `L_blade` | `L_wrist` | arms | (0.84, 1.05, -0.34) | Z | 0…105 |
| `R_hip` | `root` | torso | (0.00, 1.32, 0.18) | X | -18…18 |
| `R_knee` | `R_hip` | legs | (0.22, 0.68, 0.21) | Z | -85…65 |
| `R_ankle` | `R_knee` | legs | (0.11, 0.18, 0.24) | Z | -35…35 |
| `R_toe` | `R_ankle` | legs | (0.35, 0.05, 0.24) | Z | -25…35 |
| `R_shoulder` | `root` | torso | (0.00, 2.11, 0.28) | X | -65…75 |
| `R_elbow` | `R_shoulder` | arms | (0.43, 1.57, 0.34) | Z | -130…30 |
| `R_wrist` | `R_elbow` | arms | (0.62, 1.22, 0.34) | Z | -50…50 |
| `R_blade` | `R_wrist` | arms | (0.84, 1.05, 0.34) | Z | 0…105 |

**Appendages (proposal):** sensor head → `head` [head; gameplay]; L primary arm → `L_wrist` [arms; gameplay]; L retractable blade → `L_blade` [arms; gameplay]; R primary arm → `R_wrist` [arms; gameplay]; R retractable blade → `R_blade` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 03. Falcon Raptor
**Scale (proposal):** H 2.50 m; X-extent reference 2.10 m; Z-extent reference 5.50 m. **Architecture:** avian biped.
**Symmetry:** bilateral except named non-mirrored components. **Constraints:** 5.5 m is expanded Z span, not automatic X attack range.
**QA targets:** pivot ±0.005 m; angle ±0.5°; clearance target 0.025 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.32, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.00, 1.96, 0.00) | Z | -25…25 |
| `head` | `neck` | head | (0.00, 2.36, 0.00) | Y | -70…70 |
| `L_hip` | `root` | torso | (-0.20, 1.12, -0.28) | X | -30…30 |
| `L_knee` | `L_hip` | legs | (-0.12, 0.62, -0.37) | Z | -95…70 |
| `L_talon` | `L_knee` | legs | (0.18, 0.06, -0.38) | Z | -40…45 |
| `L_wing_root` | `root` | torso | (-0.02, 1.85, -0.34) | X | -15…110 |
| `L_wing_mid` | `L_wing_root` | arms | (-0.04, 1.77, -1.10) | X | -105…30 |
| `L_wing_tip` | `L_wing_mid` | arms | (-0.18, 1.60, -2.70) | X | -115…35 |
| `R_hip` | `root` | torso | (-0.20, 1.12, 0.28) | X | -30…30 |
| `R_knee` | `R_hip` | legs | (-0.12, 0.62, 0.37) | Z | -95…70 |
| `R_talon` | `R_knee` | legs | (0.18, 0.06, 0.38) | Z | -40…45 |
| `R_wing_root` | `root` | torso | (-0.02, 1.85, 0.34) | X | -15…110 |
| `R_wing_mid` | `R_wing_root` | arms | (-0.04, 1.77, 1.10) | X | -105…30 |
| `R_wing_tip` | `R_wing_mid` | arms | (-0.18, 1.60, 2.70) | X | -115…35 |

**Appendages (proposal):** sensor head → `head` [head; gameplay]; L folding wing → `L_wing_tip` [arms; gameplay]; R folding wing → `R_wing_tip` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 04. Siege Scarab
**Scale (proposal):** H 2.20 m; X-extent reference 3.60 m; Z-extent reference 2.70 m. **Architecture:** armored hexapod.
**Symmetry:** bilateral except named non-mirrored components. **Constraints:** Six support legs all Legs; separate front manipulators Arms; carapace Torso.
**QA targets:** pivot ±0.005 m; angle ±0.5°; clearance target 0.022 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.36, 0.00) | Y | -12…12 |
| `sensor_root` | `root` | torso | (1.15, 1.52, 0.00) | Y | -40…40 |
| `sensor_head` | `sensor_root` | head | (1.55, 1.65, 0.00) | Y | -65…65 |
| `abdomen` | `root` | torso | (-1.04, 1.45, 0.00) | Z | -18…18 |
| `L_leg1_mount` | `root` | torso | (1.08, 1.36, -0.49) | Y | -60…60 |
| `L_leg1_elbow` | `L_leg1_mount` | legs | (1.37, 1.03, -1.03) | Z | -80…85 |
| `L_leg1_foot` | `L_leg1_elbow` | legs | (1.51, 0.00, -1.27) | Z | -45…45 |
| `L_leg2_mount` | `root` | torso | (0.00, 1.36, -0.49) | Y | -60…60 |
| `L_leg2_elbow` | `L_leg2_mount` | legs | (0.20, 1.03, -1.03) | Z | -80…85 |
| `L_leg2_foot` | `L_leg2_elbow` | legs | (0.31, 0.00, -1.27) | Z | -45…45 |
| `L_leg3_mount` | `root` | torso | (-1.08, 1.36, -0.49) | Y | -60…60 |
| `L_leg3_elbow` | `L_leg3_mount` | legs | (-0.97, 1.03, -1.03) | Z | -80…85 |
| `L_leg3_foot` | `L_leg3_elbow` | legs | (-0.90, 0.00, -1.27) | Z | -45…45 |
| `L_tool_mount` | `root` | torso | (1.08, 1.30, -0.35) | X | -70…70 |
| `L_tool` | `L_tool_mount` | arms | (1.84, 0.92, -0.43) | Z | -125…60 |
| `R_leg1_mount` | `root` | torso | (1.08, 1.36, 0.49) | Y | -60…60 |
| `R_leg1_elbow` | `R_leg1_mount` | legs | (1.37, 1.03, 1.03) | Z | -80…85 |
| `R_leg1_foot` | `R_leg1_elbow` | legs | (1.51, 0.00, 1.27) | Z | -45…45 |
| `R_leg2_mount` | `root` | torso | (0.00, 1.36, 0.49) | Y | -60…60 |
| `R_leg2_elbow` | `R_leg2_mount` | legs | (0.20, 1.03, 1.03) | Z | -80…85 |
| `R_leg2_foot` | `R_leg2_elbow` | legs | (0.31, 0.00, 1.27) | Z | -45…45 |
| `R_leg3_mount` | `root` | torso | (-1.08, 1.36, 0.49) | Y | -60…60 |
| `R_leg3_elbow` | `R_leg3_mount` | legs | (-0.97, 1.03, 1.03) | Z | -80…85 |
| `R_leg3_foot` | `R_leg3_elbow` | legs | (-0.90, 0.00, 1.27) | Z | -45…45 |
| `R_tool_mount` | `root` | torso | (1.08, 1.30, 0.35) | X | -70…70 |
| `R_tool` | `R_tool_mount` | arms | (1.84, 0.92, 0.43) | Z | -125…60 |

**Appendages (proposal):** back shell → `abdomen` [torso; gameplay]; L_leg1 → `L_leg1_foot` [legs; gameplay]; L_leg2 → `L_leg2_foot` [legs; gameplay]; L_leg3 → `L_leg3_foot` [legs; gameplay]; L manipulator → `L_tool` [arms; gameplay]; R_leg1 → `R_leg1_foot` [legs; gameplay]; R_leg2 → `R_leg2_foot` [legs; gameplay]; R_leg3 → `R_leg3_foot` [legs; gameplay]; R manipulator → `R_tool` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 05. Forge Ape
**Scale (proposal):** H 3.40 m; X-extent reference 1.35 m; Z-extent reference 2.00 m. **Architecture:** industrial gorilla biped.
**Symmetry:** bilateral. **Constraints:** Large upper forearms; no extra explosive-projectile hardware.
**QA targets:** pivot ±0.007 m; angle ±0.5°; clearance target 0.034 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.94, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.00, 2.86, 0.00) | Z | -25…25 |
| `head` | `neck` | head | (0.00, 3.23, 0.00) | Y | -70…70 |
| `L_hip` | `root` | torso | (0.00, 1.67, -0.31) | X | -18…18 |
| `L_knee` | `L_hip` | legs | (0.27, 0.85, -0.36) | Z | -85…65 |
| `L_ankle` | `L_knee` | legs | (0.14, 0.22, -0.41) | Z | -35…35 |
| `L_toe` | `L_ankle` | legs | (0.44, 0.07, -0.41) | Z | -25…35 |
| `L_shoulder` | `root` | torso | (0.00, 2.65, -0.48) | X | -65…75 |
| `L_elbow` | `L_shoulder` | arms | (0.54, 1.97, -0.58) | Z | -130…30 |
| `L_wrist` | `L_elbow` | arms | (0.78, 1.53, -0.58) | Z | -50…50 |
| `R_hip` | `root` | torso | (0.00, 1.67, 0.31) | X | -18…18 |
| `R_knee` | `R_hip` | legs | (0.27, 0.85, 0.36) | Z | -85…65 |
| `R_ankle` | `R_knee` | legs | (0.14, 0.22, 0.41) | Z | -35…35 |
| `R_toe` | `R_ankle` | legs | (0.44, 0.07, 0.41) | Z | -25…35 |
| `R_shoulder` | `root` | torso | (0.00, 2.65, 0.48) | X | -65…75 |
| `R_elbow` | `R_shoulder` | arms | (0.54, 1.97, 0.58) | Z | -130…30 |
| `R_wrist` | `R_elbow` | arms | (0.78, 1.53, 0.58) | Z | -50…50 |

**Appendages (proposal):** sensor head → `head` [head; gameplay]; L primary arm → `L_wrist` [arms; gameplay]; R primary arm → `R_wrist` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 06. Manta Skimmer
**Scale (proposal):** H 0.85 m; X-extent reference 2.60 m; Z-extent reference 4.20 m. **Architecture:** hover manta.
**Symmetry:** bilateral except named non-mirrored components. **Constraints:** Height measured with low hover; core depth .65 m; expanded fin span along Z. Hover drives Legs.
**QA targets:** pivot ±0.005 m; angle ±0.5°; clearance target 0.015 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 0.45, 0.00) | Y | -12…12 |
| `sensor_nose` | `root` | head | (1.20, 0.42, 0.00) | Y | -50…50 |
| `L_fin_root` | `root` | torso | (-0.05, 0.46, -0.40) | X | -50…50 |
| `L_fin_mid` | `L_fin_root` | arms | (-0.08, 0.39, -1.25) | X | -65…65 |
| `L_fin_tip` | `L_fin_mid` | arms | (-0.26, 0.31, -2.10) | X | -75…75 |
| `L_thruster` | `root` | legs | (-0.40, 0.19, -0.48) | X | -25…25 |
| `R_fin_root` | `root` | torso | (-0.05, 0.46, 0.40) | X | -50…50 |
| `R_fin_mid` | `R_fin_root` | arms | (-0.08, 0.39, 1.25) | X | -65…65 |
| `R_fin_tip` | `R_fin_mid` | arms | (-0.26, 0.31, 2.10) | X | -75…75 |
| `R_thruster` | `root` | legs | (-0.40, 0.19, 0.48) | X | -25…25 |

**Appendages (proposal):** L fin → `L_fin_tip` [arms; gameplay]; L hover thruster → `L_thruster` [legs; gameplay]; R fin → `R_fin_tip` [arms; gameplay]; R hover thruster → `R_thruster` [legs; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 07. Titan Atlas
**Scale (proposal):** H 7.20 m; X-extent reference 2.35 m; Z-extent reference 2.80 m. **Architecture:** structural giant biped.
**Symmetry:** bilateral. **Constraints:** Reach down to small opponents must be checked in gameplay.
**QA targets:** pivot ±0.014 m; angle ±0.5°; clearance target 0.050 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 4.10, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.00, 6.05, 0.00) | Z | -25…25 |
| `head` | `neck` | head | (0.00, 6.84, 0.00) | Y | -70…70 |
| `L_hip` | `root` | torso | (0.00, 3.53, -0.31) | X | -18…18 |
| `L_knee` | `L_hip` | legs | (0.58, 1.80, -0.36) | Z | -85…65 |
| `L_ankle` | `L_knee` | legs | (0.29, 0.47, -0.41) | Z | -35…35 |
| `L_toe` | `L_ankle` | legs | (0.94, 0.14, -0.41) | Z | -25…35 |
| `L_shoulder` | `root` | torso | (0.00, 5.62, -0.48) | X | -65…75 |
| `L_elbow` | `L_shoulder` | arms | (1.15, 4.18, -0.58) | Z | -130…30 |
| `L_wrist` | `L_elbow` | arms | (1.66, 3.24, -0.58) | Z | -50…50 |
| `R_hip` | `root` | torso | (0.00, 3.53, 0.31) | X | -18…18 |
| `R_knee` | `R_hip` | legs | (0.58, 1.80, 0.36) | Z | -85…65 |
| `R_ankle` | `R_knee` | legs | (0.29, 0.47, 0.41) | Z | -35…35 |
| `R_toe` | `R_ankle` | legs | (0.94, 0.14, 0.41) | Z | -25…35 |
| `R_shoulder` | `root` | torso | (0.00, 5.62, 0.48) | X | -65…75 |
| `R_elbow` | `R_shoulder` | arms | (1.15, 4.18, 0.58) | Z | -130…30 |
| `R_wrist` | `R_elbow` | arms | (1.66, 3.24, 0.58) | Z | -50…50 |

**Appendages (proposal):** sensor head → `head` [head; gameplay]; L primary arm → `L_wrist` [arms; gameplay]; R primary arm → `R_wrist` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 08. Modular Jackal
**Scale (proposal):** H 1.90 m; X-extent reference 3.20 m; Z-extent reference 1.10 m. **Architecture:** adaptive quadruped.
**Symmetry:** bilateral except named non-mirrored components. **Constraints:** Forelimbs Arms; rear legs Legs; fixed weapon suite (no live swap).
**QA targets:** pivot ±0.005 m; angle ±0.5°; clearance target 0.019 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (-0.32, 1.08, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.93, 1.37, 0.00) | Z | -25…35 |
| `head` | `neck` | head | (1.38, 1.61, 0.00) | Y | -60…60 |
| `L_front_root` | `root` | torso | (0.58, 0.99, -0.33) | X | -25…25 |
| `L_front_knee` | `L_front_root` | arms | (0.69, 0.53, -0.42) | Z | -65…65 |
| `L_front_foot` | `L_front_knee` | arms | (0.80, 0.00, -0.48) | Z | -30…35 |
| `L_rear_root` | `root` | torso | (-1.15, 0.99, -0.33) | X | -25…25 |
| `L_rear_knee` | `L_rear_root` | legs | (-1.04, 0.53, -0.42) | Z | -65…65 |
| `L_rear_foot` | `L_rear_knee` | legs | (-0.93, 0.00, -0.48) | Z | -30…35 |
| `R_front_root` | `root` | torso | (0.58, 0.99, 0.33) | X | -25…25 |
| `R_front_knee` | `R_front_root` | arms | (0.69, 0.53, 0.42) | Z | -65…65 |
| `R_front_foot` | `R_front_knee` | arms | (0.80, 0.00, 0.48) | Z | -30…35 |
| `R_rear_root` | `root` | torso | (-1.15, 0.99, 0.33) | X | -25…25 |
| `R_rear_knee` | `R_rear_root` | legs | (-1.04, 0.53, 0.42) | Z | -65…65 |
| `R_rear_foot` | `R_rear_knee` | legs | (-0.93, 0.00, 0.48) | Z | -30…35 |
| `dorsal_emitter` | `root` | torso | (-0.34, 1.61, 0.00) | Z | -15…45 |

**Appendages (proposal):** head and ram → `head` [head; gameplay]; L_front_limb → `L_front_foot` [arms; gameplay]; L_rear_limb → `L_rear_foot` [legs; gameplay]; R_front_limb → `R_front_foot` [arms; gameplay]; R_rear_limb → `R_rear_foot` [legs; gameplay]; fixed energy emitter → `dorsal_emitter` [torso; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 09. Viper Coil
**Scale (proposal):** H 2.50 m; X-extent reference 6.00 m; Z-extent reference 0.85 m. **Architecture:** articulated serpent.
**Symmetry:** axial serial chain, no bilateral symmetry. **Constraints:** 2.5 m = elevated fighting posture, not total body height. 16 axial modules with fixed partition.
**QA targets:** pivot ±0.005 m; angle ±0.5°; clearance target 0.025 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (-1.10, 0.50, 0.00) | Y | -12…12 |
| `segment_01` | `root` | legs | (-2.39, 0.43, 0.05) | Y | -25…25 |
| `segment_02` | `segment_01` | legs | (-2.06, 0.47, 0.08) | Y | -25…25 |
| `segment_03` | `segment_02` | legs | (-1.73, 0.46, 0.10) | Y | -25…25 |
| `segment_04` | `segment_03` | legs | (-1.40, 0.40, 0.09) | Y | -25…25 |
| `segment_05` | `segment_04` | legs | (-1.07, 0.32, 0.06) | Y | -25…25 |
| `segment_06` | `segment_05` | torso | (-0.74, 0.26, 0.01) | Y | -25…25 |
| `segment_07` | `segment_06` | torso | (-0.41, 0.25, -0.04) | Y | -25…25 |
| `segment_08` | `segment_07` | torso | (-0.08, 0.29, -0.08) | Y | -25…25 |
| `segment_09` | `segment_08` | torso | (0.25, 0.36, -0.10) | Y | -25…25 |
| `segment_10` | `segment_09` | torso | (0.58, 0.43, -0.10) | Y | -25…25 |
| `segment_11` | `segment_10` | torso | (0.91, 0.47, -0.07) | Y | -25…25 |
| `segment_12` | `segment_11` | arms | (1.24, 1.80, -0.03) | Y | -25…25 |
| `segment_13` | `segment_12` | arms | (1.57, 1.92, 0.02) | Y | -25…25 |
| `segment_14` | `segment_13` | arms | (1.90, 2.04, 0.07) | Y | -25…25 |
| `segment_15` | `segment_14` | arms | (2.23, 2.16, 0.09) | Y | -25…25 |
| `segment_16` | `segment_15` | head | (2.56, 2.28, 0.10) | Y | -25…25 |
| `fang_L` | `segment_16` | arms | (2.60, 2.12, -0.17) | Z | -35…35 |
| `fang_R` | `segment_16` | arms | (2.60, 2.12, 0.17) | Z | -35…35 |

**Appendages (proposal):** posterior traction chain → `segment_05` [legs; gameplay]; structural middle chain → `segment_11` [torso; gameplay]; offensive front chain → `segment_15` [arms; gameplay]; sensor head → `segment_16` [head; gameplay]; fang assemblies → `fang_L` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 10. Tower Duelist
**Scale (proposal):** H 3.10 m; X-extent reference 1.35 m; Z-extent reference 1.80 m. **Architecture:** asymmetric duelist.
**Symmetry:** asymmetric shield-bearing body. **Constraints:** One large left protective half; nonmirrored shield support.
**QA targets:** pivot ±0.006 m; angle ±0.5°; clearance target 0.031 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.77, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.00, 2.60, 0.00) | Z | -25…25 |
| `head` | `neck` | head | (0.00, 2.94, 0.00) | Y | -70…70 |
| `L_hip` | `root` | torso | (0.00, 1.52, -0.31) | X | -18…18 |
| `L_knee` | `L_hip` | legs | (0.25, 0.78, -0.36) | Z | -85…65 |
| `L_ankle` | `L_knee` | legs | (0.12, 0.20, -0.41) | Z | -35…35 |
| `L_toe` | `L_ankle` | legs | (0.40, 0.06, -0.41) | Z | -25…35 |
| `L_shoulder` | `root` | torso | (0.00, 2.42, -0.48) | X | -65…75 |
| `L_elbow` | `L_shoulder` | arms | (0.50, 1.80, -0.58) | Z | -130…30 |
| `L_wrist` | `L_elbow` | arms | (0.71, 1.40, -0.58) | Z | -50…50 |
| `shield_mount` | `L_shoulder` | arms | (-0.37, 2.14, -0.60) | Y | -70…50 |
| `shield_plate` | `shield_mount` | arms | (-0.56, 1.71, -0.72) | Z | -25…55 |
| `R_hip` | `root` | torso | (0.00, 1.52, 0.31) | X | -18…18 |
| `R_knee` | `R_hip` | legs | (0.25, 0.78, 0.36) | Z | -85…65 |
| `R_ankle` | `R_knee` | legs | (0.12, 0.20, 0.41) | Z | -35…35 |
| `R_toe` | `R_ankle` | legs | (0.40, 0.06, 0.41) | Z | -25…35 |
| `R_shoulder` | `root` | torso | (0.00, 2.42, 0.48) | X | -65…75 |
| `R_elbow` | `R_shoulder` | arms | (0.50, 1.80, 0.58) | Z | -130…30 |
| `R_wrist` | `R_elbow` | arms | (0.71, 1.40, 0.58) | Z | -50…50 |

**Appendages (proposal):** sensor head → `head` [head; gameplay]; L primary arm → `L_wrist` [arms; gameplay]; integrated armored side → `shield_plate` [arms; gameplay]; R primary arm → `R_wrist` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 11. Raptor Fang
**Scale (proposal):** H 2.50 m; X-extent reference 4.30 m; Z-extent reference 0.95 m. **Architecture:** raptor biped.
**Symmetry:** bilateral except named non-mirrored components. **Constraints:** Long tail assigned entirely Legs. Standing body horizontal.
**QA targets:** pivot ±0.005 m; angle ±0.5°; clearance target 0.025 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.33, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.66, 1.53, 0.00) | Z | -35…30 |
| `head` | `neck` | head | (1.15, 1.78, 0.00) | Y | -60…60 |
| `L_hip` | `root` | torso | (-0.45, 1.34, -0.22) | X | -25…25 |
| `L_knee` | `L_hip` | legs | (-0.16, 0.62, -0.28) | Z | -105…70 |
| `L_claw` | `L_knee` | legs | (0.34, 0.04, -0.29) | Z | -45…40 |
| `L_claw_root` | `root` | torso | (0.52, 1.29, -0.27) | X | -50…50 |
| `L_foreclaw` | `L_claw_root` | arms | (0.95, 1.10, -0.32) | Z | -100…35 |
| `R_hip` | `root` | torso | (-0.45, 1.34, 0.22) | X | -25…25 |
| `R_knee` | `R_hip` | legs | (-0.16, 0.62, 0.28) | Z | -105…70 |
| `R_claw` | `R_knee` | legs | (0.34, 0.04, 0.29) | Z | -45…40 |
| `R_claw_root` | `root` | torso | (0.52, 1.29, 0.27) | X | -50…50 |
| `R_foreclaw` | `R_claw_root` | arms | (0.95, 1.10, 0.32) | Z | -100…35 |
| `tail_1` | `root` | legs | (-0.88, 1.22, 0.00) | Y | -40…40 |
| `tail_2` | `tail_1` | legs | (-1.40, 1.13, 0.00) | Y | -40…40 |
| `tail_3` | `tail_2` | legs | (-1.92, 1.04, 0.00) | Y | -40…40 |
| `tail_4` | `tail_3` | legs | (-2.24, 0.95, 0.00) | Y | -40…40 |

**Appendages (proposal):** L grabbing claw → `L_foreclaw` [arms; gameplay]; R grabbing claw → `R_foreclaw` [arms; gameplay]; balancing striking tail → `tail_4` [legs; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 12. Pterosaur Striker
**Scale (proposal):** H 2.80 m; X-extent reference 3.60 m; Z-extent reference 6.00 m. **Architecture:** wing-forelimb quadruped.
**Symmetry:** bilateral except named non-mirrored components. **Constraints:** Whole wing-forelimb including ground contact stays Arms; no wing damage flight penalty.
**QA targets:** pivot ±0.006 m; angle ±0.5°; clearance target 0.028 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.60, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.00, 2.23, 0.00) | Z | -25…25 |
| `head` | `neck` | head | (0.00, 2.68, 0.00) | Y | -70…70 |
| `ram` | `head` | head | (1.52, 2.42, 0.00) | Z | -12…12 |
| `L_rear_hip` | `root` | torso | (-0.85, 1.25, -0.45) | X | -22…25 |
| `L_rear_knee` | `L_rear_hip` | legs | (-0.85, 0.65, -0.55) | Z | -75…75 |
| `L_rear_foot` | `L_rear_knee` | legs | (-0.55, 0.00, -0.63) | Z | -40…35 |
| `L_wing_root` | `root` | torso | (0.00, 1.95, -0.48) | X | -25…95 |
| `L_wing_elbow` | `L_wing_root` | arms | (0.35, 1.28, -1.20) | X | -120…25 |
| `L_wing_outer` | `L_wing_elbow` | arms | (0.10, 1.60, -3.00) | X | -100…25 |
| `L_wing_foot` | `L_wing_elbow` | arms | (0.73, 0.00, -0.95) | Z | -60…70 |
| `R_rear_hip` | `root` | torso | (-0.85, 1.25, 0.45) | X | -22…25 |
| `R_rear_knee` | `R_rear_hip` | legs | (-0.85, 0.65, 0.55) | Z | -75…75 |
| `R_rear_foot` | `R_rear_knee` | legs | (-0.55, 0.00, 0.63) | Z | -40…35 |
| `R_wing_root` | `root` | torso | (0.00, 1.95, 0.48) | X | -25…95 |
| `R_wing_elbow` | `R_wing_root` | arms | (0.35, 1.28, 1.20) | X | -120…25 |
| `R_wing_outer` | `R_wing_elbow` | arms | (0.10, 1.60, 3.00) | X | -100…25 |
| `R_wing_foot` | `R_wing_elbow` | arms | (0.73, 0.00, 0.95) | Z | -60…70 |

**Appendages (proposal):** sensor head → `head` [head; gameplay]; reinforced forward ram → `ram` [head; gameplay]; L wing and forelimb → `L_wing_outer` [arms; gameplay]; L wing contact pad → `L_wing_foot` [arms; gameplay]; R wing and forelimb → `R_wing_outer` [arms; gameplay]; R wing contact pad → `R_wing_foot` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 13. Widow Engineer
**Scale (proposal):** H 3.00 m; X-extent reference 1.30 m; Z-extent reference 3.80 m. **Architecture:** elevated eight-legged arachnid.
**Symmetry:** bilateral except named non-mirrored components. **Constraints:** Eight supports exactly one Legs slot; two ventral palps Arms.
**QA targets:** pivot ±0.006 m; angle ±0.5°; clearance target 0.030 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.86, 0.00) | Y | -12…12 |
| `sensor_root` | `root` | torso | (0.42, 2.07, 0.00) | Y | -40…40 |
| `sensor_head` | `sensor_root` | head | (0.56, 2.25, 0.00) | Y | -65…65 |
| `abdomen` | `root` | torso | (-0.38, 1.98, 0.00) | Z | -18…18 |
| `L_leg1_mount` | `root` | torso | (0.39, 1.86, -0.68) | Y | -60…60 |
| `L_leg1_elbow` | `L_leg1_mount` | legs | (0.49, 1.41, -1.44) | Z | -80…85 |
| `L_leg1_foot` | `L_leg1_elbow` | legs | (0.55, 0.00, -1.79) | Z | -45…45 |
| `L_leg2_mount` | `root` | torso | (0.13, 1.86, -0.68) | Y | -60…60 |
| `L_leg2_elbow` | `L_leg2_mount` | legs | (0.20, 1.41, -1.44) | Z | -80…85 |
| `L_leg2_foot` | `L_leg2_elbow` | legs | (0.24, 0.00, -1.79) | Z | -45…45 |
| `L_leg3_mount` | `root` | torso | (-0.13, 1.86, -0.68) | Y | -60…60 |
| `L_leg3_elbow` | `L_leg3_mount` | legs | (-0.09, 1.41, -1.44) | Z | -80…85 |
| `L_leg3_foot` | `L_leg3_elbow` | legs | (-0.07, 0.00, -1.79) | Z | -45…45 |
| `L_leg4_mount` | `root` | torso | (-0.39, 1.86, -0.68) | Y | -60…60 |
| `L_leg4_elbow` | `L_leg4_mount` | legs | (-0.38, 1.41, -1.44) | Z | -80…85 |
| `L_leg4_foot` | `L_leg4_elbow` | legs | (-0.37, 0.00, -1.79) | Z | -45…45 |
| `L_tool_mount` | `root` | torso | (0.39, 1.77, -0.49) | X | -70…70 |
| `L_tool` | `L_tool_mount` | arms | (0.66, 1.26, -0.61) | Z | -125…60 |
| `R_leg1_mount` | `root` | torso | (0.39, 1.86, 0.68) | Y | -60…60 |
| `R_leg1_elbow` | `R_leg1_mount` | legs | (0.49, 1.41, 1.44) | Z | -80…85 |
| `R_leg1_foot` | `R_leg1_elbow` | legs | (0.55, 0.00, 1.79) | Z | -45…45 |
| `R_leg2_mount` | `root` | torso | (0.13, 1.86, 0.68) | Y | -60…60 |
| `R_leg2_elbow` | `R_leg2_mount` | legs | (0.20, 1.41, 1.44) | Z | -80…85 |
| `R_leg2_foot` | `R_leg2_elbow` | legs | (0.24, 0.00, 1.79) | Z | -45…45 |
| `R_leg3_mount` | `root` | torso | (-0.13, 1.86, 0.68) | Y | -60…60 |
| `R_leg3_elbow` | `R_leg3_mount` | legs | (-0.09, 1.41, 1.44) | Z | -80…85 |
| `R_leg3_foot` | `R_leg3_elbow` | legs | (-0.07, 0.00, 1.79) | Z | -45…45 |
| `R_leg4_mount` | `root` | torso | (-0.39, 1.86, 0.68) | Y | -60…60 |
| `R_leg4_elbow` | `R_leg4_mount` | legs | (-0.38, 1.41, 1.44) | Z | -80…85 |
| `R_leg4_foot` | `R_leg4_elbow` | legs | (-0.37, 0.00, 1.79) | Z | -45…45 |
| `R_tool_mount` | `root` | torso | (0.39, 1.77, 0.49) | X | -70…70 |
| `R_tool` | `R_tool_mount` | arms | (0.66, 1.26, 0.61) | Z | -125…60 |

**Appendages (proposal):** back shell → `abdomen` [torso; gameplay]; L_leg1 → `L_leg1_foot` [legs; gameplay]; L_leg2 → `L_leg2_foot` [legs; gameplay]; L_leg3 → `L_leg3_foot` [legs; gameplay]; L_leg4 → `L_leg4_foot` [legs; gameplay]; L manipulator → `L_tool` [arms; gameplay]; R_leg1 → `R_leg1_foot` [legs; gameplay]; R_leg2 → `R_leg2_foot` [legs; gameplay]; R_leg3 → `R_leg3_foot` [legs; gameplay]; R_leg4 → `R_leg4_foot` [legs; gameplay]; R manipulator → `R_tool` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 14. Arena Goliath
**Scale (proposal):** H 4.00 m; X-extent reference 2.35 m; Z-extent reference 2.20 m. **Architecture:** hierarchical four-arm humanoid.
**Symmetry:** bilateral. **Constraints:** All four arms map to Arms; avoid self-intersection between upper and lower pair.
**QA targets:** pivot ±0.008 m; angle ±0.5°; clearance target 0.040 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 2.28, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.00, 3.36, 0.00) | Z | -25…25 |
| `head` | `neck` | head | (0.00, 3.80, 0.00) | Y | -70…70 |
| `L_hip` | `root` | torso | (0.00, 1.96, -0.31) | X | -18…18 |
| `L_knee` | `L_hip` | legs | (0.32, 1.00, -0.36) | Z | -85…65 |
| `L_ankle` | `L_knee` | legs | (0.16, 0.26, -0.41) | Z | -35…35 |
| `L_toe` | `L_ankle` | legs | (0.52, 0.08, -0.41) | Z | -25…35 |
| `L_shoulder` | `root` | torso | (0.00, 3.12, -0.48) | X | -65…75 |
| `L_elbow` | `L_shoulder` | arms | (0.64, 2.32, -0.58) | Z | -130…30 |
| `L_wrist` | `L_elbow` | arms | (0.92, 1.80, -0.58) | Z | -50…50 |
| `R_hip` | `root` | torso | (0.00, 1.96, 0.31) | X | -18…18 |
| `R_knee` | `R_hip` | legs | (0.32, 1.00, 0.36) | Z | -85…65 |
| `R_ankle` | `R_knee` | legs | (0.16, 0.26, 0.41) | Z | -35…35 |
| `R_toe` | `R_ankle` | legs | (0.52, 0.08, 0.41) | Z | -25…35 |
| `R_shoulder` | `root` | torso | (0.00, 3.12, 0.48) | X | -65…75 |
| `R_elbow` | `R_shoulder` | arms | (0.64, 2.32, 0.58) | Z | -130…30 |
| `R_wrist` | `R_elbow` | arms | (0.92, 1.80, 0.58) | Z | -50…50 |
| `L_lower_shoulder` | `root` | torso | (0.03, 2.40, -0.45) | X | -55…55 |
| `L_lower_elbow` | `L_lower_shoulder` | arms | (0.33, 1.93, -0.58) | Z | -115…50 |
| `L_lower_gripper` | `L_lower_elbow` | arms | (0.62, 1.72, -0.60) | Z | -65…65 |
| `R_lower_shoulder` | `root` | torso | (0.03, 2.40, 0.45) | X | -55…55 |
| `R_lower_elbow` | `R_lower_shoulder` | arms | (0.33, 1.93, 0.58) | Z | -115…50 |
| `R_lower_gripper` | `R_lower_elbow` | arms | (0.62, 1.72, 0.60) | Z | -65…65 |

**Appendages (proposal):** sensor head → `head` [head; gameplay]; L primary arm → `L_wrist` [arms; gameplay]; R primary arm → `R_wrist` [arms; gameplay]; L secondary grappler → `L_lower_gripper` [arms; gameplay]; R secondary grappler → `R_lower_gripper` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 15. Tripod Core
**Scale (proposal):** H 3.60 m; X-extent reference 3.20 m; Z-extent reference 3.20 m. **Architecture:** radial tripod.
**Symmetry:** threefold radial, yawing head; no bilateral mirror. **Constraints:** Three legs 120 degrees in XZ plane; no bilateral symmetry; two tool arms on rotating sensor core.
**QA targets:** pivot ±0.007 m; angle ±0.5°; clearance target 0.036 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.55, 0.00) | Y | -12…12 |
| `core_yaw` | `root` | head | (0.00, 2.66, 0.00) | Y | continuous (wrap ±180) |
| `leg_1_hip` | `root` | torso | (0.34, 1.40, 0.00) | Y | -55…55 |
| `leg_1_knee` | `leg_1_hip` | legs | (0.92, 0.76, 0.00) | Z | -70…70 |
| `leg_1_foot` | `leg_1_knee` | legs | (1.52, 0.00, 0.00) | X | -30…30 |
| `leg_2_hip` | `root` | torso | (-0.17, 1.40, 0.29) | Y | -55…55 |
| `leg_2_knee` | `leg_2_hip` | legs | (-0.46, 0.76, 0.80) | Z | -70…70 |
| `leg_2_foot` | `leg_2_knee` | legs | (-0.76, 0.00, 1.32) | X | -30…30 |
| `leg_3_hip` | `root` | torso | (-0.17, 1.40, -0.29) | Y | -55…55 |
| `leg_3_knee` | `leg_3_hip` | legs | (-0.46, 0.76, -0.80) | Z | -70…70 |
| `leg_3_foot` | `leg_3_knee` | legs | (-0.76, 0.00, -1.32) | X | -30…30 |
| `L_tool_root` | `core_yaw` | head | (0.24, 2.62, -0.28) | X | -80…75 |
| `L_tool_tip` | `L_tool_root` | arms | (0.72, 2.25, -0.45) | Z | -105…60 |
| `R_tool_root` | `core_yaw` | head | (0.24, 2.62, 0.28) | X | -80…75 |
| `R_tool_tip` | `R_tool_root` | arms | (0.72, 2.25, 0.45) | Z | -105…60 |

**Appendages (proposal):** radial support leg 1 → `leg_1_foot` [legs; gameplay]; radial support leg 2 → `leg_2_foot` [legs; gameplay]; radial support leg 3 → `leg_3_foot` [legs; gameplay]; L retractable tool → `L_tool_tip` [arms; gameplay]; R retractable tool → `R_tool_tip` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 16. Mantis Reaver
**Scale (proposal):** H 3.30 m; X-extent reference 1.35 m; Z-extent reference 1.45 m. **Architecture:** biped mantis.
**Symmetry:** bilateral. **Constraints:** Scythe folding is the primary critical articulation; verify bilateral clearance.
**QA targets:** pivot ±0.007 m; angle ±0.5°; clearance target 0.033 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.88, 0.00) | Y | -12…12 |
| `neck` | `root` | torso | (0.00, 2.77, 0.00) | Z | -25…25 |
| `head` | `neck` | head | (0.00, 3.13, 0.00) | Y | -70…70 |
| `L_hip` | `root` | torso | (0.00, 1.62, -0.26) | X | -18…18 |
| `L_knee` | `L_hip` | legs | (0.26, 0.82, -0.30) | Z | -85…65 |
| `L_ankle` | `L_knee` | legs | (0.13, 0.21, -0.34) | Z | -35…35 |
| `L_toe` | `L_ankle` | legs | (0.43, 0.07, -0.34) | Z | -25…35 |
| `L_shoulder` | `root` | torso | (0.00, 2.57, -0.41) | X | -65…75 |
| `L_elbow` | `L_shoulder` | arms | (0.53, 1.91, -0.49) | Z | -130…30 |
| `L_wrist` | `L_elbow` | arms | (0.76, 1.49, -0.49) | Z | -70…85 |
| `L_scythe_hinge` | `L_wrist` | arms | (0.99, 1.75, -0.49) | Z | -155…5 |
| `L_scythe_tip` | `L_scythe_hinge` | arms | (1.39, 1.55, -0.49) | Z | -15…25 |
| `R_hip` | `root` | torso | (0.00, 1.62, 0.26) | X | -18…18 |
| `R_knee` | `R_hip` | legs | (0.26, 0.82, 0.30) | Z | -85…65 |
| `R_ankle` | `R_knee` | legs | (0.13, 0.21, 0.34) | Z | -35…35 |
| `R_toe` | `R_ankle` | legs | (0.43, 0.07, 0.34) | Z | -25…35 |
| `R_shoulder` | `root` | torso | (0.00, 2.57, 0.41) | X | -65…75 |
| `R_elbow` | `R_shoulder` | arms | (0.53, 1.91, 0.49) | Z | -130…30 |
| `R_wrist` | `R_elbow` | arms | (0.76, 1.49, 0.49) | Z | -70…85 |
| `R_scythe_hinge` | `R_wrist` | arms | (0.99, 1.75, 0.49) | Z | -155…5 |
| `R_scythe_tip` | `R_scythe_hinge` | arms | (1.39, 1.55, 0.49) | Z | -15…25 |

**Appendages (proposal):** sensor head → `head` [head; gameplay]; L primary arm → `L_wrist` [arms; gameplay]; L folding scythe → `L_scythe_tip` [arms; gameplay]; R primary arm → `R_wrist` [arms; gameplay]; R folding scythe → `R_scythe_tip` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

### 17. Monowheel Striker
**Scale (proposal):** H 3.20 m; X-extent reference 3.00 m; Z-extent reference 0.90 m. **Architecture:** giant central monowheel.
**Symmetry:** wheel plane X-Y, arm pair bilateral in Z. **Constraints:** Large 3.0 m central drive ring and suspended core; wheel assigned Legs; rolling about Z.
**QA targets:** pivot ±0.006 m; angle ±0.5°; clearance target 0.032 m (exclusions apply).

| Joint | Parent | Region | Rest pivot (X,Y,Z) m | Axis | Range ° |
|---|---|---|---|---|---|
| `root` | `—` | torso | (0.00, 1.56, 0.00) | Y | -12…12 |
| `wheel_axle` | `root` | legs | (0.00, 1.50, 0.00) | Z | continuous (wrap ±180) |
| `wheel_rim` | `wheel_axle` | legs | (0.00, 1.50, 0.00) | Z | continuous (wrap ±180) |
| `sensor_head` | `root` | head | (0.20, 2.37, 0.00) | Y | -60…60 |
| `L_arm_mount` | `root` | torso | (0.35, 1.91, -0.23) | X | -65…65 |
| `L_arm_elbow` | `L_arm_mount` | arms | (1.01, 1.79, -0.35) | Z | -100…65 |
| `L_striker` | `L_arm_elbow` | arms | (1.46, 1.48, -0.36) | Z | -50…55 |
| `R_arm_mount` | `root` | torso | (0.35, 1.91, 0.23) | X | -65…65 |
| `R_arm_elbow` | `R_arm_mount` | arms | (1.01, 1.79, 0.35) | Z | -100…65 |
| `R_striker` | `R_arm_elbow` | arms | (1.46, 1.48, 0.36) | Z | -50…55 |

**Appendages (proposal):** single 3m diameter wheel → `wheel_rim` [legs; gameplay]; L telescoping striker → `L_striker` [arms; gameplay]; R telescoping striker → `R_striker` [arms; gameplay].

**Armor/exposure:** intentionally not set; agree calibration/scale first.

## Required developer verification before production lock

- Match every proposed joint to the existing rig’s exact part identifiers; report missing links, extra links, and semantic disagreements rather than silently renaming.
- Confirm the skeletal transforms use expected coordinate convention, root, parent-relative positions, rest-orientation quaternions, and scale.
- Add secondary/tertiary DOFs to limbs that need true 3D movement. Confirm symmetry exceptions and choose rest angles that do not self-intersect.
- Validate every attack’s actual posed and swept geometry against all opposing height classes, with early priority to Rhino/Panther and Viper/Widow/Manta.
- Measure strength, joint actuator torque, torque-speed characteristics, stabilisation, feet contact and flight propulsion before calling any mechanism mechanically viable.
- Set armour/exposure scales and target areas from defined data; do not treat null as zero.
- Establish actual solver tolerances from the chosen engine and collision geometry; do not use QA targets as contact thresholds.
- Request signoff on the proposed sizes, pivots and ranges after 3D concept sketches; they remain unapproved until then.

## Open decisions

1. Authoritative character dimensions and silhouettes from dimensioned 3-view drawings.
2. Whether the first release includes each design; 17 are candidate archetypes, not all guaranteed launch fighters.
3. Collision hit region segmentation across physically connected torso/head/wing structures, especially Viper and Pterosaur.
4. Rig DOF representation and exact JSON schema; whether a joint may have multiple axes of rotation.
5. Units and tuning semantics for armor and exposure.
6. Separate *solver collision tolerances* versus *rest-pose geometry QA tolerances*.

## Source provenance

- Based on uploaded **RIG_SCHEMA_DESIGN_TEAM(1).md**, the approved region decisions and its exact requested fields.
- Previously discussed M1.5–M1.19 character dimensions supplied *illustrative scale anchors*, not validated measurements.
- All coordinates, axes, angular limits, and QA tolerance values in this file were developed as new **working proposals** and have not been independently confirmed against original developer rigs.
