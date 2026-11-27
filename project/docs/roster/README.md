# Mecha Link 2100 — M1.19 consolidated design audit

**Date:** 2026-11-23  
**Status:** Conceptual audit; not a production-approved roster or engineering certificate.  
**Scope:** 17 current candidate mechas, about ten planned for first release plus a story boss.

## Contents

- `01_MASTER_AUDIT.md`: roster strategy, differentiation, shortlist and validation gates.
- `02_ROSTER_REFERENCE.md`: the 17 working architectures, anatomies, identity and unresolved mechanics.
- `03_RISK_REGISTER.md`: prioritized system-wide and character-specific problems.
- `04_DECISIONS_AND_ROADMAP.md`: actionable decision log, milestones, gates and near-term sequence.
- `roster_matrix.csv`: machine-readable reference; asterisks flag inherited provisional replacements.
- `ROSTER_SELECTION_OPTIONS.md`: decision sheet for D2 (which ten plus the boss), added 2026-11-24, not part of the design team's packet.
- `PLAYTEST_RHINO_PANTHER_FORGE.md`: paper and rig playtest of three mechas (2026-11-24), reproducible with `robots/playtest_reach.py`.
- `RIG_DESIGN_TEAM_RESPONSE_2026-11-24.md`: the design team's seed rig data for all 17 (proposed, not approved).
- `SOURCE_NOTES.md`: source precedence and what was/was not verified.

## Status conventions

- **Fixed**: explicit in `GAME_MECHANICS.md` v1.0 (or established later user instructions).
- **Inherited**: follows archetype values from v0.8, not individually approved for the redesigned candidate.
- **Proposed**: generated during M1.5–M1.18 conceptual studies, not accepted as final.
- **Tested partially**: a limited existing scripted geometry check, **not** full playability or balance.
- **Open**: still requires a project decision.

**Important:** The original v0.8 source listed **15 archetypes**. This packet audits the evolved **17 current candidates**: it replaces Disc Drone with Manta Skimmer and Air Bomber with Pterosaur Striker; removes the Versatile Elite candidate; and adds Tripod Core, Mantis Reaver, and Monowheel Striker. Therefore 15 − 1 + 3 = 17, with the two substitutions not changing count. The source document itself has **not** been silently rewritten.
