#!/usr/bin/env python3
"""Build the design-team pack: a folder and a zip with the docs, data and tools for the three draft mechas (2026-12-11).

The pack keeps the repository layout (robots/..., docs/...), so every script runs unchanged from the pack folder. The
cover note is docs/roster/07_DESIGN_TEAM_PACK_*.md and becomes 00_START_HERE.md. Files are copied as they are; nothing is
rewritten. A MANIFEST.txt lists every file with its SHA-256. The script refuses to build if a file is missing or if a
file mentions a private marker (an e-mail address or a local user path).

Usage: python robots/build_design_pack.py [--date 2026-12-11]      writes dist/ML2100_design_team_pack_<date>/ and .zip
"""
import hashlib
import re
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
SLUGS = ["rhino_bastion", "panther_wraith", "forge_ape"]

DOCS = [
    ("docs/roster/06_THREE_MECHA_DATA_PACKAGE.md", "docs/06_THREE_MECHA_DATA_PACKAGE.md"),
    ("docs/roster/05_CANDIDATE_ISSUES_FOR_DESIGN_TEAM.md", "docs/05_CANDIDATE_ISSUES_FOR_DESIGN_TEAM.md"),
    ("docs/roster/PLAYTEST_RHINO_PANTHER_FORGE.md", "docs/PLAYTEST_RHINO_PANTHER_FORGE.md"),
    ("docs/ML2100_FIRST_PLAYABLE_MATCH.md", "docs/ML2100_FIRST_PLAYABLE_MATCH.md"),
    ("docs/RIG_SCHEMA_DESIGN_TEAM.md", "docs/RIG_SCHEMA_DESIGN_TEAM.md"),
    ("docs/BLOCKOUT_STYLE_BRIEF.md", "docs/BLOCKOUT_STYLE_BRIEF.md"),
]
TOOLS = ["region_resolve.py", "move_frames.py", "contact_probe.py", "self_collision.py", "clear_swing_ranges.py",
         "validate_moves.py", "author_three_mechas.py", "export_blockout.py",
         "test_moves.py", "test_contact.py", "test_self_collision.py"]
PRIVATE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+|[A-Za-z]:[\\/]+Users[\\/]|/Users/\w+", re.I)


def file_list(date):
    cover = sorted((PROJECT / "docs" / "roster").glob(f"07_DESIGN_TEAM_PACK_{date}.md"))
    if not cover:
        raise SystemExit(f"missing docs/roster/07_DESIGN_TEAM_PACK_{date}.md")
    files = [(cover[0], "00_START_HERE.md")]
    files += [(PROJECT / src, dst) for src, dst in DOCS]
    files.append((HERE / "rig.schema.json", "robots/rig.schema.json"))
    for s in SLUGS:
        files += [(HERE / "roster_rigs" / f"{s}.rig.json", f"robots/roster_rigs/{s}.rig.json"),
                  (HERE / "roster_moves" / f"{s}.moves.json", f"robots/roster_moves/{s}.moves.json"),
                  (HERE / "roster_meshes" / f"{s}-blockout.gltf", f"robots/roster_meshes/{s}-blockout.gltf")]
    for n in ("contact_matrix_3d.csv", "golden_fixtures.json", "self_collision.csv"):
        files.append((HERE / "roster_moves" / n, f"robots/roster_moves/{n}"))
    files += [(HERE / t, f"robots/{t}") for t in TOOLS]
    return files


def main(argv):
    date = argv[argv.index("--date") + 1] if "--date" in argv else "2026-12-11"
    files = file_list(date)
    problems = [str(src) for src, _ in files if not src.is_file()]
    if problems:
        raise SystemExit("missing files:\n  " + "\n  ".join(problems))
    for src, dst in files:
        if src.suffix in (".md", ".py", ".json", ".csv", ".gltf"):
            hit = PRIVATE.search(src.read_text(encoding="utf-8", errors="replace"))
            if hit:
                raise SystemExit(f"{src.name}: private marker {hit.group(0)!r}; remove it before building the pack")
    name = f"ML2100_design_team_pack_{date}"
    out = PROJECT / "dist" / name
    if out.exists():
        shutil.rmtree(out)
    manifest = []
    for src, dst in files:
        target = out / dst
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)
        manifest.append(f"{hashlib.sha256(target.read_bytes()).hexdigest()}  {dst}")
    (out / "MANIFEST.txt").write_text("\n".join(manifest) + "\n", encoding="utf-8")
    zpath = out.parent / f"{name}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                z.write(f, f"{name}/{f.relative_to(out).as_posix()}")
    print(f"{len(files)} files + MANIFEST.txt -> {out.relative_to(PROJECT)} and {zpath.relative_to(PROJECT)} ({zpath.stat().st_size // 1024} KiB)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
