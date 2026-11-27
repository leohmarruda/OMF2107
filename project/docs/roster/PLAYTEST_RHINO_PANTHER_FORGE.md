# Paper and rig playtest: Rhino Bastion, Panther Wraith, Forge Ape

2026-11-24. First of the audit's prototype pairs (P0, Rhino and Panther) plus Forge Ape from P1. This is a **paper and rig playtest**, not a fight simulation and not a balance result. It uses the design team's seed rigs (proposed, not approved), the region resolver (R03 spike) and the numbers in the docs. Reproduce the tables with `python robots/playtest_reach.py` (add `--pairwise` for a contact check at fixed gaps, which is a weak screen, see the end).

## What the docs give for the three

| | Rhino Bastion | Panther Wraith | Forge Ape |
|---|---|---|---|
| P/A/R (sum 18) | 7/2/9 | 8/8/2 | 9/5/4 |
| Trait | Shield (guide says "Energy Shield") | Camouflage | none |
| Subtypes | Impact, Concussive | Cutting, Penetration | Thermal, Explosive |
| Height (m) | 2.4 (5.0 long) | 2.7 | 3.4 |
| Role | Hard to displace, slow to reposition | Fast infiltration, precision, feints | Close heavy striker |
| Striking parts in the rig | Ram (head), two forelimbs (arms) | Two retractable wrist blades, kicks | Two giant forearms, kicks |

Attributes contrast cleanly: Rhino is a tank (agility 2, resistance 9), Panther a glass runner (resistance 2), Forge a heavy hitter (power 9).

## Not specified anywhere (blocks a real playtest)

- Per-move data for all three: which limb throws S1, S2, C1 and C2, reach, startup, active, recovery, and the low, mid or high guard class. The roster sheets only identify the four standing normals' functions.
- Grab specifics, special-move content, walk and jump speed, health and stun. `BALANCE.md` gives OpenOMF formulas, not baseline numbers, and the attribute-to-number mapping (R25) is untested.
- Rhino's trait name (Shield or Energy Shield) and Forge Ape's Explosive subtype legality against the projectile ban.

## Rig results: strike envelopes

Tip height and forward reach over sampled poses inside the proposed joint limits, one chain at a time (metres).

| Mecha | Chain | Tip height | Forward from root |
|---|---|---|---|
| Rhino Bastion | forelimbs | -0.03 to 0.73 | 2.25 |
| Rhino Bastion | ram | 1.33 to 2.37 | 2.99 |
| Panther Wraith | blade arms | 0.92 to 2.09 | 1.05 |
| Panther Wraith | kick | -0.05 to 0.68 | 0.90 |
| Forge Ape | arms | 1.49 to 2.60 | 0.97 |
| Forge Ape | kick | -0.07 to 0.86 | 1.12 |

Target region height bands (joint pivots, padded 0.35 m): Rhino head 1.43 to 2.39, torso 0.90 to 2.08, arms and legs 0.00 to 1.02. Panther head 2.21 to 2.91, torso 0.97 to 2.62. Forge head 2.88 to 3.58, torso 1.32 to 3.21, arms 1.18 to 2.32, legs 0.00 to 1.20.

## Findings

1. **Forge Ape's head is out of reach for both others while standing.** Rhino's highest strike is 2.37 m (the ram) and Panther's is 2.09 m, against a head band starting at 2.88 m. Rhino and Panther can only reach it by jumping, which the rig does not model. This is the audit's "no low-profile immunity" gate in the opposite direction, a tall-target immunity (the same family as the Titan Atlas risk, R09).
2. **Rhino's forelimbs only ever hit low.** Their tips stay between the floor and 0.73 m, so against Panther and Forge they touch legs (and Panther's arms at the lowest end), never the torso or head. All of Rhino's upper-body offence has to come from the ram. A real moveset would give the forelimbs low-guard-class attacks only.
3. **Forge Ape's arms cannot go low.** Their tips start at 1.49 m, so low targets (legs) are reached only by the kick, and Forge's arms hit Panther's torso, head and arms but not its legs.
4. **Panther is the only one that covers every region of every opponent by height** (blade arms 0.92 to 2.09 m plus kicks), except Forge's head. That is the fast, flexible role the design asks for, but it also means no opponent can punish Panther by hiding a region.
5. **Reach from the root is not comparable across bodies.** Rhino's 2.25 and 2.99 m include its 5 m body, and its root is near the centre; Panther's and Forge's reach is measured from a narrow body. Reach beyond each body's front, and where a lunge or step takes the attacker, needs the move data above.

## Guard and damage implications (design, not yet tested)

- Attack height, not the struck region, decides guarding. Rhino's forelimb attacks should be low-class and the ram high-class, so Rhino's offence is easy to read and to guard; Forge's arm attacks are mid or high.
- The struck part decides the region. A low strike on Rhino's forelimb (arms) damages arms, not legs, so Rhino's arms slot will be hit by low attacks often; its armour and exposure values need to account for that.

## What would make this a real playtest

1. Per-move sheets for the three (the audit's M2.1: 12 normals, grab and three special families each).
2. Walk, jump and health numbers, which need the R25 attribute mapping.
3. The pairwise contact check with real step and lunge distances. The `--pairwise` mode only tests tips at fixed gaps from a rest pose and found almost no contact, because it has no lunge; do not read it as unreachability.
4. A jump and airborne model, since Findings 1 and 4 depend on it.
