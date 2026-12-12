# Mecha Link 2100 — First playable match

## Build setup

Use a flat Earth arena at 1 g and 1 atm. Start each round at mirrored positions and facings with enough distance for either pilot to act before contact. Record the actual spawn distance, arena bounds, and build ID. Hold those settings fixed across pairings. Use the shared control scheme and the current prototype move and rig data. All combat actions come from pilot inputs. Existing stabilization and movement assistance may execute those inputs.

For this build, give each mecha the same **100-point test integrity pool**. Each resolved hit that lands cleanly removes one point per authored impact. A successful guard removes zero. Zero integrity ends the round. A **60-second** timeout awards the round to the mecha with more integrity remaining, with a draw for equal integrity or simultaneous knockout. Reset positions, integrity, projectile charges and recovery timers, and transient combat state each round. These are playtest settings. Winning by clean-hit count favors frequent hits, so use outcomes to read interactions and record how different move types get used. Leave final damage, armor, and exposure for later tuning.

## Pairings and hypotheses

| Pairing | Interaction to observe |
|---|---|
| Rhino Bastion vs. Panther Wraith | Rhino holds space and punishes a committed approach. Panther draws out a response, enters during recovery, and disengages. Look for an opening each pilot can demonstrate from the same starting distance. |
| Rhino Bastion vs. Forge Ape | Rhino keeps Forge outside its preferred range. Forge closes and sustains close-range pressure. Check whether Rhino can reset spacing after defending and whether Forge can close without relying on one repeated move. |
| Panther Wraith vs. Forge Ape | Panther chooses when to engage. Forge anticipates and contests a repeated entry. Check whether Forge can punish a predictable approach and whether Panther can escape after a committed attack. |

## Session

1. Give both pilots a short familiarization period with all three mechas. Check shared inputs and verify that guards, clean hits, and round resets work.
2. Play four rounds per pairing. First keep each pilot on the same mecha and swap sides. Then swap mechas between pilots and play both side assignments again. Keep all starting conditions fixed. This gives 12 scored rounds per session. Rotate pairing order if running multiple sessions.
3. Run Bulwark and Forge drills after the matches. For Bulwark, sample each hitbox and any reproducible mixed-class overlap. Before showing the guard label, ask the defender to predict and attempt the guard. Repeat the case and log the selected hitbox, guard class, result, and visible cue. Use authored order as the current same-frame tie-break. If the same visible cue leads to different guard requirements, revise hitbox placement or timing and repeat the case.
4. For Forge, test C2, cC1, and cC2 against the same defender at close range, intended range, and just outside reach. Log contact and punish opportunities. If two kicks consistently serve the same role, revise one and rerun the drill and affected pairings.
5. Record rig failures with the move or transition, frame, and colliding parts. Tag blend or reaction cases separately from authored poses so rigging can reproduce them. Confirm any suspected runtime collision before accepting the rig.

## Evidence and decisions

For each round, capture the build, pairing, pilot and side assignments, result, replay, the opening that produced the first clean hit, and any repeatable approach, escape, guard, or punish. At the end, ask each pilot to demonstrate one successful pattern per mecha they used and one counter the opponent can reproduce.

Advance to damage and armor tuning once each mecha has a distinct repeatable pattern with a demonstrable counter, Bulwark's guard result is readable in the tested cases, and the Forge kicks have distinct uses or a documented revision. If a check fails, retain its replay and change one relevant variable before rerunning it. A single session can identify reproducible problems. It cannot establish matchup balance.

Design owns role, readability, and move revisions. Dev and QA own the test build, replay capture, and reproduction of technical failures.
