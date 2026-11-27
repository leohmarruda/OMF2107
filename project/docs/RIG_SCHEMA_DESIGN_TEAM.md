# Mecha Link 2100: rig schema, rules and data needed from the robot design team

Draft 2026-11-24, updated the same day after the project owner approved the slot-mapping decisions. For the external robot design team. Companion to `GAME_MECHANICS.md` (section 4 on components).

## 1. What this is

Every mecha needs a **rig**: a skeleton of joints (a tree with one root), plus the four **target regions** that damage uses. We built a draft rig for each of the 17 candidates to test whether one schema can hold all of them. It can: **all 17 fit, with no special cases**. The drafts are placeholders. Every pivot, joint limit, rest pose and proportion was invented to get the test to run, so none of them is a design decision.

The slot-mapping questions we raised are now **decided** (section 3). What we still need from you is the real data per mecha (section 4).

## 2. The rules the schema enforces

- **Four target regions per mecha:** arms, legs, torso, head, each named after the mecha's own anatomy. Each has optional **armour** and **exposure** values (per-mecha tuning, not new rules).
- **Every joint belongs to exactly one region.** No part is left untargetable. The root counts as torso. The assignment is fixed: it does not change with pose, attack or locomotion mode.
- **The struck part decides the region.** A hit on a part damages that part's region. Attack height (low, mid, high) is separate: it governs guarding and other height-dependent interactions but does not choose the damaged region. Example: a low attack on a lowered Mantis Reaver scythe must satisfy the low-attack guard rules and damages arms, not legs. This replaces the earlier "low to legs, mid to torso, high to head and arms" rule.
- **Slot effects** (see `GAME_MECHANICS.md` section 4): degraded arms weaken punches; degraded legs slow ordinary player-controlled ground-plane movement; degraded torso takes more damage; degraded head lengthens the mecha's own stun. No move is ever removed.
- **Non-humanoid parts** (tails, wings, extra limbs, wheels, shells, thrusters, chains) are **appendages**: named chains of joints attached to the skeleton, each in a fixed region.
- Joint rotation limits can be about the x, y or z axis (the snake and the Tripod's core need yaw, the wheel rolls).

## 3. Decisions already taken (approved 2026-11-24)

Principle: physical anatomy decides which region is hit; the region's established penalty decides what happens as it degrades. One part may serve several physical functions without belonging to several regions.

- **Pterosaur Striker:** each wing-forelimb is wholly in arms, ground-contact parts included. Arms damage adds no flight penalty, so walking and powered flight stay available.
- **Arena Goliath:** all four arms, upper and lower, are one arms region.
- **Widow Engineer:** all eight legs are one legs region. Vulnerability is expressed by armour and exposure, with no per-leg meter and no division of damage by leg count.
- **Raptor Fang:** the whole tail is in legs. Tail hits feed legs and bring the usual movement penalty, with no tail-specific penalty.
- **Non-walking mechas (Manta Skimmer, Monowheel Striker, Viper Coil):** the legs effect means slower ordinary ground-plane movement however the mecha moves (walking, hovering, rolling, slithering). Jumping, powered flight, scripted attack displacement and knockback are unchanged.
- **Viper Coil:** a fixed, non-overlapping partition: front fang assembly is arms, rear tail and locomotion chain is legs, middle structural segments are torso, sensor head is head. Joints are never reassigned while coiling. We need the exact segment boundaries from you.
- **Limbs sharing a region** (four arms, eight legs) may keep separate collision shapes.

**Not approved yet:** the placeholder skeletons, pivots, joint angles and ranges, rest poses, dimensions, flight feasibility, armour and exposure values, collision edge cases (including Viper coiling) and balance. These need the data below.

## 4. What we need per mecha

For each of the 17 (or at least the ten plus a boss that survive the roster cut):
1. **The four regions:** the named part for each, with its armour and exposure, and every joint assigned to exactly one.
2. **Skeleton and proportions:** joint list, rest-pose joint positions, overall height and width, in metres.
3. **Joint limits:** rotation range per joint, and the axis if it is not the side-view one. Fold ranges for the Mantis scythes and Falcon wings in particular.
4. **Appendage list** with type and whether it is gameplay or cosmetic.
5. **Symmetry notes:** which parts are not mirrored (Tower Duelist's plate, Tripod's three-fold layout).

Draft region names used in our test rigs (placeholders; Raptor Fang's tail is now in legs):

| Mecha | Arms | Legs | Torso | Head |
|---|---|---|---|---|
| Rhino Bastion | forelimbs | hind legs | armored hull | horned head |
| Panther Wraith | blade arms | digitigrade legs | stealth chassis | sensor head |
| Falcon Raptor | wing assembly | talon legs | keel and chest | beaked head |
| Siege Scarab | foreclaws (front legs) | walking legs | domed shell | horned head |
| Forge Ape | giant forearms | short legs | industrial chassis | cockpit head |
| Manta Skimmer | fin blades | hover thrusters | protected core | sensor nose |
| Titan Atlas | strong arms | pillar legs | structural torso | head |
| Modular Jackal | forelimbs | hind legs | body and weapon housings | sensor head |
| Viper Coil | fang assembly | tail coils | mid coils | armored head |
| Tower Duelist | strike arm and guard arm | legs | armored half | head |
| Raptor Fang | clawed forelimbs | hind legs and tail | body | jawed head |
| Pterosaur Striker | wing-forelimbs | hind legs | body | ram head |
| Widow Engineer | weapon palps | eight legs | core and abdomen | sensor head |
| Arena Goliath | four arms | heavy legs | gladiator torso | head |
| Tripod Core | tool arms | radial legs | base hub | rotating core |
| Mantis Reaver | scythe arms | legs | narrow thorax | head |
| Monowheel Striker | strike arms | drive wheel | suspended body | sensor head |

## 5. Two small notes

- **Forelimbs that also walk** (Rhino Bastion, Modular Jackal, Pterosaur Striker) are in arms. Because the arms effect is only "weaker punches", a damaged forelimb never stops the mecha from standing or walking.
- **Scale.** Heights run from 1.9 (Modular Jackal) to 7.2 (Titan Atlas). The schema works at every size, but the checking tolerances will scale with size, so accurate dimensions matter.

## 6. Where the drafts are

The test rigs are in `project/robots/roster_rigs/` (one file per mecha) and the schema in `project/robots/rig.schema.json`. You do not need them to supply the data in section 4. Status and decisions are tracked in `DEVPLAN.md` tasks R16, R27 and R03.
