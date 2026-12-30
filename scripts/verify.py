#!/usr/bin/env python3
"""Check asset provenance offline and optionally audit a pair from marrow pack."""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod"
REF = "e36293a76d26f2bf5bf535e8483b8e505a890f59"
SOURCE = f"https://github.com/Direwolf20-MC/MiningGadgets/blob/{REF}/"
TABLE = "assets/mininggadgets/models/block/modificationtable.json"
ENGLISH = "assets/mininggadgets/lang/en_us.json"
UPSTREAM = "LICENSE-UPSTREAM"


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


def read_table(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    result = {entry["filename"]: entry for entry in rows}
    require(len(result) == len(rows), f"Duplicate entries in {name}")
    return result


def check_original(name, row, data):
    digest = hashlib.sha256(data).hexdigest()
    require(digest == row["sha256"], f"Unexpected SHA-256 for {name}")
    blob = b"blob %d\0" % len(data) + data
    require(
        hashlib.sha1(blob, usedforsecurity=False).hexdigest() == row["git_blob"],
        f"Wrong Git blob for {name}",
    )


def check_table(original):
    model = json.loads(original)
    for index, face in [(1, "up"), (1, "down"), (3, "down"), (4, "down"), (5, "down")]:
        deleted = model["elements"][index]["faces"].pop(face)
        require(deleted["texture"] == "#missing", "Removed a textured face")
    require(model == json.loads((MOD / TABLE).read_bytes()), "Other table model changes found")


def audit(inputs):
    manifest = read_table("SOURCE.tsv")
    omitted = read_table("docs/unused.tsv")
    edits = read_table("docs/derived.tsv")
    require(len(manifest) == 152 and len(omitted) == 16, "Unexpected inventory size")
    require(omitted.keys() <= manifest.keys(), "Unknown exclusion")
    require(set(edits) == {TABLE}, "Only the table model may be adapted")
    expected = (set(manifest) - set(omitted) - {UPSTREAM}) | {ENGLISH}
    motion = "data/minecraft/tags/block/blocks_motion_no_leaves.json"
    expected.add(motion)
    require(json.loads((MOD / motion).read_text()) ==
            {"replace": False, "values": ["mininggadgets:modificationtable"]},
            "Only the Modification Table should block the heightmap")
    assets = {
        p.relative_to(MOD).as_posix()
        for d in ["assets", "data"]
        for p in (MOD / d).rglob("*")
        if p.is_file()
    }
    require(assets == expected, f"Unexpected or missing resources {assets ^ expected}")
    for name, row in manifest.items():
        require(
            name == UPSTREAM
            or re.fullmatch(r"(?:assets|data)/mininggadgets/[a-zA-Z0-9_./-]+", name),
            f"Unexpected path {name}",
        )
        require(".." not in name and row["source"].startswith(SOURCE), f"Invalid origin {name}")
        require(row["project"] == "351748" and row["file"] == "8417455", f"Unexpected file {name}")
        if inputs:
            raw = (inputs / name).read_bytes()
            check_original(name, row, raw)
            if name == TABLE:
                check_table(raw)
        if name in omitted:
            require(not (MOD / name).exists(), f"Unused file found {name}")
            continue
        stored = (MOD / name).read_bytes()
        if name in edits:
            require(row["sha256"] == edits[name]["source_sha256"], f"Unknown source {name}")
            require(
                hashlib.sha256(stored).hexdigest() == edits[name]["derived_sha256"],
                f"Unapproved change to {name}",
            )
        else:
            check_original(name, row, stored)
    require(
        (MOD / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes(), "Port license mismatch"
    )
    for name in expected:
        if name.endswith((".json", ".mcmeta")):
            json.loads((MOD / name).read_bytes())
    require(
        len(list((MOD / "data/mininggadgets/recipe").glob("*.json"))) == 27, "Expected 27 recipes"
    )
    counts = Counter(Path(name).suffix for name in assets)
    require(counts[".png"] == 38, "Expected exactly 38 textures")
    require(counts[".ogg"] == 3, "Expected exactly three laser effects")
    print(
        f"Asset audit passed. {counts['.png']} PNGs, 3 sounds, 27 recipes, "
        f"{len(omitted)} exclusions and one derived model."
    )
    return assets


def check_pack(directory, assets):
    code = list(directory.glob("mininggadgets-*.marrow"))
    bundle = list(directory.glob("mininggadgets-assets-*.zip"))
    require(len(code) == len(bundle) == 1, "Use a clean output directory for marrow pack")
    with ZipFile(code[0]) as archive:
        sources = [MOD / UPSTREAM, MOD / "LICENSE", *MOD.glob("*.blood")]
        if "THIRD_PARTY_NOTICES.md" in archive.namelist():
            sources.append(ROOT / "THIRD_PARTY_NOTICES.md")
        expected = ["content.mcnt", *(path.name for path in sources)]
        require(Counter(archive.namelist()) == Counter(expected), "Archive code set changed")
        require(archive.read("content.mcnt"), "Missing content export")
        for path in sources:
            require(archive.read(path.name) == path.read_bytes(), f"Changed {path.name}")
    with ZipFile(bundle[0]) as archive:
        require(Counter(archive.namelist()) == Counter(assets), "Archive resource set changed")
        for name in assets:
            require(archive.read(name) == (MOD / name).read_bytes(), f"Changed resource {name}")
    print("Both package archives verified against the source tree.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--inputs", type=Path, help="Optional directory of original manifest inputs"
    )
    parser.add_argument("--pack", type=Path, help="Output directory from marrow pack --no-shrink")
    args = parser.parse_args()
    files = audit(args.inputs)
    if args.pack:
        check_pack(args.pack, files)
