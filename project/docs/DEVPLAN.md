# Development plan: an original 3D robot fighter with a career layer, two looks

Status: proposed 2026-11-05, merged with the former `ROADMAP.md` on 2026-11-06, **redirected 2026-11-07** to the
Reimagined design (see "Direction change" below). **This is the single plan.** Where it disagrees with another doc,
this one wins. All dates are estimates for planning, assuming one main developer working with Claude, and are least
reliable beyond Phase 3. Phase starts count from Monday 2026-11-09. Update this file at the end of each phase.

**Independent game (2026-11-11):** the project is no longer a fan sequel to One Must Fall 2097. It is an independent
game inspired by it, with its own title, world, cast, robots and assets. The title is **Mecha Link 2100** (chosen
2026-11-11, clearance pending) and the fighting machines are **mechas** (working term). OpenOMF is the development scaffold and may be discarded later. See "Independence" below,
[GAME_SPEC.md](GAME_SPEC.md) and [REBRAND_CHECKLIST.md](REBRAND_CHECKLIST.md). Technical sections of this plan still use
the old working names (OMF2107, HAR, Jaguar, Shadow, Nova) for the private placeholders until the sweep (R22) reaches
them; where a milestone or gate is meant, read them as "the new robots".

## Direction change (2026-11-07)

OMF2107 is no longer a strictly faithful rendition. It becomes a **single-player fighting game with a career layer**,
built on the Reimagined design pitch v0.3 (now archived; its rules still in force are in the spec and here) and keeping One Must Fall 2097's
combat as its foundation. Decisions taken:

| Decision | Detail |
| --- | --- |
| Foundation first | **Revised 2026-11-11:** the OpenOMF measurements are the starting baseline for the `classic` rules, not a target to match. The M2 gate is a data-free duel of two new robots whose differences from the baseline are all recorded decisions (see "Independence"). New mechanics are deltas on that baseline. |
| Three modes | Story, Tournament and Arcade. Training stays as a support tool. Local Versus moves to "Later decisions". |
| Combat resource | **Stun only**, as in the original. No heat, overclock, rage or desperation meter (#7 and #27 rejected). **Amended 2026-11-26:** a flight budget and a shared projectile pool are allowed as the only exceptions (see "Limited resources in the design team's rules"). |
| Combat inputs and mecha data | **Decided 2026-11-17** (see [COMBAT_UPGRADE.md](COMBAT_UPGRADE.md), [GAME_MECHANICS.md](GAME_MECHANICS.md)): four attack buttons (S1, S2, C1, C2); universal grab S1 + C1; three standard special-command families; per-mecha attributes Power, Agility, Resistance (1 to 10, 18 points); five special traits; twelve power subtypes; the four regions are called components. Health, stun, rounds and timers are unchanged from `classic`. Still stun only: thermal is a flavour, not a meter. |
| Design team documents | **Received 2026-11-17** (the English design guide is kept as `MECHA_DESIGN_GUIDE_V1.5.txt`; the geometry model and the regulation were in Portuguese and are not kept; all summarised in `GAME_MECHANICS.md`): the geometry model v0.1 (geometry), the technical and environmental regulation v0.5 (arenas, gravity, flight, projectiles, enforcement) and the mecha design guide v1.5 (17 mecha candidates, art priorities, deliverables). All three are proposals; where they disagree with this plan, this plan wins until agreed. The regulation is stale against the guide (15 vs 17 candidates). |
| Story rules | Story fights use the `classic` ruleset: no economy, no upgrades, no localized damage. Story keeps its own fail-forward (a loss either changes the route or ends in a game-over ending, depending on chapter and state). |
| Tournament rules | `career` ruleset: localized damage, repair economy, upgrades. **Persistent career (Model A):** money, owned HARs, upgrades and unrepaired damage carry between events. **Insolvency is game over** (decided 2026-11-07), adapted from the original rule: the career ends when money is still negative after two consecutive matches. (In OpenOMF, `arena.c:383-390`, a negative balance first force-sells the most valuable upgrade, and the kick-out comes only on a loss with money still negative after a warning; the project may adopt that or keep this simpler form, decide at M3.) Sponsors and other resources are the way out before that point. |
| Arcade rules | `classic` plus the existing stacking tune-ups (decided 2026-11-07). No region damage and no economy in Arcade. |
| Engine | The 3D engine must carry the new features at 60 fps on the minimum PC. See "3D engine requirements". |

## Independence (rebrand 2026-11-10, widened 2026-11-11)

Research into the rights ([RIGHTS.md](RIGHTS.md), sources in `rights_sources/`) found no primary licence beyond Rob
Elam's 1999 freeware post, which covers distributing copies of the game only. Statements on modification are second-hand
and the OpenOMF Discord gave no legal clarity (replies logged 2026-11-10). Decision 2026-11-10: full rebrand and credit.
**Decision 2026-11-11 (project owner):** the project becomes a completely independent game, inspired by One Must Fall
2097 but not a sequel, remake or fan project. The spec was rewritten to match (v0.4).

| Decision | Detail |
| --- | --- |
| Title | **Mecha Link 2100** (chosen 2026-11-11 over *Metal Skin*; replaces the provisional "Steel Skin 2100"). **Code name: `ML2100`** (decided 2026-11-11) for targets, env vars, file names and the repo (`ML2100_*`, `ml2100_*`); clearance is still open (checklist D1). Fighting machines are called **mechas** (working term, 2026-11-11; replaces "HAR"). |
| Scope | **All robots (names and designs), characters, setting, story, sounds and music are original** (checklist D2, D3, D3a, D4). The original robots, characters, sounds and music stay as private development placeholders only and must be gone from every distributed build by M5. Original-derived assets and the original data path leave every distributed build. |
| Story | The setting is rewritten, not renamed (R23). Ari's route keeps its structure and is rewritten in the new setting for the M4 slice; Story Pack files are rewritten, archived or dropped per file. |
| Scaffold | **OpenOMF is the development scaffold** (2026-11-11). Its rules run fights until `fightcore` replaces them, and its measurements seed the `classic` data. Matching it is not a goal: differences are recorded decisions. It may be discarded later (open decision "Scaffold"). |
| Kept | OpenOMF's MIT code with its notice, credited, for as long as it is used; combat mechanics re-authored as the project's own data, per RIGHTS.md rule 4 (D6). |
| Credit | Credit OpenOMF; name One Must Fall 2097 as an inspiration with a not-affiliated line (D7). No "unofficial" or "fan" wording. Credit is courtesy, not permission. |
| Permission | No permission request is planned (R13 dropped): the game ships nothing that would need one. Free-only and no monetization stay the owner's choice for now. |
| Where it lands | Decisions D1 to D7 in M0; code, build and robot renames in Phase 1 (cheapest before content exists); setting brief in Phase 1 and the story rewrite in Phase 4; asset replacement with Phases 2 to 4; final old-name scan and notices at M5. Tasks R22 and R23. |
| Engine base | The existing fork stays as it is: no merge of the 71 newer upstream OpenOMF commits for now (decided 2026-11-10). It builds clean in Release (2026-11-10). |

Consequence for the spec: "every mode uses the same match rules" no longer holds. All modes share **move definitions**;
match rules come from a named ruleset, always shown before the fight. Update the spec, `FEATURES.md`,
`CORE_LOOP.md` and `ARCADE_MODE.md` to match (task R14).

## Target

Make an **original 3D robot fighting game** in the tradition of the 1990s side-view robot fighters, One Must Fall 2097
above all: fast, readable fights between heavy machines with very different bodies, wrapped in a career where damage
costs money, rivals remember and sponsors push. Keep the genre's mechanics (pilot and robot chosen separately,
directional punch and kick controls, specials, blocking, stun, combos, arena hazards, a money-and-repairs career); make
the title, world, cast, robots, art, music and text the project's own.

The story is set in a new world still to be written (R23). Themes the project developed (a pilot link with a physical
cost, a cover-up, spectacle against private cost) carry over if the new setting supports them; nothing tied to the
original game's plot does. The [game specification](GAME_SPEC.md) defines modes, combat rules, presentation,
architecture and acceptance gates. The task register below breaks the phases into tasks.

Fixed decisions: [rights and release rules](RIGHTS.md); no original data in a release; real 3D; two visual modes,
**blockout** and **mesh** (decided 2026-11-09; the blockout replaces the earlier "simplified stylised look" and ships as
a finished look), both driven by one rig, one set of keyframes and one gameplay proxy (see "HAR production pipeline")
([engine paths](ENGINE_PATHS.md)); one source per HAR ([HAR pipeline](HAR_PIPELINE.md)). The engine base is option A:
a standalone `fightcore` with a project data pack, linked in-process.

## Feature selection from the Reimagined pitch

Numbers are the proposal IDs of the [archived pitch](_archive/omf-reimagined-design-pitch-v0.3.md), kept for traceability.
Design rules still in force from it live in the spec: AI (§4.4), readability (§5), economy, sponsors, rivals and
reputation (§7), accessibility (§8).

| Tier | Features | Lands in |
| --- | --- | --- |
| Foundation | #11 fixed HAR signatures and physics-fidelity baseline | M2 (parity) |
| Core 1 | #1 three-state localized damage; #2 repair, preparation and insurance economy (Model A); #3 fail-forward in Tournament; #22 damage visuals (part of #1's presentation); a minimal form of #10, sponsor support offers, because sponsors are the main resource against insolvency | M3 career core |
| Core 2 | #5 personality AI with bounded rule-based adaptation; #4 rivals that remember (= D06); #10 full sponsors with agendas and demands; #16 contract conditions; #17 circuit rankings | M6, Tournament |
| Adopted 2026-11-09 | #13 limb targeting, through the struck part's component (the original height-based mapping was superseded 2026-11-24; no new input); pre-match scouting of the opponent's region damage; destruction finishers gated by condition (see "Finishers"); one personality profile per opponent before M4 (R10a) | M3 to M4 |
| Selective | #24 broadcast and public reputation; #24a spectator hype | Decide after the M3 playtest |
| Deferred | #6 hybrid tournament simulation; #8 three-axis relationships; #15 new arena engineering; #19 illicit technology as items; #20 modular parts beyond the upgrade list; #24b native affinity | Post-release or never |
| Rejected | #7 heat and overclock (stun only); #24c jury-rigged repair (retired 2026-11-07); #14 emergency power rerouting (2026-11-09: needs new input and UI without heat, small gain); #25 learned Shadow AI; #27 desperation window; #29 transformation; #30 neural stress penalties; #31 persistent injury roster | Not planned |

No comeback mechanic is planned: it would reintroduce the rage or desperation meter rejected above.

Checked against the 2026-11-17 combat additions: the **thermal** subtype must not become heat (#7); the **modular weapons** trait is a fixed per-mecha move set until #20 is reopened; the **flight** and **camouflage** traits do not need new resources or inputs; the **counter** trait must cost a commitment, since a free comeback is rejected above.

## Rulesets

`fightcore` reads a ruleset from the data pack. Move definitions are shared; rulesets only switch systems on or off and
set their numbers.

| Ruleset | Used by | Contents |
| --- | --- | --- |
| `classic` | Story; Arcade; dev comparison against OpenOMF | The game's base rules, seeded from the OpenOMF measurements. Health, stun, rounds, hazards. Arcade adds its tune-up multipliers (HP, damage dealt, walk speed) as disclosed pre-match conditions; Story adds nothing. |
| `career` | Tournament | `classic` plus per-region condition, region effects, carried damage, pre-match upgrades and repairs |

Rules for the `career` layer:

- Match health and stun behave as in `classic`. Region condition is a second, separate layer.
- **Four regions**, called **components** in design and UI text from 2026-11-17 (arms, legs, torso, head slots, each
  named after the mecha's own anatomy), three states each (Operational, Damaged, Critical). The original
  "specials" region is folded into the torso: it had no hit location and its proposed effect depended on heat.
- Effects are numeric, deterministic, centred on stun, shown in the HUD and pre-match screen. **No move is ever
  removed**, so every HAR keeps its full signature set (design pillar 1). Starting values, to be tuned in playtest:

  | Region | Damaged | Critical | Existing hook |
  | --- | --- | --- | --- |
  | Arms | Punches deal -10% damage | -20% | Damage-dealt multiplier (as Arcade `power`, `har.c`) |
  | Legs | Ground-plane movement speed -10% (walk, hover, roll or slither); jump unchanged, so combos and juggles keep working | -20% | Movement-speed multiplier (as Arcade `speed`); flight, scripted attack displacement and knockback unaffected |
  | Torso | Takes +10% damage | +20% | HP or damage-taken multiplier (as Arcade `armor`) |
  | Head | Own stun lasts slightly longer | Clearly longer | New code |

- **Revised 2026-11-24:** hits are assigned to regions by the struck part: every rig joint belongs to exactly one
  region, so a hit on a part damages that part's region. Attack height (low, mid, high) no longer chooses the region; it
  still drives guarding and other height-dependent interactions. This gives limb targeting (#13) without a new input.
  The legs effect is slower ordinary ground-plane movement in any locomotion mode (walking, hovering, rolling,
  slithering). **Caveat (checked 2026-11-11):** today's `hit=side,height,damage` height is one of three hard-coded
  constants in the prototype (`main.c:248-250`) and carries no struck part, so R03 must resolve the struck part from hit
  geometry or author it per move in the data pack. (Earlier rule, superseded: low to legs, mid to torso, high to head
  and arms.)
  How "high" splits between head and arms is still to define.
- **Region damage carries between rounds of the same match** (so the last round differs from the first) and between
  matches until repaired (decided 2026-11-09).
- **Scouting:** the pre-match screen shows the opponent's region states, so the economy feeds HAR and tactic choice.
- Region state lives in the simulation, is part of replays (inputs, version and ruleset ID), and is the authority.
  Presentation only reads it.
- Not changed in any ruleset: input buffer, frame data, hitboxes and jump arcs. These are what parity measures.

## Finishers (decided 2026-11-09)

Destruction finishers exist only in the **last round** of a match, and only when the **finishing HAR is in good
condition**. Otherwise the match ends with the normal finish.

| Ruleset | "Good condition" (proposed, to tune) |
| --- | --- |
| `career` | No region in Critical, and the limb the destruction move uses (arms or legs) Operational |
| `classic` | **Decided 2026-11-09:** the finisher has won every round of the match without losing one, and ended each of them with health at or above 50% (in the last round, at the moment of the finish). In the default best of three this means a 2-0 with at least 50% in both rounds |

- In OpenOMF a scrap already requires the match to be over (`har.c:2143-2146`) and no health condition exists, so
  "last round only" is not a change; the **condition gate** is. Which finishers it gates (scrap, destruction or
  both) and what the "normal finish" is must be defined under R15.
- The gate is a documented rule of this game (spec §4.2). In `classic` it sits behind a ruleset flag that the dev
  comparison mode switches off, so scaffold comparisons stay clean. OpenOMF's own finisher conditions are read first
  so the difference is recorded (R15).
- The HUD shows when a destruction finisher is available. The AI obeys the same gate, and when the AI destroys the
  player's HAR, the player sees the full sequence (decided 2026-11-09).
- Tournament: a destruction earns a disclosed payout and reputation bonus and a rival-memory tag. Being destroyed adds
  **no extra carried damage**: a loss is already the penalty, and more would feed the Model A spiral.
- Presentation: one in-engine destruction sequence per HAR in both looks, using swap parts and the free camera after
  player control ends. This is real content cost per HAR; Phase 5 measures it with the rest of the HAR work.

## Where development stands today

The `project/prototype` viewer renders the match in 3D (Jaguar, Shadow and Katana) and plays Ari's story route and an
Arcade ladder. Until M2 it runs on OpenOMF as the mechanical reference, as decided on 2026-10-15:

- The project does not get a new combat engine while OpenOMF is the scaffold. Every fight runs on OpenOMF's reverse-engineered
  rules with the original AF and BK data, and the 3D view only renders the per-tick state it publishes. The prototype's
  own combat loop is a `--sandbox`-only placeholder.
- Until M2, gameplay must not be changed to make an effect visible. Shadow's shadow attacks (Shadow Punch, AF move 23)
  only have a script at enhancement level 3, exactly as in the original Tournament, so the live launchers expose that
  as an explicit `-ShadowEnhancement 3` option. From M3 on, rule changes are allowed only inside the `career` ruleset, with one exception: the `classic` finisher flag (R15).
- This is a development baseline only. The release path replaces it with `fightcore` and an authored data pack
  (Phases 1 and 2), keeping the OpenOMF link as a dev-only comparison mode for the `classic` ruleset.
- [OMF 2097 Remastered](https://github.com/Jared-woodruff/OMF-2097-Remastered) (local sibling
  `../OMF-2097-Remastered`) was reviewed as an alternative. It is a function-by-function TypeScript port of OpenOMF
  with determinism tests, but has no parity tests against OpenOMF, no per-tick state export and no 3D renderer. It is a
  reference only (optional Spike B).

Done before M0 (the old Stages 0 to 2 and the start of 4):

- **Baseline:** range, timing and guard checks cover all 35 Jaguar and Shadow attacks
  ([MOVE_MEASUREMENTS.md](verification/MOVE_MEASUREMENTS.md)); signature traces, Stadium wall response and a
  replayable source-driven match are recorded.
- **Match review:** the playable Stadium match was compared with the
  [recorded model match review](verification/MODEL_MATCH_REVIEW.md) on 2026-10-27 (facing, hit timing, recovery) and judged
  good with both the blockout and Meshy models. Body overlap during kicks, falls, crossings and throws is accepted
  because OpenOMF has no body collision. Gate closed 2026-10-27. Carried over as polish: the eased facing turn in
  Shadow's close throw needs a live look, the Jaguar concussion shot was reviewed by screenshot only, Shadow's purple
  figures have no trails (no renderer transparency; now tracked as R05), and skinned deformation rigs wait for the
  asset pass.
- **Staging:** the Stadium has an enclosed bowl, stepped crowd stands and a central board. The blockout launcher
  (`run-blockout.ps1`; `run-meshy.ps1 -Fight` for Meshy stand-ins) opens a selection screen connecting ten playable
  pilots to Jaguar, Shadow or Katana, using their OpenOMF stats.
- **Story (2026-11-06):** `project/data/story/ari.story` holds Chapters 1 to 6 of the Story Pack (266 scenes, including
  the skippable optional scenes) with the Group A, bracket and championship branches and a two-fight Nova boss. It
  passes `story_check`, and `story_check walk` reaches the ending every time. Every character shown with `present` has
  a project-made render (Nova has none by design), and the viewer no longer reads the original-game portraits. The 14
  fanservice frames are wired in, with a solo epilogue `ch6_e4`. The seven NPC results are decided. Ari's sister is
  Norah (decided 2026-11-07). Still open: a live playtest of the route (`run-story-ari.ps1`), the last trim of the short
  main route (about 41 minutes with every fight won against 25 to 35; see `data/story/ari.tiers`), and the older
  Crystal-story and news frames, which still use original portraits. Story stays on the `classic` ruleset, so the
  route needs no rework for the direction change. **The route is set in the original game's world** (WAR, Ganymede,
  Kreissack, Nova, original pilots): its structure is the template for the M4 slice, and its text is rewritten in the
  new setting (R23). Scope and open decisions are in
  [STAGE4_PLAN.md](_archive/STAGE4_PLAN.md).
- **Arcade (2026-11-07):** randomized five-rung ladder plus Nova, lives by difficulty mode, stacking tune-ups, newscast
  replay and hangar scratches drawn from the fight's `hit=` lines. Passes `story_check`; not yet played end to end. See
  [ARCADE_MODE.md](ARCADE_MODE.md). The hangar scratch masks are the first piece of the damage
  presentation pipeline (R04).
- **Pose and mesh authoring:** mesh landmarks (`project/data/mesh_landmarks.json`) and projection-pose matching
  (`match_projection_poses.py`) feed the pose catalog; see [POSE_AUTHORING.md](POSE_AUTHORING.md).

## 3D engine requirements

The engine must carry the career features at the same frame rate as the plain match. Budgets below are **proposed
starting values**; Spike C confirms or replaces them, and the minimum PC profile is fixed at M3.

| Area | Requirement |
| --- | --- |
| Frame rate | 60 fps presentation at the minimum PC in both looks. Gate on frame times over a scripted worst-case match: p99 at most 16.7 ms, median at most 12 ms (headroom for the HUD and effects). |
| Simulation | Fixed-step tick. OpenOMF's match tick is not 60 Hz: it depends on the speed setting (28 ms, about 36 Hz, at the default; `game_state.c:1595-1612`), and the 60 Hz in the prototype is its own render step. `fightcore` runs on the OMF tick for parity and presentation interpolates to 60 fps; the exact tick model is recorded at M1. `fightcore` including region damage at most 1 ms per tick on the minimum PC. Rendering never stalls the tick. |
| Damage state display | 4 regions x 3 states per HAR, driven by simulation events. Done with packed region masks and material parameters (extending the hangar's `maintenance_<har>` masks), plus pre-authored swap parts for Critical (dented or missing plates). No runtime mesh cutting or deformation. |
| No mid-match hitches | Every damage variant, swap part, decal and effect is loaded and warmed at match start. Zero allocations and zero file reads on a state change. |
| Gameplay separation | Damage visuals never change hurtboxes or hitboxes. Swap parts do not alter the silhouette enough to hide a startup tell (spec §5 readability rules). |
| Transparency | A sorted alpha-blended pass for sparks, smoke, electrical arcs and Shadow's trails. The renderer has none today (R05). |
| Particles | Pooled and instanced, with a hard cap (start at 2,000 live particles), and a reduced-effects setting that lowers it. |
| Two looks | Blockout and mesh share one skeleton and one set of keyframes; only geometry and materials differ. Both show all three states per region. A HAR is not done until both pass `har_check` at stage H5. |
| Rig | `rig.json` holds region IDs, contact, ground, swap and emitter sockets and optional appendage chains, so damage and collisions are authored once per HAR. |
| Solid contact | The solid-contact layer (R18) runs after animation and before skinning, on capsule and box proxies; at most 0.5 ms per frame for both HARs. |
| Appendages | Cosmetic secondary motion is deterministic per tick and budgeted with the particles; it never runs a variable-step physics solver. |
| Determinism | Replays reproduce region states exactly; presentation can be skipped (headless) with identical results. |
| Measurement | A frame-time capture tool and a scripted worst-case match (both HARs Critical in several regions, maximum particles, both looks), run at each milestone. |

Engine choice: option A (C11, SDL2, OpenGL 3) stays. Spike C tests whether this renderer meets the table. If it
does not, the fallback allowed by the spec (§9, step 4) applies: keep `fightcore` and the data pack, and move only the
presentation layer to a dedicated 3D toolchain. That decision is taken at M1, before content production.

## HAR production pipeline (anti-rework, decided 2026-11-09)

Goal: both looks free of defects, with correct body coordinates and collisions, for every HAR including those with
non-humanoid limbs (tail, wings, flails, thrusters, extra arms), without redoing models or animation. Three rules:

1. **One source of truth per HAR, data flows one way.** Nothing downstream is edited by hand.
2. **Cheap layers freeze before expensive ones start.** No mesh before the animation is frozen on the blockout; no
   damage parts before the mesh is accepted.
3. **Every stage has an automated check** (`har_check`); a HAR does not move on until it passes.

### Source chain

| Layer | Source | Derived from it |
| --- | --- | --- |
| Rig | `rig.json` per HAR family, one shared schema: units, origin, axes (-z toward the opponent, +y up, root on the floor at the origin), joint hierarchy, rest pose, joint limits, contact, ground, swap and emitter sockets, region IDs, optional appendage chains. `har.json` per HAR: proportions, part parameters, appendage parameters, visual variants | Blockout, skinning targets, checks |
| Move timing | `fightcore` data pack: frame timing, damage, stun and move rules, from the measurements | Keyframe timing |
| Animation | Keyframes in rig space, timed by the data pack | Both looks; no per-look animation |
| Blockout | **Generated** from `rig.json` plus `har.json`, never hand-modelled | Envelope that the mesh must fit; collision masks |
| Collision | Hit and hurt masks **generated from the posed blockout** per frame at build time, cached, stored in the data pack | The only gameplay collision, in every look. Validated against the measurements (parity) |
| Mesh | Modelled (or a cleared Meshy source), conformed to the blockout envelope and skinned to the same skeleton | Region masks, swap parts |
| Damage | Region IDs from the rig. Blockout: procedural per-region tint and crack shader, nothing authored. Mesh: packed masks and swap parts | Destruction sequence |

Generated files (`*.gltf`, masks, blockouts) are build outputs. CI regenerates them and fails if a committed copy
differs, which stops the `jaguar-rigged.gltf` drift found on 2026-11-06 from recurring (R19).

### Body coordinates and collisions

- Gameplay collisions come from masks generated from the posed blockout (HAR_PIPELINE rule 6), so in the blockout look
  the visual and the collision agree by construction. The mesh never feeds collision: it must stay inside the blockout
  silhouette per pose within a tolerance set in P1, and the striking contact socket (fist, foot, tail tip, weapon) must
  lie inside the active hit mask on every active frame. `har_check` tests this per frame, per move, in both looks.
- Because collision follows the keyframes, a keyframe edit changes gameplay. That is why keyframes freeze at H3 and any
  later edit re-runs parity.
- Ground contact: feet (or the declared ground sockets) touch the floor plane in idle, walk and landing frames, with
  no sinking or floating beyond tolerance.
- Facing: the side flip mirrors the rig around the fight plane without changing contact socket positions relative to
  the hitboxes.
- **No limb passes through a solid in 3D (decided 2026-11-09).** OpenOMF has no body collision, and a gameplay
  pushbox would change spacing, corners, cross-ups and throws, so the simulation is left as it is. A **solid-contact
  layer** in the viewer corrects what is drawn, in every mode (R18). Order of resolution each frame:
  1. Each HAR carries simple collision proxies, capsules and boxes generated from its blockout parts (one per bone,
     appendages included). The same proxies serve both looks, because the mesh stays inside the blockout.
  2. **HAR against HAR:** when proxies of the two HARs overlap, the viewer moves them apart in depth (off the fight
     plane) and, if that is not enough, eases one back along the plane, by the smallest amount that clears the
     overlap, blended over a few frames so nothing pops.
  3. **Limb against body:** a limb that would still enter the other HAR is bent by IK to stop at the surface. On a hit
     frame the striking contact socket is placed on the opponent's surface, so a punch lands on the armour instead of
     sinking in.
  4. **Arena:** feet are planted on the floor by IK; limbs and appendages stop at walls and the floor during wall
     slams, falls and knockdowns.
  5. **Self:** prevented at authoring time (H3 and H4 checks); the runtime layer also pushes a limb out of its own
     body if a blend between clips causes a pass-through.
- The layer never changes the simulation, collision masks, hits or timing, so replays and parity are unaffected. Visual
  offsets are capped (limit set in P1) so a landed hit never looks like a miss.
- Acceptance: a replay suite plays every move of every HAR against every HAR and in every arena, and measures
  penetration depth per frame; it fails above the tolerance. Budget: at most 0.5 ms per frame for both HARs on the
  minimum PC.
- Self-intersection: no limb passes through the body beyond tolerance in any frame, including extreme poses and
  throws.

### Non-humanoid limbs

- The schema has core chains with fixed names (spine, head, two arms, two legs) so IK, landmarks and pose tools work
  on every HAR, plus **optional appendage chains declared by type**: tail, wing, flail or chain, thruster, extra arm,
  weapon mount. Each declares segment count, joint limits, attach bone, region and behaviour.
- Behaviour is one of two kinds. **Gameplay appendage:** if it can hit or be hit, its strikes are authored moves with a
  contact socket, and it is included in mask generation. **Cosmetic appendage:** secondary motion only, computed deterministically
  from the tick (no variable-step physics), so replays look identical; it is excluded from masks and never affects collision.
- Damage: each appendage belongs to the region of its attach bone unless the rig says otherwise (a tail usually maps
  to legs, wings to the torso).
- Which HARs need which appendages is confirmed from the original reference during the schema stress test (R16), not
  guessed.

### Damage parts (decided 2026-11-09)

Each HAR's armour is split into a **structural frame** (always present) and **armour plates** on top of it, declared
per region in `har.json`. Damage is shown by changing the plates, never the frame, so a missing plate always reveals
machinery, never a hole.

| State | What changes | Blockout look (generated) | Mesh look (authored) |
| --- | --- | --- | --- |
| Operational | Nothing | Clean | Clean |
| Damaged | Surface only: scratches, scorch, small dents; occasional sparks at the region socket | Procedural shader: per-region tint and crack lines | Packed mask channels (scratches, scorch, dent normals) |
| Critical | Geometry: one or two plates per region dented or gone, frame exposed; smoke and sparks | Generator splits each part into frame plus a plate shell and bakes a dented and a removed variant | Plates modelled as separate meshes on swap sockets, each with a dented variant (or a dent normal map) and an inner frame part beneath |
| Patched (Tournament) | A Critical plate replaced by a welded, unpainted plate: the region is back to Damaged and the player can see it was patched | Plate in a contrasting primer material | Patch-plate variant per region |

Rules:

- **Collision never changes with damage.** Masks and the solid-contact proxies always come from the undamaged
  blockout, so losing a plate never changes reach, hurt area or hits.
- **Readability:** at most two plates per region change state, and the silhouette change stays under a limit set in
  P1, so no damage hides a startup tell.
- **Plates falling off:** when a region enters Critical, its plate detaches as debris. Debris is presentation only:
  trajectory computed from the tick (deterministic, same in replays), lands on the floor through the solid-contact
  layer, never touches gameplay, stays until the round ends, pooled with a cap of 12 pieces per HAR.
- **Destruction finisher:** reuses the same plates and adds limb detachment at the joints; no extra damage assets.
- **Performance:** all variants preloaded and warmed at match start; a state change only toggles visibility and
  material parameters (engine table).
- **Naming:** plates, inner frame parts and patch variants follow a naming convention that the mesh importer (P3)
  checks, so an incomplete HAR fails H5 instead of shipping with a gap.

### Stage gates per HAR

| Stage | Work | Gate (`har_check` plus review) | Freezes |
| --- | --- | --- | --- |
| H1 Rig | Family `rig.json` (or an extension for appendages) and `har.json`, proportions from the reference silhouette and from measured reach | Schema valid; appendages declared with behaviour | Skeleton, proportions |
| H2 Blockout and timing | Generated blockout; move timing in the data pack | Coordinate, ground and facing checks on idle and key poses; silhouette compared with the accepted hand-built blockout where one exists | Blockout parameters, timing |
| H3 Animation and collision | All moves keyframed on the blockout; masks generated | Generated masks reproduce the measured reach, timing and hits within tolerance (parity on `classic`); contact sockets in hit masks; no self-intersection; readability review | Keyframes, masks |
| H4 Mesh | Model, conform to the blockout envelope per bone, skin | Mesh quality (manifold, normals, no degenerate faces, scale, origin, polygon and material budget, LODs); deformation over every frame of every move; all H2 and H3 checks again on the mesh | Mesh |
| H5 Damage and finish | Region masks, swap parts, destruction sequence | All 12 region states in both looks; engine table budgets; no hurtbox or silhouette-tell change | Done |

A change to a frozen layer needs a written change request, and the checks for every later layer are re-run. Batches
overlap: H1 to H3 of the next HAR run while H4 and H5 of the current one are being built.

## Milestones

| Milestone | Target | Gate |
| --- | --- | --- |
| M0 Decisions and spikes | 2026-11-20 | Extraction spike go or no-go; tool audit; Reimagined scope and ruleset note; rights evidence logged; title cleared (code name `ML2100` decided), robot term and roster plan decided (checklist D1 to D7; the setting may follow in Phase 1); blockout style brief; rig schema v0 drafted |
| M1 Pipeline, core skeleton, damage-render spike | 2027-01-22 | Code, build and robot renames done under the new code name (R22, checklist sections 1 and 2); setting brief written (R23); rig schema v1 locked after the roster stress test (R16); first new robot at H2; `har_check` v2 (R17); data pack format and validator with ruleset field; `fightcore` runs a recorded match; Spike C result (renderer go or no-go against the engine table) |
| M2 Data-free classic duel | 2027-03-19 | Two new robots at H4: authored data and keyframes, no original file read, measured against the OpenOMF baseline with every difference recorded as a decision, meshes accepted; both looks playable and passing `har_check`; decision on keeping the scaffold comparison mode |
| M3 Career core | 2027-04-30 | `career` ruleset with region damage, repair ladder and persistent purse; a short Tournament bracket with the two M2 robots; one part upgrade; economy simulation passes; playtest shows varied repair choices and no passive play; frame-time gate passes; minimum PC profile fixed |
| M4 Clean vertical slice | 2027-06-18 | Ari's route rewritten in the new setting, on `classic`; Arcade on its chosen ruleset; menus, sound and music all original; build gate passes; outside playtest |
| M5 Public demo | 2027-09-17 | Four new robots with damage states in both looks; Story route, Arcade, short Tournament; options; rebrand sweep complete (final scan finds no old title, robot, pilot or lore name and no original-derived file in the build; NOTICES and credits shipped) |
| M6 Full roster and career | 2028-01-14 | The full original roster (about ten standard robots) plus the story boss (unlock policy open); full Tournament career with rivals, sponsors and rankings; remaining arenas and routes |
| M7 Release candidate | 2028-03-17 | QA, controller and options polish, performance sweep, packaging, rights review complete |

Compared with the plan of 2026-11-06, the career core adds one phase and moves the release candidate from 2028-01-31 to
2028-03-17 (about six and a half weeks).

## Open decisions

| Decision | Options | Decide by |
| --- | --- | --- |
| Sponsor safety net | Which resources can rescue a pilot near insolvency (sponsor advance, contract with conditions, salvage sale), how often, and at what cost to reputation or freedom | M3 |
| Upgrade model | Original vertical upgrades with a cap (a well-played base HAR can still win); or horizontal options (#18) | M3 |
| Finisher condition in `career` | Keep the region rule alone, or also require the `classic` rule (no round lost, 50% or more) | M3 playtest |
| Selective features | #24, #24a | After the M3 playtest |
| Local Versus | Post-release, or in M5 on `classic` | M5 planning |
| Accessibility assists | Which assists ship (proposed: one-button specials, Story difficulty, non-flashing indicators, no QTEs) and whether assists are allowed in Tournament | M4 |
| Title clearance and code name | **Title decided 2026-11-11: Mecha Link 2100** ("Metal Skin" and "Steel Skin 2100" dropped). **Code name decided 2026-11-11: `ML2100`.** Open: clearance (USPTO, WIPO, Steam, itch.io, app stores, domain, repo), which must check that "Mecha" and "Link" are common words and that the name does not collide with existing games; and a code name (checklist D1). The title fixes the setting year at 2100 (D4). Files, build and docs keep the old names until the sweep (R22). Added 2026-11-09 as "Project name" | M0 |
| Roster plan | **Term decided 2026-11-11: "mecha"** (working; may change when the setting is written). Open: roster size, which mechas take which roles, which are wholly new (checklist D2) | Roster briefs before R16 in Phase 1 |
| Attribute mapping | How a mecha's Power, Agility and Resistance (1 to 10) feed the health, stun, damage and speed formulas in `BALANCE.md`, and how pilot stats combine with them (R25) | Before the first new mecha is balanced (M2) |
| Four-button engine cost | How much of OpenOMF's input path and move data must change for S1, S2, C1, C2 and the S1 + C1 grab; whether the prototype keeps one punch and one kick until M2 (R24) | M1 spike |
| Trait order | Which traits ship in the first slice (flight and camouflage are the costliest to make fair) and in which batch the rest follow (R26) | M2 planning |
| Limited resources in the design team's rules | **Decided 2026-11-26: option (b).** Keep a flight budget (regulation: 2 s cumulative) and a shared projectile pool (regulation: 6 charges, 1 s recovery each), both shown on the HUD. This amends the combat resource decision: stun stays the only *combat-state* meter, flight and projectile pools are the two permitted exceptions; heat, overclock, rage and desperation (#7, #27) stay rejected. Values 2 s and 6 charges confirmed 2026-11-26; `GAME_MECHANICS.md` and `GAME_SPEC.md` updated to match. Open: HUD design. Unblocks R26, R29 and R30 | M1 |
| Arenas and gravity | Whether Earth, Mars and Moon gravities ship; whether the MUD (0.7 g minimum fall) is one rule; MUD interaction with hitstun, throws, air combos and knockdowns (open in both docs); standard jump height (proposed 2 m) and arena length (proposed 30 m). Plan so far: about five original arenas, each with one hazard | M1 spike, M2 |
| Roster selection | Which of the 17 candidates make the roughly ten launch mechas and the boss (audit, risks and recommendations in [roster/](roster/README.md)); attributes for Tripod, Mantis and Monowheel; reassess Manta Skimmer and Pterosaur Striker (inherited values); name clearance for all names (checklist D2) | M2 planning (briefs before R16) |
| Setting | World, year, organisations and the tournament frame for the new story (checklist D4, R23) | M1 |
| Scaffold | Keep OpenOMF as a dev-only comparison mode, or retire it and the unused upstream code once `fightcore` covers the game. Code that stays keeps its MIT notice | Review at M2 and M5 |
| OMF Battlegrounds review | Check OMF Battlegrounds for ideas worth adapting (mechanics, tools, lore elements). Battlegrounds is Rob Elam's and off limits for code, assets, design documents and lore without his agreement (`RIGHTS.md`), so this is a review for inspiration only. Each candidate goes through the rights check and the ledger before use; lore items are checked against `lore/LORE_v2.md`. Added 2026-11-09 | Proposed: M1 (output: a short note listing what to adopt, adapt or skip) |

## Scope boundaries

- **First playable:** one match with pilot and robot choice and one arena (done on the OpenOMF scaffold with
  placeholders; repeated on `fightcore` with two new robots at M2).
- **First career slice:** two robots, region damage, a repair decision with real trade-offs, a persistent purse and a
  short bracket (M3).
- **First story slice:** Ari's route rewritten in the new setting, on `classic`, with pre-fight banter and an ending (M4).
- **Later decisions:** Local Versus, network play, advanced cinematics, deferred Reimagined features. These follow a
  successful career slice and the rights review.

## Progress

- 2026-11-05: Spike A done (read-only), result **go with conditions**: [SPIKE_A_FINDINGS.md](SPIKE_A_FINDINGS.md). The
  tool audit (P0) first pass is in [HAR_PIPELINE.md](HAR_PIPELINE.md). Still open in Phase 0: permission email and
  simplified style brief. 2026-11-06: `rig.json` written ([robots/rig.json](../robots/rig.json), checked by
  `robots/check_rig.py`); it found that `jaguar-rigged.gltf` is stale against its generator (it has two helmet parts
  the generator no longer makes).
- 2026-11-06: Ari's route scripted end to end (see above). Docs consolidated: this plan replaces `ROADMAP.md`.
- 2026-11-07: Arcade ladder randomized with lives and stacking tune-ups. Direction changed to the Reimagined design
  (see top); milestones re-planned. Same day: Arcade stays on `classic` with tune-ups; Tournament insolvency is game
  over after two consecutive matches with negative money (the original rule), with sponsors as the safety net; jury-rigged repair retired; R14 doc updates done.
- 2026-11-09: HAR pipeline restructured to avoid rework: looks are blockout and mesh; one source chain per HAR;
  stage gates H1 to H5 with freezes; all-HAR rig schema stress test before lock (R16); `har_check` v2 (R17);
  solid-contact layer so no limb passes through a solid (R18); generated-artifact check (R19).
- 2026-11-09: Fight dynamics decided: four regions with stun-centred numeric effects, no move removal, height-based
  region mapping (#13), damage carried between rounds, scouting, rerouting rejected, one AI profile per opponent in
  Phase 4 (R10a), destruction finishers only in the last round and only in good condition (R15).
- 2026-11-09: Reimagined pitch archived; AI, readability, economy, sponsor, rival and accessibility rules moved into
  the spec, which is renamed `GAME_SPEC.md` (R21). Doc sweep against this plan done; R14 and R21 reopened
  for the rest. Open decisions added: project name, Battlegrounds review.
- 2026-11-10: Rights research: Rob Elam's 1999 freeware post found (primary; distribution of copies only), Battlegrounds
  agreement (unsigned copy) and the Epic thread saved in `rights_sources/`. Posted to the OpenOMF Discord; replies gave
  no legal clarity. Decided a full rebrand, provisionally Steel Skin 2100 ([REBRAND_CHECKLIST.md](REBRAND_CHECKLIST.md),
  R22). OpenOMF licence audit: MIT code, permissive dependencies, no copyleft, CC-BY icons. Fork kept as it is (no
  upstream merge); Release build passes, `story_check selftest` passes.
- 2026-11-11: Scope changed to a completely independent game inspired by One Must Fall 2097; OpenOMF is the scaffold and
  may be discarded. Title candidates *Metal Skin* and *Mecha Link 2100* ("Steel Skin 2100" dropped). Spec rewritten
  (v0.4); M2 gate changed from parity to a measured baseline with recorded differences; story setting to be rewritten
  (R23); permission request dropped (R13).
- 2026-11-11: Title chosen: **Mecha Link 2100**; fighting machines are called **mechas** (working term). Live docs
  swept for the independent scope (FEATURES, CORE_LOOP, ARCADE_MODE, READMEs, archive banners, lore banners); the
  playtest packaging script now needs an explicit private-use flag.
- 2026-11-17: An external robot design document (v0.7) was reviewed and partly adopted (see `COMBAT_UPGRADE.md`).
  Decided: health, stun and rounds stay as they are; four attack buttons and a universal S1 + C1 grab; the four regions
  become components; per-mecha attributes (Power, Agility, Resistance, 18 points); five special traits, twelve power
  subtypes and three special-command families. Not adopted: 1000 HP, continuous fights without rounds, the external
  3 to 5 component count, its names. New tasks R24 to R27; `GAME_MECHANICS.md` replaces the external file as the shared
  document for the external design team.
- 2026-11-17: Three design team documents received (geometry v0.1, technical and environmental regulation v0.5,
  mecha design guide v1.5 with 17 candidates). Compatible with the four-button, four-component, trait and subtype
  decisions. Flight budget and projectile pool decided 2026-11-26 (kept, as exceptions to "stun only"). Open: gravity arenas and
  the MUD, roster selection. Tasks R28 to R30 added; `GAME_MECHANICS.md` raised to v0.9.
- 2026-11-24: Rig schema decisions approved by the project owner (draft schema and 17 draft rigs, R16/R27):
  - Four regions per mecha, every joint in exactly one (root in torso); one physical part may serve several functions
    without belonging to several regions.
  - Wing-forelimbs (Pterosaur Striker) are wholly arms, ground-contact parts included, with no flight penalty from arms
    damage. All four Arena Goliath arms are one arms region. All eight Widow Engineer legs are one legs region, with
    vulnerability tuned by armour and exposure, not per-leg meters. The Raptor Fang tail moves from torso to legs.
  - The legs effect is now slower ordinary player-controlled ground-plane movement in whatever locomotion the mecha has
    (walking, hovering, rolling, slithering); jumping, powered flight, scripted attack displacement and knockback are
    untouched.
  - Viper Coil uses a fixed, non-overlapping partition: front fang assembly arms, rear tail and locomotion chain legs,
    middle segments torso, sensor head head; no reassignment while coiling.
  - **Supersedes hit-height region assignment.** The region that takes damage comes from the struck part's fixed joint
    region. Attack height (low, mid, high) still governs guarding and other height-dependent interactions but no longer
    picks the region (a low hit on a lowered Mantis Reaver scythe damages arms, not legs). R03 changes accordingly.
  - `GAME_MECHANICS.md` raised to v1.0 for the section 4 changes; `rig.json` (Jaguar and Shadow) now has a
    `target_regions` section.
  - Not approved: the placeholder skeletons, pivots, limits, rest poses, dimensions, flight feasibility, armour and
    exposure values, Viper coiling collisions, balance. These need the per-mecha submissions.
- 2026-11-26: Flight budget (2 s) and shared projectile pool (6 charges, 1 s recovery) kept, shown on the HUD, as the
  only exceptions to "stun only" (decision log row "Limited resources in the design team's rules").
- 2026-11-26/27: First draft data for Rhino Bastion, Panther Wraith and Forge Ape (project proposal, not approved):
  hurtbox parts, pushboxes, mesh dimensions, blockout glTFs and 16 timed moves each, in `robots/roster_rigs/`,
  `roster_moves/` and `roster_meshes/` (see `roster/06_THREE_MECHA_DATA_PACKAGE.md`; generated by
  `robots/author_three_mechas.py`, checked by `validate_moves.py`).
- 2026-11-27: Answering the design team's M1.24 probe (`Mecha_Link_2100_M1.24_Projected_Matchup_Probe.zip`):
  - **Guard class is set per hitbox**, not per move (Rhino's Bulwark slam is high on the ram, low on the forelimbs); a
    move's `guards` list is a summary. Decided by the project owner.
  - **Forward-swing axis (R16 multi-axis joints, first step):** `limits_extra` in the rig schema adds a second rotation
    axis per joint. The three mechas' shoulders, hips and Rhino front roots get an x axis (proposed limits: shoulders
    -0.7 to 1.75 rad, hips -0.5 to 1.2 rad, Rhino front roots -0.5 to 1.0 rad; narrowed 2026-12-10, see below). Needs
    design-team and mechanical review.
  - **Joint-correct stances (M1.24 item 2):** crouch is a pelvis drop (`translate:y` pose key) with two-joint IK on every
    leg so the feet stay planted; air is a whole-body lift with the legs unchanged. The seed leg limits cap the crouch
    drop at 0.22 m (Rhino), 0.46 m (Panther) and 0.56 m (Forge), shallower than the first draft assumed; deeper needs
    wider knee and hip limits. Keyframes are now full poses (stance base plus striking joints).
  - **Root motion, per-frame shapes, 3D swept probe, golden fixtures (M1.24 items 1, 4, 6):** moves with `travel_m`
    advance the root through `translate:z`; `move_frames.py` samples pose, hitboxes and hurtbox parts at any frame;
    `contact_probe.py` runs 1,152 swept cases in true 3D (3 defender stances, 4 spacings) into
    `roster_moves/contact_matrix_3d.csv`; `golden_fixtures.json` holds 18 fixtures (contact, whiff, guard-region per
    directed pairing) checked by `test_contact.py`. Defender is static; the strike is not swept during startup.
  - Still open from M1.24: jump arcs, walls, grab contacts, hitstop (G4), a moving defender.
    `playtest_reach.py` still samples only primary axes, so it ignores the new `limits_extra`.
- 2026-12-10: **Self-collision check (M1.24 gate G1), first run: all three mechas fail.** `robots/self_collision.py`
  checks every non-adjacent pair of hurtbox parts on one mecha over the stances, every frame of every move (startup and
  recovery included) and the joint-limit extremes, including the proposed forward-swing corners; results in
  `roster_moves/self_collision.csv`, tests in `test_self_collision.py`. Authored motion interpenetrates: Rhino 4 pairs
  (knees into the hull box in crouch, `cC1`, `aS1`, up to 0.28 m), Panther 9 (arms and blades into the legs in `cS2`
  and `cC2`, up to 0.07 m), Forge 13 (fists and forearms into the legs in `cS2` and `cC2`, forearms into the torso in
  `S1`, `S2` and `SP1`, up to 0.26 m). Joint-limit extremes add more (Rhino 6, Panther 32, Forge 38 pairs, up to
  0.44 m); most of the Panther and Forge ones need the new forward-swing axis, so the proposed `limits_extra` ranges
  are too wide as they stand. Part of Rhino's result comes from the single hull box hanging over the leg roots.
- 2026-12-10: **Gate G1 passes for the authored motion** (`self_collision.py --strict`). Fixes: Rhino's hull split into
  an upper hull and a keel between the legs; Forge's crouch lifts the arms 0.12 rad; `author_three_mechas.py` now keeps
  only strike poses whose whole timeline is collision-free (most reaches within a few cm; Forge kicks lose up to
  0.2 m); forward-swing ranges narrowed to where the limb meets the body (`clear_swing_ranges.py`): Rhino front roots
  max 0.9, rear roots 0.85, Panther shoulders min -0.25, Forge shoulders min -0.05 rad. Contact probe and golden
  fixtures regenerated (664 of 1,152 cases touch). Limb-against-limb pairs at combined extremes (10, 34, 35) are left to
  the animation and listed for the design team.
- 2026-12-11: **Design rulings for the first playable build** (cover note `roster/07_DESIGN_TEAM_PACK_2026-12-11.md`,
  match plan `ML2100_FIRST_PLAYABLE_MATCH.md`; design pack built by `robots/build_design_pack.py`). Roster for the first
  build: Rhino Bastion, Panther Wraith, Forge Ape. Rhino's split hull approved for blockout; narrowed limits, current
  crouch depths and timing bands used; a move that loses range is revised before a limit is widened; Forge `C2`, `cC1`,
  `cC2` to be playtested and one kick redesigned if two serve the same role. Guard class stays per hitbox; Bulwark
  resolves the first contacting frame once per defender and impact, ties go to authored hitbox order, mixed-class
  overlaps are surfaced for review. Projectiles: one pool of 6 charges shared by all eligible weapons, 1 s recovery
  per charge, empty pool rejects the shot, weapon swaps keep counts and timers. Dedicated Explosive and Energy damage
  categories deferred (the explosive and continuous-energy restrictions still apply); final armour and exposure
  values deferred. First match plan: flat Earth arena at 1 g and 1 atm, a 100-point test integrity pool, 60 s rounds,
  12 scored rounds per session, Bulwark and Forge drills; it reads interactions and cannot establish balance. Still
  open: roster beyond the first three, armour and exposure, multi-axis joints, height/feet span/arm reach definitions,
  final timings and crouch depths, dev and QA owners, moves to drop or rename.
- 2026-12-11: **Headless test build for the first playable match: `robots/fight_sim.py`** (tests in `test_fight_sim.py`,
  19 passing). Python, deterministic, 60 Hz, reads the draft rigs and moves, no rendering. Implements the 100-point
  integrity pool, the 3,600-tick round with timeout and double-KO draws, mirrored spawn (header records spawn distance,
  arena bounds, build id), the shared 6-charge projectile pool (60 ticks per charge, empty pool rejects, weapon swaps keep
  timers, one pool per mecha), one resolution per defender and impact with a 4-sample sub-frame sweep, the authored-order
  same-frame tie-break with a `mixed_class_overlap` event, per-hitbox guard, and a JSON event log whose SHA-256 digest a
  saved replay must reproduce (`fight_sim.py demo`, `fight_sim.py replay <file>`). The explorer found no other fight
  simulation in the repo (the C sandbox hardcodes its moves and has no pool, timer or replay), so this is the first
  place the rulings exist as code. Placeholders the rulings did not fix, all in `RULES`: guard blocks high and mid
  standing and low and mid crouching, walk speed 2.0 m/s, no jump or air stance, no hitstun or knockback, move travel
  applied at move end, grabs resolved like other hitboxes. **First finding:** Rhino's Bulwark slam produces a mixed-class
  overlap with a static defender. On the first contacting sub-frame (20.25) the ram (high) and both forelimbs (low)
  touch a crouching Forge at gaps up to 0.75 m, and the mirror-match Rhino at gaps up to 0.5 m; the ram is first in
  authored order so the high class decides, a crouching guard (blocks low and mid) fails and a standing guard blocks it,
  although the forelimbs visibly hit low. Against Panther only the ram touches (its body is narrower than the
  forelimb spacing). This is the case the Bulwark drill should start with. Not yet in the sim: four-button input as the
  engine will see it (R24), jump and air moves, grab contacts, projectile flight and damage, a human or scripted pilot
  layer, hitstun; the C prototype does not use it yet.
- 2026-12-11: **Pilot input layer: `robots/pilot.py`** (tests in `test_pilot.py`; 36 tests pass with the sim's). One
  shared control scheme for every mecha: S1, S2, C1, C2, forward, back (relative to facing), crouch, jump, guard.
  Strikes and jump act on the press; a strike pressed while busy is buffered for 4 ticks (placeholder; 0 turns it
  off) and is dropped if guard is held; jump is passed to the sim, which logs `input_unsupported`; special moves use a
  `special:<move id>` key until the input sequences exist (R24). Pilots: scripted drills (`start[-end] keys` per tick),
  recorded key sets, deterministic seeded bots (`pressure`, `poker`, `guarder`) and a Windows keyboard pilot (a terminal
  reports key presses only, so movement, crouch and guard count as held for 10 ticks and refresh on repeat). `play_round`
  returns a replay that `pilot.py verify` re-runs and checks against the log digest. The real-time `play` mode is
  written but has not been run by a person yet. A scripted Bulwark drill against a crouching Forge reproduces the
  mixed-class overlap in a test.
  Run it with `scripts/run-fightsim.ps1` (modes Play, Bots, Script, Verify, Test; replays go to the git-ignored
  `project/dist/fightsim/`; the Bulwark drill scripts are in `robots/drills/`).
  **Game window: `robots/viewer.py`** (tests in `test_viewer.py`; 73 tests pass in all). Tk side view of both mechas: hurtbox
  parts in the current pose, live hitboxes as rings coloured by guard class, pushboxes, integrity bars, timer, projectile
  charges, guard and crouch state, an event ticker. Real key-down and key-up events; P or Space pauses; `watch` replays a
  saved round (step and speed keys); `shot` renders any replay tick to a PNG. The old prototype viewer cannot show these
  matches (it draws only Jaguar and Shadow from compiled-in meshes and reads OpenOMF trace CSVs); choice made
  2026-12-11: a small separate window, not changes to the C prototype.
  Readability pass after the first look (Rhino's blockout, a 4 m hull box with a small head, was hard to read): the
  striking fighter is drawn on top, limbs and the ram horn are tapered shapes, the parts a move strikes with are outlined in
  gold for the whole move, the move phase is shown (startup n/m, ACTIVE, recovery), the struck part is outlined in white
  and a floating marker shows `-1` or `BLOCKED` with the move, guard class and part for 45 ticks. The model itself is still
  the draft blockout; a better Rhino belongs to the blockout style brief (awaiting approval), not to the viewer.
  Second look: no head movement. Cause in the data: the neck is one pitch joint and the level head reaches furthest, so the
  pose search chose no motion for seven Rhino ram moves (S2, cS2, cC2, aS2, aC2, GRAB, SP2). `author_three_mechas.py`
  now takes an authored head nod per ram move (`NOD(strike, wind)`: neck wind-up at half of startup, strike angle at the
  end of startup, checked against the neck limits, the height band and self-collision). Reach changed 0.02 to 0.10 m;
  contact matrix (655 of 1,152 touch), golden fixtures, move tables and the design pack rebuilt.

- 2026-12-11 viewer look polish (`robots/viewer.py` only, no data change): gradient backdrop, floor highlight, fighter
  shadows, lit top edges on boxes, impact bursts (red hit, green guard, 12 ticks), health bars with tick marks, round
  charge pips, timer pill, floor gap dimension line, ticker panel. 76 tests pass.

## Phase 0: decisions and spikes (2026-11-09 to 2026-11-20)

| Task | Output |
| --- | --- |
| Rights: the Discord rights export and sources are logged in `RIGHTS.md` and `rights_sources/`. No permission request (R13 dropped 2026-11-11); `RIGHTS.md` decision section rewritten for the independent game | Findings logged (done); RIGHTS.md updated |
| Rebrand decisions D1 to D7 in [REBRAND_CHECKLIST.md](REBRAND_CHECKLIST.md) (R22): title chosen (*Mecha Link 2100*); clear it (USPTO, WIPO, Steam, itch.io, domain, repo), plan the mecha roster (code name `ML2100` decided) | Decisions recorded; title cleared |
| Spike A: read `src/game/` rule code, list what it reads from AF, BK and game state | Done 2026-11-05 |
| Pipeline audit (P0 in `HAR_PIPELINE.md`) | First pass done; finish |
| Reimagined scope and ruleset note (R01): rulesets, which mode uses which, feature tiers | Short note committed; spec update scheduled (R14) |
| Blockout style brief: primitives, bevels, palette per HAR, materials and damage shader, so the blockout ships as a finished look; two reference renders. **Drafted 2026-11-24:** [BLOCKOUT_STYLE_BRIEF.md](BLOCKOUT_STYLE_BRIEF.md), awaiting approval; reference renders not yet made | One-page brief |
| Draft rig schema v0 (P1): units, origin, axes, core chain names, appendage types, sockets, region IDs, tolerances for `har_check` | Draft committed; locked at M1 after R16 |
| Optional Spike B (Remastered harness as reference only) | Notes, only if time allows |

If Spike A had said no-go, the fallback was a rules re-implementation (option D); it said go with conditions.

## Phase 1: pipeline, core skeleton, damage-render spike (2026-11-23 to 2027-01-22, 9 weeks incl. holidays)

Track E (engine): define the data pack format (with a ruleset field) and its validator; lift the rules into
`fightcore`; headless run of a recorded match; a dev-only converter and tick-for-tick parity test against the existing
REC fixtures (output never committed).
Track H (HAR pipeline):
- R16, schema stress test (about two weeks): a design brief per planned robot (`project/robots/_briefs/`), then
  `rig.json` and generated blockouts for the whole planned roster plus the boss, no animation and no mesh, including
  every non-humanoid appendage named in the briefs. Lock rig schema v1 only when every robot fits without special
  cases. This is the main protection against redoing rigs after meshes exist.
- R17, `har_check` v2: coordinate, ground, facing, contact-socket, self-intersection and mesh-quality checks.
- R19: generated-artifact check in CI.
- First new robot to H2: rig v1, generated blockout, mesh importer and skinning path tested on a throwaway mesh, glTF
  loaded at run time.
Track W (writing, R23): setting brief (world, year, organisations, tournament frame, cast list) and a per-file decision
for the Story Pack (rewrite, archive or drop).
Track S (Spike C, about one week): on the first new robot's blockout and on a throwaway mesh of production budget, render all 12 region states, swap parts, and a
particle and transparency stress scene in the Stadium; capture frame times; write the go or no-go against the engine
table. Includes the minimal sorted transparency pass (R05).
Track A (art direction): approve the blockout style; apply it in the blockout generator so every HAR inherits it.
Track R (rights): ledger cleanup, malformed rows fixed, replacement checklist converted to tracked tasks.

## Phase 2: data-free classic duel (2027-01-25 to 2027-03-19, 8 weeks)

- Author the two new robots' move timing, seeded from the 35 Jaguar and Shadow measurements for the roles they take;
  generate their collision masks from the posed blockouts (P6); re-run the measurement checks and record every
  difference from the baseline as a decision (tuning targets set at the start of the phase). This is the `classic`
  ruleset.
- Both new robots through H3 on the blockout first: keyframe authoring with IK, all checks green, baseline differences
  recorded. Only then H4: meshes conformed to the frozen envelopes and skinned, with every check re-run. Region masks
  wait for H5 in Phase 3.
- R18: solid-contact layer (robot against robot, limb against body, arena, self) for the two new robots, with its replay suite.
- Link `fightcore` in-process in `project/prototype`; remove the shared-memory link and the OpenOMF process for release
  builds (keep a dev-only comparison mode).
- Two original arenas (one with a hazard) replace the Stadium placeholder; blockout look reviewed per robot and arena.
- Build gate: fails if any shipped file matches the original data.

## Phase 3: career core (2027-03-22 to 2027-04-30, 6 weeks)

- R02 and R03: region damage model and hit-to-region mapping in `fightcore`, behind the `career` ruleset; `classic`
  parity checks must still pass unchanged.
- R04: the two M2 robots to H5 (region masks, swap parts, procedural blockout damage).
- R06 to R08: repair ladder (full repair, standard patch, fight damaged), insurance, persistent purse,
  insolvency game over (negative after two consecutive matches), minimal sponsor support offers (R11a), lower-bracket fallback; a short bracket
  in a minimal Tournament shell.
- R07: economy simulation before the playtest.
- R15 (gate only): destruction-finisher gate in both rulesets.
- R12: frame-time gate on the worst-case match; fix the minimum PC profile.
- Playtest with three to five players, fighting-game veterans and newcomers. Pass: players choose different repairs for the same
  situation, matches stay enjoyable under damage, no one reports a loss of control, and a player near insolvency sees a
  way out before the career ends. If repair costs make play passive, redesign before any more content.

## Phase 4: clean vertical slice (2027-05-03 to 2027-06-18, 7 weeks)

- Original portraits, backdrops, illustrated frames, menu and battle sounds, music (commission or generate and clear
  terms for each; record in the ledger).
- R10a: one personality profile per opponent for the slice HARs (spec §4.4).
- R20: accessibility assists, after the decision on which ship.
- Arcade live playtest on `classic` with tune-ups; check that stacked tune-ups do not trivialise the boss fights.
- R23: rewrite Ari's route in the new setting, on `classic`, keeping its structure and passing `story_check`. The
  Crystal versus Christian route uses two original pilots and is dropped; a second route is planned in Phase 6.
- Menus, options, key remapping, damage readability in the HUD. Outside playtest by someone who has not seen the build.

## Phase 5: demo roster (2027-06-21 to 2027-09-17, 13 weeks)

Add two HARs per batch through H1 to H5, overlapping batches (H1 to H3 of the next while H4 and H5 of the current are
built). Rigs already exist from R16, so batches start at H2. The old estimate of two to three weeks per HAR is likely
low with damage states and destruction sequences; measure the first HAR of this phase per stage and revise this plan
from the real figures. Controller support, two more arenas, more pilots. Public demo at M5 once the rebrand sweep's
final scan passes.

## Phase 6: full roster and career (2027-09-20 to 2028-01-14, 17 weeks)

Remaining HARs, remaining arenas and hazards, pilot stories and endings, full Tournament career: custom pilot, upgrades,
rankings, named rivals with memory (D06, #4; spec §7 rivals), personality AI with bounded adaptation (R10), sponsors and contracts
(R11), final audio, voice if wanted.

## Phase 7: release candidate (2028-01-17 to 2028-03-17, 9 weeks)

QA across hardware, performance sweep for both looks with the worst-case match, accessibility, localisation if wanted,
crash reporting, installers, final rights review against the ledger, disclaimer in the README, title screen and store
page.

## Task register

The old plan used Phases A to F with task IDs. The IDs stay so earlier notes still resolve; the phases map onto the
milestones above. New tasks for the career layer use R IDs. Priorities: **P0** is needed for the next playable gate or a
safe production decision, **P1** is needed for the complete game, **P2** is an enhancement that can wait. No phase is
done because the code compiles: each gate needs a demonstrated flow, comparison with the baseline where relevant, and a
list of remaining defects. Create one work item per task ID with owner, dependencies, files touched, acceptance
evidence and actual effort.

| Old phase | Now | Old exit gate, in short |
| --- | --- | --- |
| A Baseline (P0) | Done before M0 | Clean build, reference captures, two-HAR move sheet, rights ledger, architecture map |
| B 3D fidelity spike (P0) | Done before M0; gate closed 2026-10-27 | Legible 3D local Stadium match on the fight plane; toolchain decision recorded (option A, see top) |
| C Vertical slice (P0) | M4, with Ari's route as the story segment | Pilot and HAR pick, exchange, fight, recovery, choice, consequence; stable enough to cost a HAR, arena and route |
| D Shared systems (P1) | Phases 3 to 6 | Every mode has a working loop; saves survive a build update; content is added without touching fight code |
| E Content production (P1) | Phases 5 and 6 (M5, M6) | Ten pilots, ten HARs, five arenas, endings, Tournament, all in the coverage matrix |
| F Release candidate (P1) | Phase 7 (M7) | Installable, playable, savable and finishable, with all shipped content cleared |

### Career layer (R tasks)

| ID | Task | Pri | Phase | Acceptance |
| --- | --- | --- | --- | --- |
| R01 | Reimagined scope and ruleset note: `classic` and `career`, mode mapping, feature tiers. **Written 2026-11-24:** [SCOPE_AND_RULESETS.md](SCOPE_AND_RULESETS.md) (committed 2026-11-27, c8ad2ec8; open points in its lines 48-52) | P0 | 0 | Committed; no contradiction with this plan |
| R02 | Region damage model: 4 regions, 3 states, carried between rounds and matches, thresholds and effects as data (table in "Rulesets") | P0 | 3 | Every effect has a HUD signal and a counterplay; validator rejects missing entries |
| R03 | Hit-to-region mapping by the struck part's fixed joint region (approved 2026-11-24; attack height only drives guarding); pre-match scouting of opponent regions. **Spike 2026-11-24:** `robots/region_resolve.py` (forward kinematics, nearest bone, deeper joint wins ties) and `robots/test_region_resolve.py` (8 tests, all pass) show the rule works on the rigs: the six R03 cases below that concern regions pass, and every joint of all 18 rigs resolves to its own region. Not yet possible in the code: the prototype's hit record has only a per-attack constant height (`main.c:248-250`, logged and read back for story scratches only), its live sim checks horizontal reach and a y gap, and the engine's sprite contact point is a screen pixel with no joint. So the resolver needs per-frame joint positions (forward kinematics from `rig.json` plus the pose catalog) and a contact point per attack, or a struck-part field authored per move in the data pack as a fallback. Move height categories live only in binary `.AF` files, not in text data. Open: bone radii, wide torso and pelvis volumes, hits exactly at a joint | P0 | 3 | Same inputs give the same regions in replay; testers can predict where damage goes and aim for a region on purpose. Tests: a low strike on an arms part (lowered Mantis scythe) damages arms and obeys low guard; four arms share one region; eight legs share one region; Raptor Fang tail contact damages legs; hover, roll and slither slow under legs damage; Viper Coil region ids stay fixed while coiling |
| R04 | (HAR_PIPELINE P10) Damage parts per "Damage parts": frame and plates, generated blockout variants, authored mesh plates with inner frame and patch variants, debris, sparks and smoke, both looks | P0 | 1 (spike), 3 | All 12 region states plus patched; no hole when a plate is removed; masks unchanged across states; meets the engine table; readable at fight-camera distance |
| R05 | Sorted transparency pass in the renderer | P0 | 1 | Sparks, smoke and Shadow's trails draw correctly; frame-time gate holds |
| R06 | Repair ladder, insurance, persistent purse (Model A), insolvency game over | P0 | 3 | Each option shown with cost and effect before buying; all repair choices are sometimes rational in playtest; the HUD warns before a match that could end the career |
| R07 | Career economy simulation (scripted careers across skill levels) | P0 | 3 | Expected net winnings positive at default difficulty; measured chance of game over by insolvency after one or two bad fights, with and without sponsor help; recovery without grinding |
| R08 | Fail-forward in Tournament: lower-bracket and qualifier fallback | P1 | 3 | A routine loss never ends the career on its own; only insolvency does |
| R09 | Arcade ruleset: decided 2026-11-07, `classic` with tune-ups | Done | 0 | Recorded here and in `ARCADE_MODE.md`; live run still open |
| R10a | One personality profile per opponent (aggression, range, risk) on `fightcore`, all modes; in `career` the AI pressures the player's damaged regions and protects its own | P1 | 4 | Profiles recognizable without dialogue; difficulty still changes decision quality only |
| R10 | Bounded adaptation to player habits, on top of R10a | P1 | 6 | Profiles recognizable without dialogue; adaptation beats repetitive habits without input reading; players can counter-adapt |
| R11a | Minimal sponsor support: advance, conditioned contract or salvage buyer offered near insolvency | P0 | 3 | Every pilot near insolvency gets at least one disclosed offer; each offer has a visible cost |
| R11 | Full sponsors and contracts with agendas and a refusal path | P1 | 6 | Each offer changes at least two systems; refusal always available |
| R12 | Frame-time capture tool and scripted worst-case match | P0 | 1, then each milestone | p99 and median recorded per look on the minimum PC |
| R13 | Permission request | Dropped 2026-11-11 | — | The independent game ships nothing that needs permission |
| R16 | (HAR_PIPELINE P9) Rig schema stress test: design briefs, `rig.json` and generated blockouts for the planned roster plus the boss, appendages included; lock schema v1. **Progress 2026-11-24:** draft schema v0 ([robots/rig.schema.json](../robots/rig.schema.json)) and validator (`robots/validate_rig.py`); all 17 candidates have a draft rig in `robots/roster_rigs/` and all validate, with placeholder pivots and limits. Schema changes the stress test forced: appendage types `extra_leg`, `wheel`, `shell`; an `axis` on joint limits (snake and core yaw, wheel roll). **Design team seed data received and imported 2026-11-24:** pivots, one axis and range per joint, appendage names and QA tolerances for all 17 (`docs/roster/RIG_DESIGN_TEAM_RESPONSE_2026-11-24.md`, converted by script into `robots/roster_rigs/`; their frame was +X forward, ours is front -z). Proposed, not approved: no sign-off on sizes, pivots and ranges until 3D sketches; one axis per joint is a reduced-DOF rig (a joint may need more axes); armour and exposure are unset; their QA tolerances are geometry checks, not physics tolerances. Still open before the lock: real armour and exposure values, multi-axis joints (shoulders, hips, wings), the decision whether a joint may have several rotation axes, and per-joint review against the existing rigs | P0 | 1 | Every planned robot fits with no special cases; `check_rig` passes |
| R17 | (HAR_PIPELINE P7) `har_check` v2: coordinates, ground contact, facing, contact sockets in hit masks per active frame, generated masks against measurements, self-intersection, mesh quality, deformation | P0 | 1 | Runs headless on both looks; fails on any defect beyond tolerance |
| R18 | (HAR_PIPELINE P12) Solid-contact layer in the viewer: proxies from the blockout, depth separation, IK limb stops, hit-contact placement, foot planting, wall and floor stops | P0 | 2 | Penetration replay suite passes for every move, HAR pair and arena in both looks; at most 0.5 ms per frame; simulation, masks and replays unchanged |
| R19 | (HAR_PIPELINE P11) Generated-artifact check in CI | P0 | 1 | Build fails if a committed generated file differs from regenerated output |
| R15 | Destruction finishers: confirm the original's finisher rules in OpenOMF, implement the last-round and condition gate in both rulesets, HUD indicator, Tournament reward | P1 | 3 (gate), 5 to 6 (sequences per HAR) | Gate never fires outside the last round or below the threshold; AI follows it; `classic` parity checks pass with the flag off |
| R20 | Accessibility assists per spec §8: assist inputs, Story difficulty, readable indicators | P1 | 4 | Assists change input or AI allowance only; ruleset numbers unchanged; tested with newcomers |
| R21 | Archive the Reimagined pitch; move its rules still in force into the spec; rename the spec to `GAME_SPEC.md` | Reopened 2026-11-09 (links and stale spec sections still to fix) | 0 | No doc cites the pitch as a source of rules; no link to the old spec name |
| R22 | Full rebrand: new title, robot, pilot and lore names, replaced assets and data path, notices and credits (checklist in [REBRAND_CHECKLIST.md](REBRAND_CHECKLIST.md)) | P0 for decisions D1 to D7, P1 for the sweep | 0 for decisions; sweep before M5 public demo | Checklist "Done when" met; no old name or original-derived file in a distributed build |
| R23 | Original setting and story: setting brief (world, year, organisations, tournament frame, cast), Story Pack triage (rewrite, archive or drop per file), Ari's route rewritten in the new setting | P0 | 1 (brief, triage), 4 (route) | No original-game place, organisation, character or plot point in `ari.story` or live lore; route passes `story_check` and `story_check walk` |
| R24 | Four-button input and universal grab: S1, S2, C1, C2 in the input path (viewer, shared memory, OpenOMF settings, gamepad), S1 + C1 grab with escape window, the three special-command families, remapping | P0 | 1 (spike), 2 | Every button works standing, crouching and airborne; the grab is escapable and cannot be chained into an unescapable loop; remapping covers all six actions; `classic` parity checks run with the old scheme until the switch |
| R25 | Mecha attribute data: Power, Agility, Resistance (1 to 10, 18 points) per mecha, mapped onto the formulas in `BALANCE.md`; validator for the budget | P0 | 2 | Two contrasting mechas differ visibly in speed, damage and toughness; the mapping and any deviation from the 18-point budget are recorded in the tuning log |
| R26 | Special traits and power subtypes as data and rules: camouflage, counter, flight, modular weapons (fixed move set), energy shield; subtypes acting through stun and component damage only | P1 | 2 (first traits), 5 to 6 (rest) | Each trait has a visual signal, a counterplay and a bounded cost; no trait adds a resource or button; flight cannot evade indefinitely |
| R27 | Target regions and anatomy mapping in `rig.json` and `har.json`: four slots per mecha (arms, legs, torso, head) with anatomy names, armour and exposure values. In the schema they are one `target_regions` section (it replaces the earlier separate `regions` and `components`); every joint, root included, belongs to exactly one region, so every part can be targeted. **Stress-test result 2026-11-24 (draft rigs, 17 candidates):** all fit the four slots. The strained cases were decided the same day (see the 2026-11-24 entry in the decision log): Pterosaur Striker wing-forelimbs all arms, Arena Goliath four arms one region, Widow Engineer eight legs one region, Raptor Fang tail in legs, Manta Skimmer, Monowheel Striker and Viper Coil use the generalised legs effect, Viper Coil has a fixed four-way partition | P0 | 1 | Every planned mecha fits the four slots with no special cases (part of R16); the mappings are decided (done); per-mecha production data replaces the placeholder skeletons, pivots, limits and armour and exposure values |
| R28 | Geometry model as data: pushboxes, anatomy-following hurtboxes mapped to the four components, timed hitboxes with class and component, grab contact points, appendage rules, low, high, guard and anti-air coverage per mecha. Prototype first on three bodies at the extremes (small agile, wide low, tall long-reach), then serpent, bird and disc/manta | P0 | 1 (schema, via R16), 2 | No permanent unreachable body, no permanent appendage block, no interpenetration in the replay suite (see R18); every mecha passes the eight geometry tests in the geometry model v0.1 §9; results recorded |
| R29 | Arena gravity and the MUD, if approved (see open decision): per-arena gravity, the descent rule, flight ceiling at standard jump height, tests repeated per gravity | P1 | 2 (decision), 5 | One command set works in every approved gravity; low gravity fights stay readable; flight cannot evade indefinitely; frame-time gate holds |
| R30 | Tournament technical rules as deterministic rules, not penalties: banned explosives and energy beams, projectile and flight limits per the ruling above, enforcement list, per-candidate compliance checklist | P1 | 2 to 3 | Illegal designs fail validation instead of being punished in play; no rule adds a resource or button |
| R31 | Battle callouts: announcer voice cues for long combos (threshold from the combo bounds in `GAME_MECHANICS.md`) and flawless victory (round or match won with no damage taken), fired from `fightcore` events, never from the renderer. Text callout and HUD signal first (extends the inherited combo and "perfect round" text); voice lines only after C08 and the voice-scope decision (`GAME_SPEC.md` §open question on voice) | P2 | 4 (text, cues), 5 to 6 (voice) | Cue fires on the same frame in replay for the same inputs; every cue has a text equivalent and a mute option; no cue changes rules or numbers; `classic` parity checks pass with the flag off |
| R32 | Stage finishers: arena-specific finishing moves (first the falling pit destruction in the Fire Pit arena), triggered by the R15 gate (last round, good-condition threshold), as data per arena with a camera and sound sequence | P1 | 2 (gate reuse, one prototype), 5 to 6 (more arenas) | Never fires outside the R15 gate; AI follows the same gate; sequence is skippable and does not alter match result or save state beyond the finisher flag; `classic` parity checks pass with the flag off; frame-time gate holds |
| R33 | Damage reaction portraits: pilot portrait flashes briefly on the HUD when a fighter takes consecutive hits (threshold and display time as data, shared with the R31 combo bounds), with a reaction frame per portrait (hurt, heavy hurt) and a flash on region state change from R02. Driven by `fightcore` hit events, never by the renderer | P2 | 4 (HUD, first portraits), 5 to 6 (full cast) | Fires on the same frame in replay for the same inputs; never covers the fight plane or the HUD signals for regions, stun or grab escape; can be turned off; every pilot has the reaction frames; no rule or number changes, `classic` parity checks pass with the flag off |
| R14 | Update the spec, `FEATURES.md`, `CORE_LOOP.md`, `ARCADE_MODE.md` | Reopened 2026-11-09 (docs lag the plan). **Sweep 2026-11-24:** audit of the spec, FEATURES, CORE_LOOP, ARCADE_MODE, READMEs and ASSET_LEDGER found the core rules consistent; clear contradictions fixed (career finisher clause, superseded #13 reference, dangling caveat, asset ledger row, robots README scope, original-sprite reference wording, private-placeholder labels on the original-derived READMEs). Open decisions: whether Arcade tune-ups are a documented exception to "classic changes only through documented tuning" (ARCADE_MODE vs GAME_SPEC lines 24-25 and 354); whether the finisher "good condition" threshold is shown as provisional (DEVPLAN says proposed, to tune). Legacy names stay until R22/R23 | 0 | No doc contradicts this plan; re-check at M1 |

### Phases A and B (done)

Task-level status was not re-audited. The recorded outcomes are in "Done before M0". Open carry-overs:

| ID | Task | Status |
| --- | --- | --- |
| A02 | Run the source unit tests, record failures apart from 3D work | Open |
| A03 | Reference captures (Jaguar vs Shadow, Stadium plus one hazard arena); a visible human-played reference match | Replayable source-driven match recorded; human-played match open |
| A06 | Asset inventory and provenance ledger | Open, tracked under Rights in Phase 1 |
| A07 | Human playtest protocol with fighting-game players | Open; the Phase 3 and Phase 4 playtests reuse it |
| B07 | Fidelity report and prioritized defect list | Match review done 2026-10-27; the live playtest of readability is open |
| B08 | Production toolchain decision | **Decided 2026-10-15**: option A. Presentation layer re-checked by Spike C at M1 |

### Phase C (M4)

| ID | Task | Where it lands |
| --- | --- | --- |
| C01 | Complete combat for the two M2 robots: move lists, stun, combos, knockdowns, rounds, timeouts, finish | Phase 2, on `fightcore` and authored data |
| C02 | Original hazard arena with a visible cue and a replayable timing test | Phase 2 (second arena) |
| C03 | Slice-quality models, rigs, animations, effects, HUD, one arena treatment; players new to the robots tell them apart and name their roles unlabelled, and none reads as a robot from another game | Phases 1 to 3 |
| C04 | Pilot selection independent of HAR selection | Done in the selection screen; the story recommends a pairing without locking it |
| C05 | Data-driven scene runner (portraits, dialogue, choices, skip and log); invalid references reported | Done (`story_check`) |
| C06 | Story sequence: pre-fight exchange, match, recovery, evidence choice, consequence; choices persist through save and load | Ari's route built; save persistence and the live playtest open |
| C07 | One polished anime-style sequence and one short in-engine HAR sequence, skippable and replayable | Phase 4 |
| C08 | Combat sound cues, music, dialogue timing, audio controls; block, hit, stun, hazard, region damage and victory distinguishable without the HUD | Phase 4 |
| C09 | End-to-end playtests; frame pacing and input latency on a real target PC | Phase 4 outside playtest |

After the slice, measure real time for one HAR (with damage states), one arena, one character sequence and one route
segment, then forecast the rest and reconcile it with capacity before authoring the full roster.

### Phase D: shared systems (P1)

| ID | Task | Acceptance |
| --- | --- | --- |
| D01 | Versioned schemas for HAR moves and hooks (four buttons, grab, special families), mecha attributes and traits, pilot stats, hazards, rulesets, region damage, dialogue, scene timing, ending flags | Malformed entries fail with useful errors |
| D02 | Versioned saves for story, Tournament (purse, owned HARs, upgrades, carried damage), controls and settings, with migration tests | An older save loads after a schema change or fails safely with a message |
| D03 | Training mode: move list, input history, dummy settings, hitbox, stun and region display, recording playback | A player can practice one special and see why it missed |
| D04 | Arcade ladder (done for Ari); local Versus moved to "Later decisions" | Matches run without entering Story or Tournament |
| D05 | Tournament: pilot creation, budget, owned HARs, ranked events, payouts, repairs, training, upgrades, ranking, all under Model A | One short bracket (M3), then a full career (M6), can be won, spent, saved and continued; every price and stat change shown before purchase |
| D06 | Named rivals with memory; three event templates (ranked bracket, challenge, contract); short rivalry beats | Rival state changes on repeat fights; rank does not need easy-event farming |
| D07 | Settings and accessibility: remap, text scale, subtitles and log, reduced flashes, shake and particles, audio mix, graphics scale, scene skip | Settings persist and work on keyboard and gamepad; all story text stays available |
| D08 | Content checks and a smoke suite for every mode entry and exit, save and load, one representative fight per ruleset | Invalid content is caught before a build is shared |

### Phase E: content rules (P1)

- **Per HAR:** follow stages H1 to H5 ("HAR production pipeline"), then effects and sound, AI tuning, review. Done means every
  source-defining move is represented, has documented inputs and timings, shows in training and AI, works on both
  rulesets, shows all damage states in both looks, passes `har_check` at H5, has a derivation log, and no major camera or hitbox ambiguity remains. The story
  boss follows once the normal roster works, with explicit, learnable rules.
- **Per arena:** gameplay bounds and hazard, readable blockout, art and lighting, cue and audio, playtest.
- **Per route:** lock the shared timeline of the new setting first. Done means the pilot can finish the campaign, every
  required scene and match has a fallback for any legal robot, choices are saved and reflected later, and a
  pilot-specific ending plays. Story stays on `classic`. Build reusable portrait poses before commissioning unique
  shots; keep full animation for the opening, key revelations, the boss and a few endings. Romance and
  fanservice stay limited to established adult characters and voluntary scenes.
- **Tournament and audio:** several spending strategies must reach the top rank without repeating low-level fights, and
  the economy simulation (R07) is re-run after every price or reward change. Add voice only after text and timing are
  stable.

### Phase F: release evidence (P1)

| ID | Task | Evidence |
| --- | --- | --- |
| F01 | Full combat regression on both rulesets: input traces, replays, all moves, all hazards, all region states, all pilot stat combinations | No reproducible winner, health or region desync; no unreadable move |
| F02 | Story and Tournament walkthroughs on clean profiles and upgraded saves | Every route ends; purchases, repairs, carried damage, rank and choices persist |
| F03 | Performance and hardware sweep on minimum and recommended PCs with the worst-case match | Frame pacing, input latency and load times measured per look |
| F04 | Accessibility, controller and UX pass with fighting-game newcomers and veterans | Subtitles, remaps, skip, log and reduced effects work throughout |
| F05 | Content and legal audit; packaging | Ledger complete; only approved data and licensed material ship |
| F06 | Crash and telemetry policy, bug triage, release notes, support plan | A shippable build and a known-issues list |

## Parallel tracks, always on

| Track | Standing rule |
| --- | --- |
| Rights | Every new asset gets a ledger row with origin and terms on the day it enters; nothing from the originals is committed |
| Parity | After any rules or data change, re-run the measurement and replay checks on `classic` |
| Performance | After any renderer, effect or HAR asset change, re-run the worst-case match and record frame times |
| Two looks | A HAR or arena is not done until both looks pass review and `har_check`, damage states included |
| Freeze discipline | No work on a layer whose source is not frozen; changes to frozen layers go through a change request and re-run later checks |
| Docs | Update this plan at each milestone |

## Evidence to keep

| Evidence | Created | Purpose |
| --- | --- | --- |
| Clean build record ([BASELINE.md](verification/BASELINE.md)) | Phase 0 and each release build | Setup quirks cannot mask project failures |
| Original-match reference captures | Baseline; updated only if source settings change | Anchor movement, moves, camera and hazards |
| Input and replay fixtures (with ruleset ID) | Phase 1 on | Reproduce combat changes and regressions |
| Frame-time captures | Phase 1 on, each milestone | Hold the 60 fps target as features land |
| Economy simulation reports | Phase 3 on, after each balance change | Catch spirals and runaway wealth before players do |
| Human playtest notes | Each playable gate | Catch feel, readability and passivity problems headless tests miss |
| Coverage matrix | M4 on | Track each pilot, HAR, damage state, arena, mode, route, move and scene |
| Asset ledger | Always | Separate local reference data from shippable content |
| Decision records | Spikes and scope reviews | Keep the reasons for engine, art, input, ruleset and balance choices |

Automated tests target rules that can regress silently: move legality, collision and damage order, region assignment,
hazard timing, save migration, content references and replay reproduction. A passing self-test does not prove a good
fighting game, so also review captured frames and live play.

## Rights checkpoint

Current position (2026-11-11): an **independent game**. No distributed build contains a title, name, character, robot
design, setting, story, text, art, music or sound from One Must Fall 2097, Battlegrounds or their owners (spec §12).
Mechanics are re-authored as the project's own data. OpenOMF's MIT code may be used with its notice for as long as the
scaffold stays. Free-only and no monetization remain the owner's choice; no permission request is planned (R13 dropped).
History: a fan project keeping the original names (2026-11-05), superseded by the full rebrand (2026-11-10), widened to
an independent game (2026-11-11). Research and sources are in [RIGHTS.md](RIGHTS.md). The local `OMF2097` folder is a
private development placeholder, never shipped. The [asset ledger](ASSET_LEDGER.md) holds the provenance list. Patent
concerns about mechanics are unverified (spec §12); get advice before shipping a system close to a known patent.

## Biggest risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| Region damage makes play passive or feels unfair | Career layer fails its purpose | M3 playtest gate before more content; fairness rules in R02; redesign before scaling |
| Model A spiral (poor results lead to worse equipment and more losses), ending in an insolvency game over | Players lose long careers to a bad streak and quit | Economy simulation (R07), repair ladder with cheap options, insurance, sponsor support from M3 (R11a), lower-bracket fallback, a warning before any match that could end the career |
| Two rulesets double balance work | Slower tuning, drift between modes | Shared move data; `career` only adds systems on top; parity checks run on `classic` after every change |
| C renderer cannot meet the frame budget with damage effects | Late engine change | Spike C at M1, before content; fallback is moving presentation only |
| Damage states raise per-HAR cost | Roster dates slip | Measure the first HAR of Phase 5; packed masks and few swap parts; `har_check` automation |
| Spike A finds the rules tied to AF structures | M1 slips about six weeks | Option D fallback (Spike A said go with conditions) |
| Placeholder names or original-derived files leak into a public build, screenshot or trailer | The game reads as a fan project; rights exposure | Placeholders are dev-only (checklist "Placeholders"); release data gate; final old-name scan at M5 |
| New robots stay too close to the originals they replace | Likeness claim; the game reads as a reskin | Design briefs and derivation logs; silhouette test against the originals; some robots wholly new (checklist derivation rule) |
| The chosen title is not cleared, or collides with an existing mark | A second rename, wasted sweep | Clear the title (checklist D1) before Phase 1 renames; keep the code name separate from the title |
| The story rewrite is large (266-scene route, hundreds of lore files tied to the original setting) | The M4 slice slips | Setting brief first (R23); rewrite Ari's route only; archive or drop the rest of the Story Pack instead of rewriting it |
| Replacement robots and characters are built after the originals | Meshes, keyframes and data authored twice | Author the M2 data pack and H4 art for the replacement robots, not Jaguar and Shadow; use the originals only for private parity measurement; original concept art, not original sprites, as the source for redesigns |
| The rebrand sweep is large (hundreds of files, the Story Pack, art tools) | Phase 1 and the demo slip | Rename code and build first, in small commits; archive or drop Story Pack files instead of rewriting all of them; final scan at M5 |
| Authored data for the new robots feels worse than the baseline | Rework in Phase 2 | Set tuning targets first; keep the dev-only comparison mode until M2; record every difference with its reason |
| Two looks double the art work | Roster dates slip | Blockout generated from the rig, not modelled; one skeleton and one set of keyframes for both looks |
| Rig schema changes after meshes exist | Meshes, skinning and keyframes redone | All-HAR schema stress test (R16) before lock; freeze gates H1 to H5 |
| Non-humanoid limbs break collisions or replays | Unfair hits, desyncs | Gameplay appendages are included in the generated masks; cosmetic ones are deterministic per tick and never touch hitboxes |
| Visual and gameplay collisions disagree | Hits look like misses or ghosts | Contact-socket checks per active frame in both looks (R17) |
| Single developer capacity | All dates slip | Re-plan at each milestone; M3 (career core) and M5 (demo) are safe stopping points |
| Free camera or 3D rotation makes inputs feel wrong | Crossovers and corner fights confuse playtesters | Locked fight plane and facing rule; cinematic camera only in noninteractive moments |
| Damage visuals hide startup tells or silhouettes | Fights become hard to read | Readability review per HAR with damage states on; reduced-effects setting |
| Ten HARs and ten routes exceed capacity | Measured throughput exceeds available time | Re-plan batches from real costs; make any scope cut explicit |
| Story scenes interrupt match rhythm | Frequent skipping between fights | Short routine scenes, all skippable, a log, animation only for major turns |
| Local build works on one machine only | A clean build cannot be reproduced | Stabilise the toolchain and build script first; test a second machine at each gate |

## Next three actions

Updated 2026-12-10. Done since the last list: the scope and ruleset note (R01), the R14 doc sweep (two decisions
left), rig schema v0 and the 17 draft rigs, the blockout style brief, the three-mecha data package and the questions
to the design team (`roster/05_CANDIDATE_ISSUES_FOR_DESIGN_TEAM.md`, `roster/06_THREE_MECHA_DATA_PACKAGE.md`).

1. Still needed from the design team (the 2026-12-11 rulings settled the first three mechas, the Explosive/Energy
   deferral and the data package questions 1 to 4 for the first build): keep or cut for the other 14 candidates,
   armour and exposure values, multi-axis joints, the height/feet span/arm reach definitions, and moves to drop or
   rename. R16, R25, R27 and R28 wait on them. Run the title clearance for *Mecha Link 2100* (D1) and the names
   clearance (D10) for R22.
2. Send the G1 results to the design team: the narrowed forward-swing limits and the split Rhino hull (question 2 of
   the data package). Gate G1 passes for the authored motion as of 2026-12-10.
3. Start the P0 engineering tasks that wait on no decision (R02 to R07, R11a, R12, R17 to R19); R03 needs only bone
   radii and torso volumes.

Still open from before: the live playtest of Ari's route (`run-story-ari.ps1`) and of the Arcade ladder.

## References

- [Game specification](GAME_SPEC.md)
- [Rebrand checklist](REBRAND_CHECKLIST.md) and [rights research](RIGHTS.md)
- [OpenOMF repository](https://github.com/omf2097/openomf) (the scaffold)
- [Reimagined design pitch v0.3](_archive/omf-reimagined-design-pitch-v0.3.md) (archived, history only)
- [Story treatment v2](lore/LORE_v2.md) (set in the original game's world; source of themes only until R23 replaces it)
- [Original game reference](OMF2097/OMF2097_REFERENCE.md) (dev-only, for mechanical comparison)
