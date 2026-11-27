# M1.19 — Master roster audit

## Executive finding

**Recommendation (~):** Keep all **17** as a concept pool; build **two low-risk contrasting prototypes first**, then validate a **ten-fighter release shortlist plus one boss**. Do not approve all concepts for production yet. The roster offers broad silhouette variety but recurring risks cluster around flights, low profiles, unusual appendage collision, and too many overlapping defensive traits.

## Source-derived constraints (+)

From `GAME_MECHANICS.md` v0.8 (2026-11-17): 1v1 in a fixed 2D fighting plane, 3D rendering; four attacks S1/S2/C1/C2, each standing/crouching/airborne, a universal grab, three special families; health plus separate stun with stun the only combat-state resource (exceptions: flight budget and shared projectile pool); four damage slots Arms/Legs/Torso/Head and no permanently lost moves; attributes 1–10 totaling 18; traits limited to Camouflage, Counter, Flight, Modular weapons, Energy shield; power subtypes from the fixed twelve. Flight cannot create indefinite evasion; shield requires counterplay; camouflage must preserve fair readability. No tactical AI; automatic low-level stabilization is permitted by later design instructions. No explosive projectiles. No new meters or statuses without approval.

`GAME_MECHANICS.md` source-precedence caveat: it states that project-side `COMBAT_UPGRADE.md`, `GAME_SPEC.md`, `DEVPLAN.md`, `BALANCE.md`, and `CONTROLS.md` prevail if inconsistent. Those project-side files were not present for this packet. The following proposals must be reconciled before approval.

## Silhouette audit — cluster separation (qualitative, ~)

| Cluster | Members | Required distinctions | Finding |
|---|---|---|---|
| Heavy ground | Rhino, Scarab, Forge, Titan, Arena | Rhino = forward wedge; Scarab = dome/hexapod; Forge = huge forearms; Titan = extreme height; Arena = four-arm hierarchy | Generally coherent; Rhino/Scarab defense needs visual separation |
| Agile hunters | Panther, Raptor Fang, Mantis, Jackal | Panther upright stealth; Raptor horizontal biped+tail; Mantis folded scythes; Jackal quadruped+tool housings | Coherent; camouflage, speed and cutting roles may overlap |
| Aerial/hover | Falcon, Pterosaur, Manta | Falcon segmented bird wings; Pterosaur thick spars, forward ram, quadrupedal ground stance; Manta flattened fins | Strong identity if side-view/folded-state tests pass; highest regulatory/balance cost |
| Technical/defense | Tower, Widow, Tripod, Monowheel | Tower asymmetrical humanoid; Widow eight high legs; Tripod radial 3-leg hub; Monowheel wheel and manipulators | Distinctive but mechanical proof burden high |
| Flexible body | Viper | Only continuous articulated serpent | Strong novelty; unusually hard collision and occupied-volume modeling |

**No true silhouette validation has been run.** The comparisons above are concept judgments from written designs. Required test: equal-scale front/side, 64px solid silhouettes, folded/guarding/attacking poses, blind identification by independent viewers, and pairwise confusion matrix. Front/side alone may conceal 3D-depth features of Manta, Tripod, and winged designs.

## Proposed first release — 10 playable + boss

The shortlist balances silhouette diversity against implementation risk; it is **not a finalized selection**.

| Priority | Mecha | Why included | Gate before release |
|---|---|---|---|
| 1 | Rhino Bastion | Strong grounded tank baseline; source geometry prototype | Reachability, armor/guard counterplay |
| 2 | Panther Wraith | Contrasting fast/light baseline; source geometry prototype | Camouflage reaction time, fragility |
| 3 | Forge Ape | Distinct arm-heavy brawler; grounded humanoid tools | Subtype-safe close-contact explosive attacks |
| 4 | Modular Jackal | Balanced generalist, exposes weapon versatility | Define finite non-swappable move set |
| 5 | Siege Scarab | Durable defensive hexapod | Low-profile matchup and shield+counter |
| 6 | Tower Duelist | Defensive technical humanoid | Asymmetric mass and separate shield readability |
| 7 | Raptor Fang | Fast nonhumanoid terrestrial predator | Tail swept collision and mobility commitment |
| 8 | Arena Goliath | Four-arm grappler | Self-collision, universal grab fairness |
| 9 | Falcon Raptor | One flight representative in release | Flight-cap compliance and anti-air response |
| 10 | Mantis Reaver | Distinct folded-scythe range controller | Finalize P/A/R + trait, scythe reach/collision |
| Boss | Titan Atlas | Visually legible colossal opponent with explicit rules | Must hit small targets; must be hittable and learnable |

**Alternatives:** Viper Coil could replace Mantis once segment collision is tractable; Manta Skimmer could replace Falcon only after hover/low-hit fairness. The other candidates remain active R&D, not eliminated. A boss is not exempt from control, hitbox, or fair-counterplay principles.

### Why not release all 17?

The largest unknowns are not artwork but mechanical embodiment: an 8-legged elevated body, a 3-leg hub, a single wheel, a serpent, and three radically different flying/hovering bodies increase locomotion and collision complexity. Delaying those reduces risk for initial combat-system tuning. This is a feasibility hypothesis, not a quantified cost estimate.

## Prototype sequence

1. **P0:** Rhino × Panther. Existing G06.2 research refers to Tank and Assassin, but it is a scripted simplified stand-in, not character validation.
2. **P1:** Forge Ape × Modular Jackal; verify strong/weak generalist interaction.
3. **P2:** Scarab × Tower; defenses, guard/grab and counter timing.
4. **P3:** Raptor Fang × Arena Goliath; long appendages and four-arm animations.
5. **P4:** Falcon × Mantis; flight and unusually long arm trajectories.
6. **Boss P5:** Titan Atlas against smallest and tallest released bodies.

## Full gate criteria

- **Identity:** monochrome multi-pose silhouette reads distinctly, including an independently reviewed confusion test.
- **Anatomy:** plausible actuation and force path; no systematic self-intersections in 12 normals, grab, three special families, crouch, guard, jump, landing.
- **Geometry:** all universal moves can function against every size class, with swept contact checks; no low-profile immunity; anatomical hit-slot mapping deterministic.
- **Rules:** no extra buttons/meters, auto-tactical behavior, live weapon swaps, explosive projectiles or indefinite evasion.
- **Matchups:** assess balance with player testing; target roughly 45–55% with tolerances 35–65% **only after equal-skill data** (from mechanics v0.8).
- **Originality:** create original assets and clear names; no derivative use of One Must Fall 2097 material.

## Critical cross-roster design decisions

**D1 — projection.** All dimensions in concept art must be projected onto fight X, vertical Y, rendering-depth Z. Full wing span/foot span must not be silently mapped to X attack reach or pushbox.

**D2 — overlapping capabilities.** Scarab/Tower both Shield+Counter; Falcon/Pterosaur Flight; Panther/Viper/Manta Camouflage. Demand visible and mechanical differentiation. Do not add mechanics just to manufacture distinction.

**D3 — body mass versus stat.** Forge P9/R4, Mantis proposed P7/A7/R4, Titan P10/A2/R6, Rhino P7/A2/R9 must look compatible with offensive structural force and actual armor exposure.

**D4 — no automatic attack from passive anatomy.** Rolling wheels, horn contact, extended blades, resting fins, and moving legs do not cause uncommanded contact damage.

**D5 — provenance.** Proposals in M1.5–M1.18 are not approvals; the first production sheets must lock dimensions, angles, and functional component names before detail modeling.
