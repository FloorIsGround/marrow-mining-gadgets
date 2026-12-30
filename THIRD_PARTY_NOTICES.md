# Resource notices

[Mining Gadgets](https://www.curseforge.com/minecraft/mc-mods/mining-gadgets) is the work of **Direwolf20** and contributors. Copyright © 2019 Direwolf20. The [original MIT license](mod/LICENSE-UPSTREAM) is included verbatim.

Credit to **Direwolf20**, **ErrorMikey**, **ItsTheBdoge**, **Rorax** and **Soaryn** as acknowledged in the [upstream README](https://github.com/Direwolf20-MC/MiningGadgets/blob/e36293a76d26f2bf5bf535e8483b8e505a890f59/README.md), and **Ridanisaurus** as acknowledged in the [changelog](https://github.com/Direwolf20-MC/MiningGadgets/blob/e36293a76d26f2bf5bf535e8483b8e505a890f59/CHANGELOG.md).

## Reference and source records

The behavior reference was [MiningGadgets NeoForge 1.19.3 for Minecraft 26.1.2](https://www.curseforge.com/minecraft/mc-mods/mining-gadgets/files/8417455), CurseForge project 351748, file 8417455. The reference JAR has SHA-256 `40423957c456cd17e833413baf72749cdf9ff72ed443ce2141bb9467c55811fb`.

The Blood implementation was written independently using gameplay measurements, public descriptions and declarative resources. The reference executable was used for observation only. The repository contains no JAR, class files, upstream source implementation, reference captures, logos, GUI sheet, music or extracted Minecraft artwork. Native controls and container surfaces use SDK drawing operations and resource identifiers. The English language file was authored for this port.

[SOURCE.tsv](SOURCE.tsv) records the 152 cleared inputs with their SHA-256 values, Git blob IDs and per-file links to [upstream revision e36293a](https://github.com/Direwolf20-MC/MiningGadgets/tree/e36293a76d26f2bf5bf535e8483b8e505a890f59). The source set covers only files matched to the supplied version. It includes the upstream license.

- **135 files** are included byte for byte, including the original license, all 38 included PNGs, animation metadata and the three referenced laser sound effects. The sound mapping is unchanged.
- **One declarative block model** was adapted. The original Modification Table has five internal faces referring to `#missing`. The port omits element 1’s up and down faces and the down faces of elements 3, 4 and 5, using zero-based indices. Those surfaces are inside the model. The texture files, visible faces and transforms are unchanged. [derived.tsv](docs/derived.tsv) records both hashes.
- **16 files** were left out. [unused.tsv](docs/unused.tsv) lists every path and reason. The native renderer draws the beam and short-lived block fragments without placing a temporary proxy block.

Run `python3 scripts/verify.py` offline to check the resource inventory, hashes and licenses. An optional `--inputs` directory of the original cleared files also checks the exact model transformation. The verifier never opens a JAR or downloads resources.

The port code, test harness, English names and documentation are covered by the [port license](LICENSE). Keep both license notices with distributions.
