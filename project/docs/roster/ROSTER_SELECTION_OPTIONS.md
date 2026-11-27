# Roster selection: options for decision D2

Draft 2026-11-24, for the project owner. Decision needed: which of the 17 candidates make the roughly ten launch mechas plus the story boss (DEVPLAN "Roster selection", due at M2 planning; checklist D2). Sources: `01_MASTER_AUDIT.md`, `03_RISK_REGISTER.md`, `04_DECISIONS_AND_ROADMAP.md`, and the 2026-11-24 rig stress test (`robots/roster_rigs/`). Nothing here is approved.

## What the evidence says

All 17 fit the rig schema with no special cases, so **no candidate is ruled out by the skeleton**. The risk is in collision, flight and balance, not in the rig. The audit's own caution applies: its silhouette comparisons are concept judgements, and no silhouette test or geometry validation has been run.

| Candidate | Rig joints / appendages | Audit risk | Main open issue | Audit disposition |
|---|---|---|---|---|
| Rhino Bastion | 17 / 1 | High | Forelimbs also walk; reachability | Prototype A |
| Panther Wraith | 20 / 2 | High | Camouflage readability | Prototype A |
| Forge Ape | 18 / 0 | Medium | Explosive subtype legality | Release candidate |
| Modular Jackal | 17 / 1 | Medium | Too versatile; fixed move set | Release candidate |
| Siege Scarab | 27 / 9 | High | Low profile; shield plus counter | Release candidate |
| Tower Duelist | 20 / 1 | High | Centre of mass; shield fairness | Release candidate |
| Raptor Fang | 18 / 1 | High | Tail collision; overlap with Panther | Release candidate |
| Arena Goliath | 24 / 2 | High | Four-arm self-collision; grab fairness | Release candidate |
| Falcon Raptor | 16 / 2 | Very high | Flight limits, anti-air | Release conditional |
| Mantis Reaver | 22 / 2 | High | Attributes and trait only proposed; scythe collision | Release candidate conditional |
| Titan Atlas | 18 / 0 | Very high | Small-opponent reach | Boss candidate |
| Viper Coil | 20 / 3 | Very high | Segment collision, coiling | Later / R&D |
| Manta Skimmer | 11 / 4 | Very high | Hover fairness; inherited values | Later / R&D |
| Pterosaur Striker | 19 / 3 | Very high | Wing-root loading; inherited values | Later / R&D |
| Widow Engineer | 33 / 11 | Very high | Eight-leg collision | Later / R&D |
| Tripod Core | 16 / 5 | Very high | Stability; attributes TBD | Later / R&D |
| Monowheel Striker | 11 / 3 | Very high | Lateral balance; attributes TBD | Later / R&D |

Rig joints include the synthetic root; they are seed data from the design team, so they measure mechanical complexity roughly, not production cost.

## Options

**Option A: the audit shortlist (recommended).** Rhino Bastion, Panther Wraith, Forge Ape, Modular Jackal, Siege Scarab, Tower Duelist, Raptor Fang, Arena Goliath, Falcon Raptor, Mantis Reaver, plus Titan Atlas as boss. Reasoning: one mecha per body type from every cluster (heavy, agile, defensive, aerial), all buildable with the existing rig schema, and the hardest bodies (Widow, Tripod, Monowheel, Viper, Manta, Pterosaur) wait. The only flyer is Falcon, which limits the flight-rule work to one body. Risks: Falcon and Mantis are conditional, and Titan stays unproven until small-opponent reach is tested.

**Option B: A without Falcon.** Nine mechas plus the boss, with Falcon added later once the flight rules (R29, R30) are tested. Lowest risk, but the roster has no flyer at launch and is one short of "about ten".

**Option C: audit alternative.** A with Viper Coil replacing Mantis Reaver. Viper brings the strongest silhouette novelty and removes Mantis' unfinished attributes, but it carries the highest collision risk (coiling, per-segment hit shapes). Only sensible if the segment collision spike passes first.

**Option D: smaller launch of six plus the boss.** Rhino, Panther, Forge, Jackal, Scarab, Raptor Fang plus Titan, with the rest as updates. Fastest to a playable roster and the best fit for the "ten ready by M6" capacity risk in DEVPLAN, but under-delivers on "about ten" and gives career mode few opponents.

| | Mechas at launch | Flyers | Hardest body included | Fits "about ten" |
|---|---|---|---|---|
| A | 10 + boss | 1 (Falcon) | Falcon, Titan | Yes |
| B | 9 + boss | 0 | Titan | Nearly |
| C | 10 + boss | 1 | Viper, Falcon, Titan | Yes |
| D | 6 + boss | 0 | Titan | No |

## Decisions that go with the choice

1. **Mantis Reaver:** accept the proposed 7/7/4, Counter, Cutting and Penetration (audit D04), or hold it. It overlaps Panther and Raptor Fang on P/A.
2. **Tripod Core and Monowheel Striker:** test-only attributes (6/5/7 and 6/8/4, no trait) stay open until they are selected.
3. **Manta Skimmer and Pterosaur Striker:** their inherited values (5/10/3 with Camouflage and Flight, and 8/7/3 with Explosive) need reassessment only if they are selected.
4. **Boss:** Titan Atlas, or another body.
5. **Names:** no candidate name is final. Every selected name needs the same clearance as the title (checklist D1), by a qualified reviewer.

## Suggested next steps if A is chosen

1. Dimensioned prototype sheets for Rhino and Panther (audit M2.1).
2. A geometry validation pass with simultaneous actions and swept contact tests (M2.2).
3. A silhouette confusion test across the ten (M2.3).
4. The `struck part` hit resolver (R03) tested against Rhino and Panther first, since they are the two prototypes.

I recommend **A**, with Falcon and Mantis treated as gated: each stays in only if its flight or attribute test passes, and C is the fallback if Mantis does not.
