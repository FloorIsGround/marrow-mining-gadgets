# Mining Gadgets for Marrow

An unofficial Blood port of [Direwolf20’s Mining Gadgets](https://www.curseforge.com/minecraft/mc-mods/mining-gadgets) for Minecraft Java 26.4.1. Craft a handheld mining laser, charge it with FE and fit upgrade cards at a Modification Table. Other players can see and hear the beam.

| Version | Mod ID | Source root | Sides | Tested toolchain |
| --- | --- | --- | --- | --- |
| 0.1.2 | `mininggadgets` | [mod](mod) | Client and server | [Marrow 0.3.26](https://github.com/MarrowMC/marrow/releases/tag/v0.3.26) and [Blood 0.0.26](https://github.com/anomalyco/blood/releases/tag/v0.0.26) |

<!-- release-gallery -->
![A Mining Gadget MK3 fires its laser at obsidian in a deepslate mine.](docs/media/beam.png)

[Download 0.1.2](https://github.com/FloorIsGround/marrow-mining-gadgets/releases/tag/v0.1.2) · Install on both client and server · [Release checks](release/README.md)

<details>
<summary>More gameplay screenshots</summary>

![The same block before the player presses Use.](docs/media/aim.png)

The same block before the player presses Use.

![The Modification Table shows a Creative Battery and the Magnet upgrade that collects drops.](docs/media/magnet.png)

The Modification Table shows a Creative Battery and the Magnet upgrade that collects drops.

![Sneak and use the gadget to open its controls and toggle Magnet.](docs/media/settings.png)

Sneak and use the gadget to open its controls and toggle Magnet.

![A Modification Table sits beside a crafting table in the mine.](docs/media/bench.png)

A Modification Table sits beside a crafting table in the mine.

</details>

<!-- /release-gallery -->

## Heightmaps in 0.1.1

The Modification Table now counts toward motion heightmaps. The passable light placed by the laser stays outside the tag. The tag adds to Minecraft’s defaults. In an existing world, an old heightmap can persist until a block update causes the column to be recalculated.

## Play

1. **Craft a gadget.** The 27 recipes cover a Blank Upgrade Module, three models, a Modification Table and 22 survival upgrades. MK1, MK2 and MK3 have the same mining rules. A crafted gadget starts empty.
2. **Charge it.** Use a compatible FE charger, such as the separate Charging Gadgets station. The base capacity is 1,000,000 FE. For a creative test, use a charged variant in the Mining Gadgets tab.
3. **Hold Use** with the gadget in your main hand. Release to stop. The base laser reaches five blocks, mines one block at a time and costs 200 FE per block. A paused simulation pauses mining.
4. **Fit upgrades.** Open the Modification Table. Shift-click a gadget into its side slot, then shift-click a module or place it in the grey area. Click an installed module to recover it. Remove the old tier before fitting a new one. A charged battery stays installed while the gadget holds more than 1,000,000 FE.
5. **Sneak and use** to configure the selected gadget. Adjust size, range, alignment, precision, sound level, colours and break animation. The right column toggles installed effects. Fortune and Silk Touch can both be fitted, with at most one enabled.

**Void Junk permanently discards matching drops.** A populated Keep List keeps only listed items. A Destroy List removes listed items. Empty lists keep everything. Shift-click an item to copy its type into a filter without consuming it. Click a filter with an empty cursor to clear it.

## Install and build

Include [mod](mod) as a source package in the same Marrow build on client and server. The mod has no dependencies on other mods, libraries or schedulers. Survival charging requires a separate source of FE. The original NeoForge mod is unnecessary.

Use the pinned tools on `PATH`, set `MARROW_SDK` and `MARROW_LIB` to the matching runtime’s `sdk` and `lib` directories, and configure `BLOOD_CC` for your Blood toolchain. Run from this checkout with Python 3.10 or newer.

```sh
python3 scripts/verify.py
marrow check mod --strict-wiring --sandbox --check-textures --check-animations
mkdir -p build
marrow test mod --sdk "$MARROW_SDK" --db build/test-db
marrow pack mod --sdk "$MARROW_SDK" --db build/pack-db --no-shrink -o build/pack
python3 scripts/verify.py --pack build/pack
marrow fuse mod --sdk "$MARROW_SDK" --db build/fuse-db --mc 26.4.1 \
  --compile --sandbox --check-sides --exclude-tests --release -o build/mininggadgets.clot
```

Keep the two files from `marrow pack` together. The fused image is specific to the target platform. Never install the test fixtures. They grant items or cancel events in disposable test worlds.

## Server operators

Mining uses the server’s player-break queue, permissions and loot. Light Placer and Freezing work out of the box alongside companion mods while preserving vanilla player permissions and chunk checks. Servers running a Marrow-based claims mod that cannot veto nested `place_block_as` calls can opt into strict observer filtering (`requireTrustedObservers = true` and `trustedObservers = "..."` in `config/mininggadgets.bcfg`). Read the [compatibility and protection notes](docs/behavior.md#optional-world-changes) for details.

- [Costs, FE components, safety limits and differences](docs/behavior.md)
- [Reproducible checks and live test results](docs/verification.md)
- [Resource provenance and credits](THIRD_PARTY_NOTICES.md)

The port is [MIT licensed](LICENSE). The original resources remain under [Direwolf20’s MIT license](mod/LICENSE-UPSTREAM). This project is independent of the original authors, MarrowMC and Mojang.
