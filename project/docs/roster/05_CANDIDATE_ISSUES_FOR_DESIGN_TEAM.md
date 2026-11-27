# Roster candidates: open issues for the design team

Draft 2026-11-26. Purpose: for each of the 17 candidates, the problems found in the roster audit, what the project recommends, and the question the design team needs to answer so the roster can be chosen (about ten launch mechas plus the boss). Nothing here is approved. Sources are the files in `roster/` (`01_MASTER_AUDIT.md`, `02_ROSTER_REFERENCE.md`, `03_RISK_REGISTER.md`, `04_DECISIONS_AND_ROADMAP.md`, `ROSTER_SELECTION_OPTIONS.md`, `PLAYTEST_RHINO_PANTHER_FORGE.md`, `RIG_DESIGN_TEAM_RESPONSE_2026-11-24.md`), `GAME_MECHANICS.md` and `REBRAND_CHECKLIST.md`.

Rig figures were checked on 2026-11-26 against the draft rig files in `robots/roster_rigs/` (rest-pose joint pivots, plus a sampled sweep of joint limits for Titan Atlas). Pivots are joint centres and the rigs have no mesh, so every height here is a lower bound on the body, not the top of the model. Items still marked **(inferred)** have not been checked.

## How to answer

Please reply per candidate with one of **keep**, **rework** (say what changes) or **cut from launch**, and answer the question listed. The project's recommendation is a starting point, not a decision.

## Decisions already made that affect the roster

- **Stun is the only combat-state resource, with two exceptions** (decided 2026-11-26): a flight budget (2 s cumulative) and a shared projectile pool (6 charges, 1 s recovery each), both shown on the HUD. Heat, overclock, rage and desperation stay rejected.
- **Four attack buttons, universal grab (S1 + C1), attributes Power, Agility, Resistance (1 to 10, 18 points in total), five traits** (Camouflage, Counter, Flight, Modular weapons, Energy shield), **twelve power subtypes**, four components (Arms, Legs, Torso, Head).
- **Banned:** energy beams, grenades, warheads, explosive projectiles and impact, proximity or command detonation. Secondary explosions from damage are allowed.
- No tactical AI, and no new meters or statuses without approval.

## Summary table

| # | Candidate | Role | Trait | P/A/R | Recommendation | Main blocker |
|---|---|---|---|---|---|---|
| 1 | Rhino Bastion | Tank | Shield | 7/2/9 | Keep | Forelimbs reach only low |
| 2 | Panther Wraith | Stealth | Camouflage | 8/8/2 | Keep | Name clash ("Panthera") |
| 3 | Falcon Raptor | Flyer | Flight | 5/9/4 | Conditional | Flight height reference; "Energy" |
| 4 | Siege Scarab | Hexapod | Shield + Counter | 4/4/10 | Keep if rig tests pass | Trait overload; 27 joints |
| 5 | Forge Ape | Brawler | None | 9/5/4 | Keep only if Explosive is redefined | Head unreachable; Explosive banned |
| 6 | Manta Skimmer | Hover | Camouflage + Flight | 5/10/3* | Cut from launch | Two costly traits; low-hit access |
| 7 | Titan Atlas | Boss | None | 10/2/6 | Boss, hold | Cannot hit low targets |
| 8 | Modular Jackal | Quadruped | Modular weapons | 6/6/6 | Keep | Weapon list; emitter may be a beam |
| 9 | Viper Coil | Serpent | Camouflage | 7/7/4 | R&D, swap-in for Mantis | Chain collision; depth bending |
| 10 | Tower Duelist | Guardian | Shield + Counter | 3/6/9 | Keep if readability passes | Overlaps Scarab |
| 11 | Raptor Fang | Pursuit biped | Counter | 7/9/2 | Keep | Tail collision; name clash |
| 12 | Pterosaur Striker | Wing quadruped | Flight | 8/7/3* | Rework kit or cut | Explosive and Energy legality |
| 13 | Widow Engineer | Arachnid | Modular weapons | 5/7/6 | Cut from launch | Highest rig cost |
| 14 | Arena Goliath | Four-arm | Counter | 9/3/6 | Keep with clearance tests | Four-arm self-interference |
| 15 | Tripod Core | Radial tripod | To be set | 6/5/7 (trial) | Cut from launch | Gait and balance |
| 16 | Mantis Reaver | Mantis biped | Counter (proposed) | 7/7/4 (proposed) | Conditional | Unapproved; duplicates Viper stats |
| 17 | Monowheel Striker | Ringfighter | To be set | 6/8/4 (trial) | Cut from launch | Lateral balance |

\* Values inherited from an earlier design (Manta from Disc Drone, Pterosaur from Air Bomber) and still to be reassessed.

## Per candidate

### 1. Rhino Bastion (tank, Shield, 7/2/9)
- Forelimbs reach only low targets in the playtest; the ram is the only upper-body attack.
- "Shield" and "Energy shield" are used for the same thing in different documents.
- Name not cleared.
- **Recommendation:** keep (first playtest prototype).
- **Question:** Are the forelimb attacks low-class only, and how does the shield break?

### 2. Panther Wraith (stealth, Camouflage, 8/8/2)
- Camouflage needs a visible cue and a minimum reaction window.
- Very fragile (Resistance 2).
- Covers every height in the playtest.
- "Panthera" name clash.
- **Recommendation:** keep; the name is a blocker.
- **Question:** What is the camouflage cue and the minimum time a player has to react to it?

### 3. Falcon Raptor (flyer, Flight, 5/9/4)
- Flight budget and ceiling were proposals; the budget is now decided (2 s), the ceiling is not.
- The 5.5 m figure is the Z span, not reach.
- Needs anti-air answers.
- Lists "Energy", which sits against the banned beams.
- **Recommendation:** conditional.
- **Question:** From which point is flight height measured, and what is the ceiling?

### 4. Siege Scarab (hexapod, Shield + Counter, 4/4/10)
- Shield plus Counter on one body is a trait overload.
- 27 joints and 9 appendages, so a high rig cost.
- Stated height 2.2 m against a top pivot (sensor head) at 1.65 m. **Confirmed**, gap 0.55 m.
- **Recommendation:** keep if the rig tests (R06) pass.
- **Question:** What does Counter cost when the shield is already up?

### 5. Forge Ape (brawler, no trait, 9/5/4)
- The Explosive effect conflicts with the explosive ban.
- The head band (2.88 to 3.58 m, from a head pivot at 3.23 m) cannot be reached by the Rhino (ram tip, max 2.37 m) or the Panther (blade tip, max 2.09 m) in the height-only playtest script. **Confirmed.** Those two figures are maximum tip heights, not standing reach, and the check ignores jumping.
- Arms cannot reach legs.
- **Recommendation:** keep only if Explosive is redefined.
- **Question:** Is Explosive a contact effect with no projectile and no area blast?

### 6. Manta Skimmer (hover, Camouflage + Flight, 5/10/3*)
- Two costly traits on one body.
- Low-hit access while hovering is a critical open problem.
- Stats inherited from Disc Drone.
- **Recommendation:** cut from launch; if kept, drop Camouflage first.
- **Question:** Which trait survives, and what is the rule for hitting a low hover?

### 7. Titan Atlas (boss, no trait, 10/2/6)
- Cannot strike low targets.
- **Confirmed and worse than stated:** the shoulder-to-wrist chain is 2.90 m (segments 1.85 + 1.07). The wrist rests at 3.24 m and stays at or above about 3.13 m across the whole joint-limit range (sampled, approximate). No arm pose brings the wrist to 1.5 m or lower, so the arms cannot reach a low target at all.
- Name not cleared.
- **Recommendation:** boss, held until the small-character answers are in.
- **Question:** What anti-low attack exists, and how does the boss recover from it?

### 8. Modular Jackal (quadruped, Modular weapons, 6/6/6)
- Needs a finite, fixed move list; live weapon swapping and unreadable weapons are risks.
- The dorsal emitter might count as a beam.
- **Recommendation:** keep.
- **Question:** Which weapons are fixed, and is the emitter a beam?

### 9. Viper Coil (serpent, Camouflage, 7/7/4)
- Segment collision and coiling are unsolved.
- Segments bend in depth (XZ), not in the fight plane.
- Progressive corrosion is not approved.
- **Recommendation:** research and development; a swap-in for Mantis.
- **Question:** Can the articulation stay side-on?

### 10. Tower Duelist (guardian, Shield + Counter, 3/6/9)
- Centre of mass needs checking.
- The shield plate maps to Arms; unclear if it should be Torso armour.
- Overlaps Siege Scarab.
- **Recommendation:** keep if shield readability passes.
- **Question:** Is the shield an Arms slot or Torso armour?

### 11. Raptor Fang (pursuit biped, Counter, 7/9/2)
- The tail counts as Legs and needs swept collision.
- Stated height 2.5 m against a top pivot (head) at 1.78 m. **Confirmed**, gap 0.72 m.
- Role overlaps Panther; the name clashes with Falcon Raptor.
- **Recommendation:** keep.
- **Question:** Are the tail strike frames defined?

### 12. Pterosaur Striker (wing quadruped, Flight, 8/7/3*)
- The Explosive effect conflicts with the ban.
- Energy and Thermal kit inherited from Air Bomber.
- On the ground the wing counts as Arms.
- **Recommendation:** rework the kit or cut.
- **Question:** Which Explosive effects remain legal?

### 13. Widow Engineer (arachnid, Modular weapons, 5/7/6)
- Highest rig cost: 33 joints and 11 appendages.
- All eight legs share one Legs slot.
- Passive leg barrier.
- Stated height 3.0 m against a top pivot (sensor head) at 2.25 m. **Confirmed**, gap 0.75 m.
- **Recommendation:** cut from launch.
- **Question:** Does one leg hit degrade all eight?

### 14. Arena Goliath (four-arm, Counter, 9/3/6)
- Four arms can interfere with each other.
- All four arms share one slot.
- Grab fairness against giants.
- **Recommendation:** keep with clearance tests.
- **Question:** Can the grab reach a 7.2 m Titan?

### 15. Tripod Core (radial tripod, trait to be set, trial 6/5/7 with Counter)
- Two-leg support is unstable.
- The core yaws continuously and needs routing or a stop.
- Height 3.6 m stated against a core pivot at 2.66 m (**confirmed**, gap 0.94 m).
- Feet span: the foot pivots sit on a circle of radius 1.52 m, so the diameter is 3.04 m, against 3.2 m stated. The largest distance between two feet is only 2.64 m (extents 2.64 m by 2.28 m). The design team should say which measure "3.2 m" means.
- **Recommendation:** cut from launch.
- **Question:** What proof exists that the gait works?

### 16. Mantis Reaver (mantis biped, Counter proposed, 7/7/4 proposed)
- Not approved.
- 7/7/4 is identical to Viper Coil.
- "2.0 arm reach" (from `roster_matrix.csv`) is not one number in the rig. The rest scythe tip is 1.39 m from the root; the straight line from shoulder to tip is 1.73 m; the segments add up to 2.12 m; the furthest forward the tip goes within the joint limits is 1.56 m. The team should say which of these "reach" means.
- Self-collision risk.
- **Recommendation:** conditional; the fallback is Viper Coil.
- **Question:** Do you accept 7/7/4 and Counter, or change them?

### 17. Monowheel Striker (ringfighter, trait to be set, trial 6/8/4)
- Lateral balance is critical.
- Stated height 3.2 m against a top pivot (sensor head) at 2.37 m, gap 0.83 m (**confirmed**).
- The wheel axle is a child of the torso, not the root, so the earlier "hub at root" note was wrong. What is true: the torso can only yaw and has no vertical degree of freedom, so there is no suspension. The body cannot move relative to the wheel.
- Continuous rotation without a stop.
- Rolling must not hurt passively.
- **Recommendation:** cut from launch.
- **Question:** What holds the chassis laterally?

## Issues across the roster

1. **Little move data.** Only Rhino Bastion, Panther Wraith and Forge Ape have draft per-move data (project proposals, see `06_THREE_MECHA_DATA_PACKAGE.md`). The other 14 have none, so none can pass the balance gate yet. Armour and exposure are null for all 17.
2. **Explosive and Energy.** Forge Ape and Pterosaur use Explosive; Falcon, Jackal and Pterosaur use Energy. Both are unresolved against the banned list. **Please define what is allowed.**
3. **Trait load.** Counter is on 5 candidates, Shield on 3, Flight on 3, Camouflage on 3. Flight and Camouflage are the costliest to make fair.
4. **Power subtypes.** Impact, Concussive, Electric and Cutting each appear on 4 candidates, so the roster may feel samey.
5. **Inherited stats.** 14 of 17 candidates match rows in `GAME_MECHANICS.md`, but only Manta and Pterosaur are marked as inherited. Please confirm the other values are deliberate.
6. **Flight and projectile pools** (2 s flight, 6 charges) are decided, but the projectile owner is unassigned **(inferred)**. Which candidates fire projectiles?
7. **One axis per joint.** Confirmed: every joint in the schema has a single axis, so hips and shoulders swing in one plane only and strike reach may be understated. (In the 9 rigs checked the hips and shoulders use axis z in the rig file, which the design team's response calls X; the two are related by the frame conversion.)
8. **Heights.** Confirmed: stated height exceeds the top joint pivot by 0.55 to 0.94 m on Scarab, Raptor Fang, Widow, Tripod and Monowheel. Pivots are joint centres, so some gap is expected, but the sizes differ widely. Which number is right, and is height measured to the top of the model or to the top joint?
9. **Art cost.** There are no estimates, only rig counts. Roster size depends on them.
10. **Names.** None is cleared. Panther, Titan and Raptor are the biggest risks, and Falcon Raptor and Raptor Fang clash with each other. No derivation logs exist yet.
11. **Stale source.** The master audit cites `GAME_MECHANICS.md` v0.8; the current version is v0.9. One line in `GAME_MECHANICS.md` still says 15 candidates.

## What the project needs back

1. Keep, rework or cut for each of the 17.
2. Answers to the per-candidate questions, starting with the keepers.
3. A ruling on Explosive and Energy.
4. Which three to four mechas are written first (suggested: Rhino, Panther, Forge, the playtest set).
5. Definitions of "height", "feet span" and "arm reach", so the figures in the rigs and in the response can be compared.

Not yet covered: per-move frame data (startup, active, recovery) does not exist for any new candidate. The reach checks are height-only and use joint pivots, not meshes.
