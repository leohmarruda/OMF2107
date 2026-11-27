# Mecha Link 2100: blockout style brief

Draft 2026-11-24, revised 2026-11-26 (edge lines, cylinder and sphere primitives), **proposed, awaiting approval** (Track A in `DEVPLAN.md`). One page for the blockout look, so every mecha generated from a rig inherits it. The blockout ships as a finished look, equal to the mesh look (`ENGINE_PATHS.md`). Facts about today's generator come from `robots/jaguar/blockout/build.py`, `robots/build_rigged.py` and `prototype/main.c`; everything marked **Proposal** is a decision for you.

## 1. Where it stands

Today's blockouts are flat-coloured, faceted low-poly silhouettes: Jaguar 48 parts and 608 triangles, Shadow 99 parts and 1,160. No bevels, no normals in the files, no textures, no emissive, no edge lines or outlines, and no true cylinders or spheres (round parts are 6-sided segments). Shading happens only in the prototype viewer (per-triangle normal, key, fill, sky and rim light, hit flash). There is no damage shader, no swap parts and no 3D maintenance masks (the `maintenance_<har>` masks are 2D hangar art).

## 2. Look

**Proposal (revised 2026-11-26): faceted flat shading with visible edge lines.** Hard facets, no smoothing, no textures, plus drawn edge lines so every plate and joint reads as a constructed technical model. Read comes from silhouette, value, edge lines and one accent colour. Reasons: flat shading is what exists and is cheap to generate from a rig; edge lines add definition without textures or bevels and help keep startup tells legible.

- **Edge lines:** two kinds, drawn by the viewer as a render pass, not baked into the glTF.
  - *Silhouette outline:* a thin line around the outer shape of each mecha, so the pose reads against any arena.
  - *Crease lines:* a line on every edge where neighbouring faces meet at more than a set angle (starting value 30 degrees), plus every plate boundary. Smooth-looking curved parts (cylinders, spheres) show a line only at their rims and seams, not on every facet.
  - *Colour and weight:* lines use the `joint` role colour, slightly darkened, at a constant screen width (about 1.5 px at 1080p, to be tuned) so they do not thicken up close or vanish at range. The silhouette line may be a little heavier than creases.
  - *Rules:* edge lines never hide or move a startup tell, hurt box or hit box, and never replace the accent colour. They are part of the finished blockout look, not a debug overlay, and can be switched off for frame-time comparison.
  - *Cost:* a second draw pass and extra line geometry per mecha. This must be measured in the Spike C frame-time numbers and the R12 capture tool before the look is locked.
- **Bevels:** still no geometric bevels. Edge lines now carry the edge definition that the lighter trim colour on plate edges did before; the trim colour stays as a value cue.
- **Primitives today:** box, tapered box, 6-sided limb segment, extruded plate, thin slab, side-profile extrusion, convex-hull head, square pyramid spike.
- **Primitives to add for the 17 candidates:**
  - *Cylinder:* a general cylinder with its own radius, length and segment count (8 by default, up to 12 for large wheels), with optional caps and a taper for cones and tubes. Used for limb segments, hydraulics, thrusters, barrels, wheels and rings (Monowheel Striker), and joint housings. It replaces the fixed 6-sided limb segment where a rounder shape is wanted.
  - *Sphere:* a low-poly faceted sphere (an icosphere with 1 or 2 subdivisions, about 80 to 320 triangles) and a hemisphere for domes (Siege Scarab shell). Used for ball joints, shoulders, sensor heads and shells. The rig can set a segment count per part so large visible spheres can be richer than hidden joints.
  - Thin wing plate (Falcon, Manta, Pterosaur fins and wings), and a repeating segment for chains (Viper Coil, tails).
  - Each is a generator function, not hand-modelled. Segment counts stay low so the facets, and with them the edge lines, stay visible and the faceted look holds.

## 3. Palette

Three value roles plus one accent, assigned per mecha:

| Role | Use | Today |
|---|---|---|
| Body | Main armour, about 60% of the surface | `satin_silver` #B2BEC7 |
| Trim | Plate edges, highlights | `bright_edge` #CFD9DE |
| Joint | Joints, undersides, gaps | `dark_joint` #1E262D |
| Rib | Mechanical ribs and inner structure | #434A50 (Shadow, inline, not yet a named constant) |
| Accent | One saturated colour per mecha: eyes, the striking limb, emitters | Jaguar #23E543 |

**Proposal:** every mecha gets exactly one accent hue, spaced so no two mechas in the roster share one, and chosen to stay apart under the common colour-vision deficiencies. The accent sits on the part that attacks, so it doubles as a tell. Accents are assigned when each mecha's design brief is written, not now. The rib colour becomes a named palette role.

## 4. Materials

One material per palette role, named by role (`body`, `trim`, `joint`, `rib`, `accent`). **Proposal:** metallic 0.35 and roughness 0.7 for all roles (today the static export says 0.7 and the rigged export 0.72; pick 0.7). Double-sided only for thin plates. No emissive in the base look; emissive is reserved for state effects.

## 5. Lighting

The prototype's `stage_light` (key, fill, sky, rim) is the canonical look. The software rasteriser in `build.py` renders flat colour with no lighting, so reference renders should come from the viewer, not from it.

## 6. Damage states

Four components, three states each, driven by simulation events (`DEVPLAN.md`, damage state display). The masks line up with the four target regions of the rig, so one mask set serves both.

- **Operational:** base palette.
- **Damaged:** body and trim darken about 15%, a scorch or scratch mask per component.
- **Critical:** about 30% darker, plus a pre-authored swap part (dented or missing plate) for the component. The accent flickers a warning tone.
- **Rules:** damage visuals never change hit or hurt geometry, and a swap part may not remove a startup tell or change the silhouette enough to hide one. All three states are loaded and warmed at match start. They are material parameters plus packed masks, with no runtime mesh cutting.

## 7. Readability and budget

- Each mecha keeps the silhouette cue from the roster matrix (for example Rhino's frontal wedge, Panther's narrow upright body) and the accent on the striking limb.
- **Proposal, triangle budget:** about 1,500 per mecha, up to 3,000 for chain and many-limb bodies (Viper Coil, Widow Engineer, Tripod Core, Titan Atlas). Cylinders and spheres count against it, so their segment counts are the main lever. Edge lines are budgeted separately (extra draw pass, line count per mecha). Both to be checked against the frame-time capture tool (R12).
- Appendage and cosmetic parts follow the rig appendage rules.

## 8. Reference renders

Two are required. The existing PNGs in `robots/jaguar/blockout/` and `robots/shadow/blockout/` are older than the current `build.py` and the glTFs, and came from the flat rasteriser. Plan: after approval, render one Jaguar and one Shadow frame from the viewer with `stage_light`, one operational and one Critical. This would overwrite today's PNGs.

## 9. Open decisions

1. Approve the look (faceted flat shading with visible edge lines, no bevels) or choose another (smooth shading, cel).
2. Approve the edge-line rules: silhouette plus crease lines, 30 degree starting angle, about 1.5 px constant width, `joint` colour.
3. Approve cylinder and sphere as base primitives, with the default segment counts (8 for cylinders, icosphere 1 to 2 subdivisions).
4. Approve one accent hue per mecha as the rule.
5. Confirm the 1,500 and 3,000 triangle budgets and a separate edge-line budget once measured.
6. Say whether the reference renders may overwrite the existing PNGs. They must show the edge lines, so they come from the viewer with the edge pass on.
7. The two glTF exports disagree on materials and the rigged glTFs predate the last `build.py` edit, so they may be stale; they should be regenerated after approval.
