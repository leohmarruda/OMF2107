# Mecha Link 2100: scope and rulesets (R01)

Note of 2026-11-24. Summary of what is in scope, which ruleset each mode uses and what is shared. `DEVPLAN.md` wins where it differs; this note exists so the answer fits on one page. It replaces the "Reimagined scope and ruleset note" first planned in M0 (the Reimagined pitch is archived; its rules still in force are in `GAME_SPEC.md` and `DEVPLAN.md`).

## Scope in one paragraph

Mecha Link 2100 is an independent single-player 3D fighting game with a career layer, inspired by One Must Fall 2097 and not a sequel, remake or fan project. Title, setting, cast, mechas, art, sound and text are original; OpenOMF is the development scaffold. Release roster: about ten mechas plus a story boss, chosen from 17 candidates. Fights are one against one on a side-on plane; stun is the only combat-state resource, with a flight budget and a shared projectile pool as the only exceptions. No heat, overclock, rage, desperation, comeback or super meter, and none is planned.

## Modes and rulesets

Every mode shares the **move definitions**. A named ruleset decides which systems are on and their numbers, and the pre-match screen always shows it.

| Mode | Ruleset | What it adds or removes |
|---|---|---|
| Story | `classic` | Nothing added. No economy, upgrades or component damage. Own fail-forward: a loss changes the route or ends in a game-over ending. |
| Arcade | `classic` plus disclosed tune-ups | Stacking tune-up multipliers (HP, damage dealt, walk speed) shown before each fight, as disclosed pre-match conditions. No component damage, no economy. |
| Tournament | `career` | `classic` plus component damage that carries between rounds and matches until repaired, a repair and preparation economy, upgrades, rivals and sponsors. Insolvency is game over. |
| Training | selectable | Support tool, not a ruleset of its own. |
| Local Versus | not planned yet | Listed under later decisions. |

`classic` is the base: health, stun, rounds, timers and hazards, seeded from OpenOMF measurements. Every difference from that baseline is a recorded decision, not a goal to match.

## Shared by every ruleset

- Four attack buttons (S1, S2, C1, C2) and a universal grab (S1 + C1) with an escape window.
- Three special-command families, five special traits (none has its own button) and twelve power subtypes.
- Attributes Power, Agility, Resistance, 1 to 10, 18 points per mecha.
- Destruction finishers only in the last round and only when the finisher is in good condition (threshold to be tuned).

## Only in `career`

- Four **components** (arms, legs, torso, head), named after each mecha's anatomy, three states each (Operational, Damaged, Critical). Every joint of a mecha's rig belongs to exactly one component, and a hit damages the component of the part it strikes. Attack height (low, mid, high) governs guarding only.
- Effects are numeric and shown in the HUD: weaker punches (arms), slower ground-plane movement in any locomotion mode with jumping unchanged (legs), more damage taken (torso), longer own stun (head). No move is ever removed.
- Pre-match scouting of the opponent's components.

## Feature tiers (detail and numbers in `DEVPLAN.md`)

| Tier | What | Lands in |
|---|---|---|
| Foundation | Fixed mecha signatures, physics-fidelity baseline | M2 |
| Core 1 | Component damage, repair and insurance economy, fail-forward in Tournament, damage visuals, minimal sponsor support | M3 |
| Core 2 | Personality AI with bounded adaptation, rivals that remember, full sponsors, contract conditions, circuit rankings | M6 |
| Adopted | Struck-part targeting, scouting, condition-gated finishers, one personality profile per opponent | M3 to M4 |
| Selective | Broadcast and public reputation, spectator hype | After the M3 playtest |
| Deferred | Hybrid tournament simulation, three-axis relationships, new arena engineering, illicit technology items, modular parts beyond upgrades | Post-release or never |
| Rejected | Heat and overclock, jury-rigged repair, emergency power rerouting, learned Shadow AI, desperation window, transformation, neural stress penalties, persistent injury roster | Not planned |

## Open points

- `GAME_SPEC.md` (lines 24 to 25 and 354) says `classic` changes only through documented tuning decisions, while `ARCADE_MODE.md` stacks tune-ups. The plan treats tune-ups as disclosed pre-match conditions of `classic`; the spec should say the same once confirmed.
- The finisher "good condition" threshold is proposed, to be tuned.
- Whether Training can run `career` rules, and whether Local Versus is wanted, are later decisions.
