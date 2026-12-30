# Verification for 0.1.0

The build target is Minecraft Java 26.4.1, Marrow 0.3.25 and Blood 0.0.26. Results below cover development and final checks of 0.1.0. Each scenario ran in a disposable world. Private captures and machine-specific reports are excluded from this repository.

## Gameplay reference

I ran the [reference build](../THIRD_PARTY_NOTICES.md#reference-and-source-records) as an opaque mod with Minecraft 26.1.2 and NeoForge 26.1.2.130. I measured menus, item and block data, inventory counts and world changes in a flat world. The work values below are the initial values observed in game, independent of rendering rate.

| Original measurement | Observed result |
| --- | --- |
| Stone, with no Efficiency and then tiers I–V | 6, 5, 4, 3, 2, 2 |
| Obsidian in the same order | 188, 151, 116, 84, 61, 45 |
| Dirt, deepslate and iron block, no upgrades | 2, 12, 19 |
| 3×3, lone stone, stone with dirt, then stone with dirt and obsidian | 17, 12, 196 |
| 3×3, two stone blocks | 1,799 FE refused. 1,800 FE accepted with 1,400 left. |
| Wall cuts at eye level, side 3, 5 and 7 | Normal left 1, 2 and 3 rows below impact. Auto and Pathways left one row below in all three cuts. |
| Enclosed space, effective light 7 and 8 | Light placed at 7 only |
| Adjacent water and lava sources | Packed ice and obsidian |
| Empty Keep List, stone with Magnet | Cobblestone retained |
| Full base gadget and four battery cards | 1,000,000 FE base. Total capacities of 2,000,000, 5,000,000, 10,000,000 and 2,147,483,647 FE. |

The [behavior notes](behavior.md) describe the fitted work formula, component format and deliberate differences. The port does not run the original executable or read its data structures at runtime.

## Local checks

Use the [build commands](../README.md#install-and-build), then run the following from the checkout.

```sh
./scripts/blood.sh
marrow inspect build/mininggadgets.clot --content
marrow inspect build/pack/mininggadgets-*.marrow --members
```

- Blood check and lint passed with zero findings. All **29 Blood tests** passed in a temporary SDK workspace, including the benchmark equivalence test. Marrow ran the **28 tests** inside the mod. These counts overlap.
- Marrow passed strict wiring, sandbox, texture and animation checks, packing, side checks and a release fuse with tests excluded. Inspection found 28 items, two blocks, one creative tab and three sound events.
- The offline resource audit checked the contents of both package archives against the source tree. The original input check also verified the five omitted internal faces. See the [resource inventory](../THIRD_PARTY_NOTICES.md).
- Unit coverage includes malformed and truncated settings, corrupt FE, replayed menu commands, failed saves and transfers, all six mining faces, unloaded chunks, separate tool checks and a denied interaction. The tests using `SimHost` exercise those failure paths in isolation. The next section covers actual Minecraft runs.

### Build fingerprints

Two builds in separate directories on the same Linux x86-64 host produced byte-identical packages and a byte-identical fused image. The second used a clean export of the staged files and fresh build databases. These SHA-256 values identify the outputs of those builds. The native image may differ across machines.

| Local build output | SHA-256 |
| --- | --- |
| `mininggadgets-0.1.0.marrow` | `81030f189060990d8a85373fac27d1040f5ba6cba220d0d67ebc650d2e7643a5` |
| `mininggadgets-assets-4ca7c675.zip` | `84837e4160f1065dd3f7f00793ae76344310dc44fcf5ac0e764d444a9f58f77b` |
| `mininggadgets.clot` | `2f18e7740542d46b565f00cc80f5af283fbb52d57f3294293cd197f4974c3e43` |

### Area benchmark

[The benchmark](../tests/area_bench.blood) constructs and visits a 7×7 wall cut. A test compares the full set of 49 positions and detects duplicates. One optimized run with 11 samples, a 100 ms warm-up and 200 ms minimum sample time gave the following timings.

| Enumeration | Median ns per cut | 95th percentile ns per cut |
| --- | ---: | ---: |
| Simple rectangular loops | 28.62 | 29.90 |
| Centre first, then rings | 65.82 | 68.61 |

The extra ordering lets the server require a committed centre before it accepts any neighbour. The timing covers allocation, enumeration and a checksum. Ray casts, world reads, permission checks, loot, networking and rendering are outside this measurement. These numbers do not predict server tick rate.

## Live Minecraft checks

Dedicated restart and block fuzzing ran on three Fleet hosts across Linux and Windows. The same seed, 351748, exercised both blocks in 32 runs of 256 steps per host, with a 0.10 fault rate. Each host reported **8,192 steps, zero traps and zero violations**. The fuzzer covers host invariants. Minecraft clients exercised held use, rendering, containers and multiplayer separately.

| Case | Result and selected positive markers |
| --- | --- |
| `server` | Both blocks survived a save and restart in a separate JVM. `MG_CONTENT` and `MG_REOPEN` passed. The in-game crafting manager returned the correct item and count for all 27 recipes on both launches, with one representative item per ingredient tag. |
| `craft` | A survival player assembled MK1 in the real 3×3 grid. The tab's charged MK1 mined a block. `MG_CRAFT` and `MG_CREATIVE_PAIR` passed. |
| `play` | Nine diamonds left 997,975 FE. Precision preserved the next layer. Adventure and 199 FE were refused. Exactly 200 FE broke the block. Freezing with Magnet left 999,575 FE after two conversions. A dark target produced a light and left 999,900 FE. |
| `sparse` | A 3×3 cut refused 1,799 FE and broke exactly two blocks with 1,800 FE. At 1,400 FE the player had to reduce the area. One sustained press then cleared four blocks in line and left the block beyond reach intact. Six cobblestone were collected in total. |
| `safety`, `laser` | Bedrock blocked the centre. Ordinary left-click, slot changes, waterlogged stairs, obstruction and disabled block drops were checked. Frozen time kept a block intact. Stepping advanced the shot. A long hold did not produce a second precision cut. |
| `tool` | A gadget with a Creative Battery and an empty vanilla tool rule list could not break diamond ore or generate drops. The laser left dirt intact when held in the offhand or used in adventure mode. The same device harvested dirt in survival with the main hand. |
| `deny` | Another mod vetoed a centre, then a side block. The centre refusal preserved all nine blocks and refunded 2,025 FE. The side refusal gave eight drops and refunded 225 FE. `MG_NO_ICE` and `MG_NO_LIGHT` confirmed that the untrusted handler suppressed optional writes. |
| `fortune` | At maximum reach a 7×7 cut collected 49 diamond ore blocks with Silk Touch. Switching to Fortune III gave more than 49 diamonds in the observed run. The next wall beyond reach stayed intact. `MG_KEEP` and `MG_DESTROY` checked actual drops. Fortune rolls are random. |
| `overflow` | With all player slots full, Magnet produced real item entities. After clearing space and collecting them, exactly nine diamonds were recovered and none remained on the ground. |
| `menu`, `menu3`, `cursor`, `battery` | Tested insertion, duplicate tier rejection, removal, partial stacks, cursor return, upgrade toggles, sliders and ghost filters. The real stack retained all 23 diamonds. Three Magnet cards were accounted for. An empty gadget with the Creative Battery mined in survival. |
| `reload` | A second JVM restored a table containing a tool with three cards, including Battery III. A survival break spilled the gadget. `MG_RESTORED`, `MG_SPILL`, `MG_PICKED` and `MG_ONLY_ONE` passed. |
| `invalidation`, `death` | Moving away, changing modes and dying during use terminated the old shot. A distant table session closed. A respawned player had to press Use again. |
| `multi` | Two non-operator clients saw local and remote beams and competed for the same wall. Nine diamonds were obtained in total. Both edited the same table and attempted to take its single gadget. `MG_SPENT`, `MG_EXACT_EIGHT` and `MG_REJOIN_COUNT` checked inventory totals. During a disconnect the other client kept the chunk loaded. `MG_IDLE_REJOIN` and `MG_ACTIVE_REJOIN` showed that only a new press mined after reconnect. |

### Charging and optional placements

These tests use the independent Charging Gadgets station. No station code is included in the mod or its fixtures.

- **`bounds`** put all three models through the station with test components. A charge 100 FE short of each survival battery limit reached exactly 2, 5 and 10 million FE. All three retained their individual marker and settings. The creative sample, negative capacity, unsupported capacity of 1,234,567 and negative stored FE were unchanged. The fixture verified all seven samples exactly once before emitting `MG_BOUNDS_PASSED`.
- **`station`** used the actual table and station menus. The player installed Battery I, charged a full base gadget with one coal and read back 1,020,000 of 2,000,000 FE. The table refused to remove the battery above base capacity (`MG_PROTECTED`). With the default empty trust list, the station's placement hook suppressed both secondary effects (`MG_DARK` and `MG_UNFROZEN`).
- **`reviewed`** used a disposable configuration with `trustedObservers = "charginggadgets"` after reviewing the companion. `MG_ICE` and `MG_LAMP` verified both world changes and the log checks verified their exact FE cost. The [operator notes](behavior.md#optional-world-changes) explain why this permission is specific to the reviewed builds.

### Visual and audio checks

I compared the reference and Marrow screens privately, including the battery tooltip, expanded gadget details, creative order, toggle colours, preview, ghost count and inventory return. Client captures covered GUI scales 2, 3 and 4, including a 320×240 logical viewport. The `models` case shows each model at rest and firing, then an empty hand. Separate local checks covered left-handed rendering and a 90° field of view.

A local client with audio capture enabled played all three licensed effects. [The optional sound check](../tests/effects.py) uses FFmpeg and NumPy to compare up to 7,000 mono samples at 12 kHz per effect with the game recording. The maximum normalized correlations were 0.999996 for start, 0.999987 for loop and 0.999995 for end. Run `python3 tests/effects.py "$CAPTURE_WAV"` with a private `mc-driver --audio-wav` capture of the `laser` case. This checks sound presence. Volume calibration and network latency were outside its scope.

## Reproduce Fleet runs

Use an authorized Marrow Fleet installation with the pinned runtime. Set `FLEET_HOSTS` to the comma-separated server hosts and `CLIENT_HOST` to a host supporting the requested client modes. Set `STATION` to the companion's standalone source directory. Run only on disposable slots. The test fixtures can grant items or cancel actions.

```sh
work=$(mktemp -d)
python3 tests/fleet.py --work "$work/servers" --hosts "$FLEET_HOSTS" server fuzz
python3 tests/fleet.py --work "$work/clients" --hosts "$CLIENT_HOST" \
  play sparse laser safety tool overflow invalidation death models menu menu3 cursor battery craft fortune reload deny multi
python3 tests/fleet.py --work "$work/charging" --hosts "$CLIENT_HOST" \
  --alongside "$STATION" bounds station
```

After reviewing the exact companion build for [placement safety](behavior.md#optional-world-changes), run the opt-in comparison separately.

```sh
python3 tests/fleet.py --work "$work/reviewed" --hosts "$CLIENT_HOST" \
  --alongside "$STATION" --reviewed-observers charginggadgets reviewed
```

[The runner](../tests/fleet.py) stages sources in a fresh directory, uses `--schedule queue` and passes settings through `--mod-config`. Add `--prepare-only` to generate commands and fixtures without submitting jobs. `--no-diagnostics` is available on clients that lack configuration staging. It omits the extra diagnostic checks and refuses scenarios that depend on those settings.

Client scenarios require positive game assertions and screenshots. They enable strict input and log checks, with exceptions for the offline account and Realms HTTP messages listed in [scenarios.py](../tests/scenarios.py). The multiplayer case uses separate server and client log assertions plus synchronization barriers. The runner checks that screenshots were captured. Evaluate rendering by inspecting the images.
