# M1.19 — Risk register

**Severity:** qualitative priority, not measured failure probability. All mitigations require explicit testing; no item is closed.

| ID | Priority | Scope | Failure mode | Required check |
|---|---|---|---|---|
| R01 | Critical | All | Low/extreme-height and wing/fin/limb span create unreachable targets or unexpected hitboxes | Detailed pose-to-pose geometry matrix, swept segment checks, anti-air/low-target coverage |
| R02 | Critical | Falcon/Pterosaur/Manta | Indefinite safe aerial or hover positions | Apply vertical-thrust envelope, MUD and low-hit reachability in both arenas |
| R03 | Critical | Viper | Coiling compresses pushbox; sweeping tail tunnels | Per-segment representation with deterministic slot assignment; continuous swept tests |
| R04 | Critical | Monowheel | One wheel has lateral balance problem; attacks destabilize chassis | Side-load model plus roll/fall/recovery/traction and component slot tests |
| R05 | High | Tripod | Lifting a foot can leave a two-point support line | Gait design and center-of-mass support feasibility, supplemental stabilization |
| R06 | High | Scarab/Tower/Rhino | Shield+Counter or armor creates non-interactive matches | Player-driven commitment, guard-break/grab/side vulnerability tests |
| R07 | High | Panther/Viper/Manta | Unreactable move startup | Measure visibility/readability at fight camera; defined visual cue windows |
| R08 | High | Mantis/Arena | Long scythes and four-arm layers intersect torso/each other | Dimensioned rig clearance tests across full moveset |
| R09 | High | Titan | Can fail to strike crouched/low opponents | Prove reachable anti-low attacks, recovery and consistent hurtboxes |
| R10 | High | Widow | Eight long legs fragile or confer unfair passive barriers | Articulated support/load checks; non-damaging passive contact policy |
| R11 | High | All | Hit region interpreted as damage slot wrongly; overlapping segments ambiguous | Define precedence independent of collision sampling order |
| R12 | High | Pterosaur/Forge | Accidental explosive projectile or unapproved DoT | Only compliant contact effects; formal move-level review |
| R13 | Medium | Jackal/Widow | Live module swaps sneak in; too many weapons are unreadable | Fixed move list and clear animation origins; no extra controls |
| R14 | Medium | Raptor/Viper | Passive tail hits or unrealistic range | Explicitly active only in specified frames; swept contact and recoveries |
| R15 | Medium | All | Working names or concepts accidentally resemble protected game assets | Original art provenance, independent name clearance prior to release |
| R16 | Medium | All | Detailed artwork starts before anatomy and game controls are validated | Stage-gated whitebox prototypes and silhouette approval |

## Review rules

1. A high-risk design remains viable as a concept; risk is not automatic exclusion.
2. Close risk only with a dated test artifact, named reviewer, and concrete acceptance criterion.
3. Do not confuse absence of a known failure with a successful test.
4. Existing G06.2 is partial evidence only for simplified Assassin/Tank/Colossus geometry and a few behaviors.
