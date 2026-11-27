# M1.19 — Decisions, validation plan and roadmap

## What is decided versus what is not

### Fixed by game mechanics v0.8

2D fight plane and 3D render; universal 4 buttons and three stances; three special command families; four universal component slots; 18 attribute points; five trait categories; twelve power subtypes; no extra combat resource meter; no passive immunity; no live module swapping. Exact per-mecha attack numbers and lineup remain open.

### Current working architectural recommendations (not formal approvals)

The 17 preferred architectures are recorded in `02_ROSTER_REFERENCE.md`. They are conceptual choices from M1.5–M1.18. The source roster v0.8 contains 15 original archetypes; do not misrepresent these newly expanded 17 as source-fixed.

### Outstanding decisions — ordered

| ID | Decision | Recommended working answer | Evidence needed |
|---|---|---|---|
| D01 | Which 10 + boss? | Provisional ten and Titan boss from master audit | Technical prototype costs and silhouette user study |
| D02 | Tripod attributes | Trial 6/5/7 (sum 18); no trait commitment | Stability and role differentiation |
| D03 | Monowheel attributes | Trial 6/8/4 (sum 18); no trait commitment | Lateral support and acceleration tests |
| D04 | Mantis attributes/trait | Trial 7/7/4, Counter, Cutting/Penetration | Rig and range tests, comparison to Panther/Raptor |
| D05 | Manta inherited abilities | Consider dropping Camouflage before committing to Flight+Camouflage | Hover fairness and mechanical identity |
| D06 | Pterosaur inherited kit | Keep only compliant local Explosive effects; consider simpler subtype selection | Full move spec and rule verification |
| D07 | Aerial special rules | Apply shared flight-height, two-second vertical thrust envelope and low hover constraints | Fight-plane motion and target accessibility tests |
| D08 | Damage-zone precedence | Define deterministic assignment by accepted combat rules, not first rectangle visited | Slot specification + cross-model replay |
| D09 | Boss fairness | Titan must have explicit, learnable recovery and all size-matchup contacts | Small-target vs Titan tests; player trials |
| D10 | Name clearance | No current names final | Trademark and similarity checks by qualified reviewer |

## Near-term roadmap

### M1.19 — This consolidation (completed as documentation)

- Current candidate pool normalized at 17.
- Differentiation and functional risks inventoried.
- Release shortlist drafted, not approved.
- Open decisions and verification gates identified.

### M2.0 — Review the shortlist (decision milestone)

- Confirm whether the proposed 10 + Titan boss is acceptable.
- Confirm exact dimensions and 2D X/Y projections for Rhino and Panther.
- Freeze the two initial prototypes only, without committing the remaining production roster.

### M2.1 — Dimensioned prototype sheets

- Rhino and Panther front/side/top orthographic views at same scale.
- Center of mass hypotheses and primary contact geometry.
- Component slot boundaries and weapon origins.
- Complete 12 normals + grab + 3 special families with clear expected trajectories.
- Attacks must be useful against contrasting body heights.

### M2.2 — Geometry validation (G06.3 candidate)

- Replace toy isolated contacts with simultaneous actions, block vs hit, grab reach, startup/recovery punishment.
- Crouched/airborne full move set; wall and MUD interactions.
- Swept tests for rapid moving appendages and thin shapes.
- Keep any new numerical results separate from previous G06.2 logs.

### M2.3 — Art and rig proof

- Equal-scale black-silhouette and 3D side-view sheets; blinded recognition test.
- Simple articulated whitebox with limits and actuator collision envelopes.
- Controlled weight/force-path sanity review for high-risk structures.

### M2.4 — Small closed playtest

- Apply classic and career slot consequences, fight camera readability and anti-air tests.
- Collect matchup and damage data; do not claim balance based on attributes alone.
- Repair non-interactive or unreadable interactions before expanding roster.

### M2.5 — Production go/no-go

- Add Forge, Jackal, Scarab, Tower, Raptor Fang, Arena, Falcon, Mantis iteratively.
- Hold Titan boss until small-character and guard/mobility answers are demonstrated.
- Keep Manta, Viper, Pterosaur, Widow, Tripod and Monowheel as active R&D.

## Acceptance checklist for each character

- [ ] Original black silhouette distinguishable in idle, guard, attack, and crouch poses
- [ ] Matching front/side/top anatomy at a documented scale
- [ ] Plausible force path, support and actuator location
- [ ] No unavoidable part self-intersection
- [ ] All 12 normals, grab, 3 special families and guard are specified
- [ ] Every move has startup/active/recovery, range, guard class and collision representation
- [ ] All four component slots have consistent localized hit regions and visible damage states
- [ ] Large vs small, low vs tall, grounded vs airborne contacts checked
- [ ] No extra gameplay meter, player input, autonomous tactics or prohibited projectile
- [ ] High-risk item has a reproducible test and reviewer decision
- [ ] Name and design originality provenance recorded
- [ ] Character approved or explicitly held

## Decision log status

This packet records recommendations only. No design owner or outside reviewer has formally signed off. The ZIP is a project planning deliverable, not proof of simulation, balance or legal clearance.
