"""Prepare disposable test mod directories. Never install the inventory fixture."""

import argparse
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = {
    "#c:slime_balls": "slime_ball",
    "#c:glass_panes": "glass_pane",
    "#c:ender_pearls": "ender_pearl",
    "#c:ingots/iron": "iron_ingot",
    "#c:gems/lapis": "lapis_lazuli",
    "#c:nether_stars": "nether_star",
    "#c:ingots/gold": "gold_ingot",
    "#c:gems/diamond": "diamond",
    "#c:dusts/redstone": "redstone",
}


def recipe_checks():
    files = sorted((ROOT / "mod/data/mininggadgets/recipe").glob("*.json"))
    assert len(files) == 27
    yield "namespace mgfixture\n"
    yield "pub fn verify_recipes() needs { marrow.Core, marrow.WorldRead } {"
    yield "    let passed = 0u32"
    for path in files:
        recipe = json.loads(path.read_bytes())
        assert recipe["type"] == "minecraft:crafting_shaped"
        result = "mininggadgets:" + path.stem
        assert recipe["result"] == {"id": result}
        grid = []
        for key in "".join(recipe["pattern"]):
            item = recipe["key"][key]
            if item.startswith("#"):
                item = "minecraft:" + EXAMPLES[item]
            assert re.fullmatch(r"(?:mininggadgets|minecraft):[a-z0-9_]+", item)
            grid.append(item)
        assert len(grid) == 9 and re.fullmatch("[a-z0-9_]+", path.stem)
        yield f'    if check_recipe({json.dumps(grid)},"{result}") {{ passed += 1u32 }}'
    yield '    marrow.Core.log(.Info,"MG_RECIPES=${passed}/27")'
    yield "}"


def add_mod(source, dest):
    """Take only the installed mod's Blood sources and resource trees."""
    for name in ("package.blood", "marrow.blood"):
        if not (source / name).is_file():
            raise ValueError(f"Missing {source / name}")
    dest.mkdir()
    for path in source.glob("*.blood"):
        shutil.copyfile(path, dest / path.name)
    for name in ("assets", "data", "src"):
        if (source / name).is_dir():
            shutil.copytree(source / name, dest / name)


def stage(destination, veto=False, alongside=(), include_fixture=True, bounds=False):
    if destination.resolve().is_relative_to(ROOT):
        raise ValueError("Use a disposable path outside the source tree")
    destination.mkdir()
    add_mod(ROOT / "mod", destination / "mod")
    for index, other in enumerate(alongside):
        add_mod(other, destination / f"companion{index}")
    if not include_fixture:
        return
    fixture = destination / "fixture"
    fixture.mkdir()
    for path in (ROOT / "tests/fixture").glob("*.blood.in"):
        if path.name == "bounds.blood.in" and not bounds:
            continue
        if path.name == "lib.blood.in" and bounds:
            continue
        if path.name == "veto.blood.in" and not veto:
            continue
        text = path.read_text()
        if path.name == "marrow.blood.in" and veto:
            text = text.replace(".ServerTick]", ".ServerTick, .BlockPlace, .BlockBreak]")
        (fixture / ("lib.blood" if path.name == "bounds.blood.in" else path.stem)).write_text(text)
    if not bounds:
        (fixture / "recipes.blood").write_text("\n".join(recipe_checks()) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="A new directory outside this repo")
    parser.add_argument(
        "--veto", action="store_true", help="Cancel selected break and place events"
    )
    parser.add_argument(
        "--alongside", type=Path, action="append", default=[], help="Companion mod root"
    )
    args = parser.parse_args()
    stage(args.destination, args.veto, args.alongside)
