#!/usr/bin/env python3
"""Run live scenarios in fresh, disposable Marrow Fleet jobs."""

from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
from pathlib import Path

import multiplayer
import scenarios
from stage import stage

FAILURES = (
    "TRAP_",
    "MOD_TRAP",
    "CMD_EXEC_FAIL",
    "MG_FIXTURE_FAILED",
    "MG_RECIPE_FAILED",
    "MG_UNSAFE",
    "Failed to load recipe",
    "Cancelled break refund could not match",
    "inventory rollback failed",
    "Unable to return a player stack",
    "Failed to return a refused table input",
    "Failed to restore a refused table output",
    "Failed to restore undelivered table contents",
)

CLIENTS = {
    "bounds": scenarios.bounds,
    "models": scenarios.models,
    "death": scenarios.death,
    "play": scenarios.play,
    "sparse": scenarios.sparse,
    "laser": scenarios.laser,
    "safety": scenarios.safety,
    "tool": scenarios.tool,
    "overflow": scenarios.overflow,
    "invalidation": scenarios.invalidation,
    "menu": scenarios.menu,
    "menu3": lambda: scenarios.menu(3),
    "cursor": scenarios.cursor,
    "battery": scenarios.battery,
    "craft": scenarios.craft,
    "fortune": scenarios.fortune,
    "reload": scenarios.reload,
    "deny": scenarios.deny,
    "station": lambda: scenarios.interop(False),
    "reviewed": lambda: scenarios.interop(True),
}
CASES = [*CLIENTS, "server", "fuzz", "multi"]
DETAILS = {
    "play": (
        "committed=9 frozen=0 energy=997975 refund=0",
        "committed=1 frozen=2 energy=999575 refund=0",
        "placed light energy=999900",
    ),
    "sparse": (
        "committed=2 frozen=0 energy=1400 refund=0",
        "committed=1 frozen=0 energy=600 refund=0",
    ),
    "laser": ("laser drawn local=true",),
    "fortune": ("committed=49",),
    "battery": ("cap=2000000", "cap=5000000"),
    "menu": ("cap=2000000", "menu=4 seq="),
    "reload": (
        "menu=1 seq=0 revision=4 energy=0 cap=10000000",
        "menu=1 seq=1 revision=7 energy=0 cap=1000000",
    ),
    "deny": (
        "placement checks light=false freeze=false",
        "committed=0 frozen=0 energy=1000000 refund=2025",
        "committed=8 frozen=0 energy=998200 refund=225",
        "MG_REFUSE_CENTER",
        "MG_REFUSE_SIDE",
    ),
    "station": (
        "placement checks light=false freeze=false",
        "energy=1020000 cap=2000000",
        "committed=1 frozen=0 energy=999775 refund=0",
    ),
    "reviewed": (
        "placement checks light=true freeze=true",
        "energy=1020000 cap=2000000",
        "committed=1 frozen=2 energy=999575 refund=0",
        "placed light energy=999900",
    ),
}
DETAILS["menu3"] = DETAILS["menu"]


def options(name, entries):
    return [part for entry in entries for part in (name, entry)]


def save(directory, name, doc):
    path = directory / name
    path.write_text(json.dumps(doc, indent=2) + "\n")
    return str(path)


def client(directory, name, diagnostics):
    doc = CLIENTS[name]()
    flags = ["--scenario", save(directory, name + ".json.txt", doc)]
    # The reloaded process has its own latest.log. The first process also
    # has to show the loaded table, and the second has to redeem it once.
    checks = doc.get("reload_steps", doc["steps"])
    markers = [
        match.group(1)
        for step in checks
        if (match := re.search(r"run say (MG_[A-Z0-9_]+)$", step.get("text", "")))
    ]
    if not markers:
        raise ValueError(f"Missing positive behavioral assertions for {name}")
    shots = [
        step["save"]
        for step in doc["steps"] + doc.get("reload_steps", [])
        if step["type"] == "screenshot"
    ]
    flags.extend(options("--expect-shot", shots))
    flags.extend(options("--expect-log", markers))
    if name == "bounds":
        flags.extend(["--expect-log", "MG_BOUNDS_PASSED"])
    if diagnostics:
        flags.extend(options("--expect-log", DETAILS.get(name, ())))
    flags.extend(options("--forbid-log", FAILURES))
    return flags


def server():
    present = (
        "execute if block 0 72 0 mininggadgets:modificationtable "
        "if block 0 73 0 mininggadgets:minerslight run say "
    )
    flags = options(
        "--server-cmd",
        [
            "forceload add 0 0",
            "setblock 0 72 0 mininggadgets:modificationtable",
            "setblock 0 73 0 mininggadgets:minerslight",
            present + "MG_CONTENT",
            "save-all flush",
            "tick freeze",
            "tick step 4",
            "tick unfreeze",
        ],
    )
    flags.extend(["--restart", "--restart-cmd", present + "MG_REOPEN"])
    for prefix, marker in [("--", "MG_CONTENT"), ("--restart-", "MG_REOPEN")]:
        flags.extend(
            options(
                prefix + "expect-log",
                [marker, "MG_RECIPES=27/27", "Mining Gadgets 0.1.2 initialized"],
            )
        )
        flags.extend(options(prefix + "forbid-log", FAILURES))
    return flags


def multi(directory):
    flags = ["--mp-width", "640", "--mp-height", "360"]
    for first in (True, False):
        spec = multiplayer.scenario(first)
        name = spec["name"]
        flags.extend(["--client", name + "=" + save(directory, name + ".json", spec)])
    flags.extend(
        options(
            "--server-expect-log",
            [
                "MG_SPENT",
                "MG_EXACT_EIGHT",
                "MG_NINE",
                "MG_RELEASE",
                "MG_SINGLE",
                "MG_LOGOUT",
                "MG_IDLE_REJOIN",
                "MG_EXACT_TWO",
                "MG_REJOIN_COUNT",
                "MG_ACTIVE_REJOIN",
                "committed=9 frozen=0 energy=997975 refund=0",
                "energy=1000000 cap=5000000",
            ],
        )
    )
    flags.extend(options("--server-forbid-log", FAILURES))
    return flags


def prepare(args, name):
    directory = args.work
    group = "test"
    special = name in ("deny", "reviewed", "station")
    if name in ("menu", "menu3", "craft", "cursor", "battery", "reload", "tool", "fuzz"):
        group = "standalone"
    elif name in ("reviewed", "station"):
        group = "combined"
    elif name == "bounds":
        group = "bounds"
    elif name == "deny":
        group = "veto"
    snapshot = directory / group
    if not snapshot.exists():
        stage(
            snapshot,
            veto=group == "veto",
            alongside=args.alongside if group in ("combined", "bounds") else (),
            bounds=group == "bounds",
            include_fixture=group != "standalone",
        )
    source = snapshot / "mod" if group == "standalone" else snapshot
    kind = "client" if name in CLIENTS else ("multiplayer" if name == "multi" else name)
    flags = [
        "marrow-fleet",
        "run",
        "--marrow-runtime",
        "0.3.26",
        "--schedule",
        "queue",
        "--hosts",
        args.hosts,
        "--kind",
        kind,
        "--timeout",
        "420",
        "--mod",
        str(source),
    ]
    diagnostics = kind in ("client", "multiplayer") and not args.no_diagnostics
    if diagnostics:
        cfg = directory / (name + ".bcfg")
        settings = "diagnostics = true\n"
        if name == "reviewed":
            settings += f'requireTrustedObservers = true\ntrustedObservers = "{args.reviewed_observers}"\n'
        if name == "deny":
            settings += 'requireTrustedObservers = true\ntrustedObservers = "some-other-mod"\n'
        cfg.write_text(settings)
        flags.extend(["--mod-config", str(cfg) + "=mininggadgets.bcfg"])
    elif special or kind == "multiplayer":
        raise ValueError(f"{name} needs a host that can stage a disposable .bcfg")
    if kind == "client":
        flags.extend(client(directory, name, diagnostics))
    elif kind == "multiplayer":
        flags.extend(multi(directory))
    elif kind == "server":
        flags.extend(server())
    else:
        flags.extend(
            [
                "--fuzz-runs",
                "32",
                "--fuzz-steps",
                "256",
                "--fuzz-fault-rate",
                "0.1",
                "--seed",
                "351748",
            ]
        )
    return flags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", choices=CASES, nargs="+")
    parser.add_argument("--hosts", required=True, help="Comma-separated authorized fleet host IDs")
    parser.add_argument(
        "--work", type=Path, required=True, help="New disposable directory outside this repository"
    )
    parser.add_argument(
        "--prepare-only",
        action="store_true",
        help="Write scenarios and print commands without running Fleet",
    )
    parser.add_argument(
        "--no-diagnostics",
        action="store_true",
        help="Use only game assertions on clients without config staging",
    )
    parser.add_argument(
        "--alongside",
        action="append",
        default=[],
        type=Path,
        help="Companion source roots for bounds, station and reviewed",
    )
    parser.add_argument(
        "--reviewed-observers",
        help="Exact names of independently reviewed observers in the reviewed case",
    )
    args = parser.parse_args()
    args.work = args.work.resolve()
    if args.work.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error("Choose a new directory outside this repository")
    if "reviewed" in args.cases and not re.fullmatch(
        r"[a-z0-9_.-]+(?:,[a-z0-9_.-]+)*", args.reviewed_observers or ""
    ):
        parser.error("The reviewed case requires an explicit --reviewed-observers list")
    if set(args.cases).intersection(("reviewed", "station", "bounds")) and not args.alongside:
        parser.error(
            "Provide --alongside for the Charging Gadgets station and any other companions"
        )
    args.work.mkdir()
    commands = [prepare(args, case) for case in args.cases]
    for command in commands:
        print(shlex.join(command), flush=True)
        if not args.prepare_only:
            result = subprocess.run(command, cwd=args.work, check=False)
            if result.returncode:
                raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
