"""Disposable, single-player Minecraft 26.4.1 test worlds.

The scenario driver verifies input and screenshots. fleet.py additionally
requires a positive server marker for each behavioral assertion. A false
'execute if' condition on its own does not fail a client scenario.
"""

from __future__ import annotations


class Driver:
    def __init__(self, name: str):
        self.steps = []
        self.data = {
            "id": name,
            "mc_versions": ["26.4.1"],
            "timeout_ms": 240000,
            "strict_input": True,
            "strict_logs": True,
            "allow_log_patterns": [
                "Failed to fetch user properties",
                "Failed to fetch Realms feature flags",
                "MinecraftClientHttpException",
            ],
            "world": {
                "name": name,
                "preset": "superflat",
                "mode": "creative",
                "cheats": True,
                "time": "noon",
                "weather": "clear",
                "difficulty": "peaceful",
            },
            "steps": self.steps,
            "assertions": [
                {"type": "ring_counters", "dropped_commands": 0},
                {
                    "type": "logs_absent",
                    "patterns": [
                        "TRAP_",
                        "CMD_EXEC_FAIL",
                        "MG_RECIPE_FAILED",
                        "MG_FIXTURE_FAILED",
                        "MG_UNSAFE",
                        "Cancelled break refund could not match",
                    ],
                },
            ],
        }

    def cmd(self, text):
        self.steps.append({"type": "cmd", "text": "/" + text})

    def wait(self, ticks=8):
        while ticks > 0:
            self.steps.append({"type": "wait", "ticks": min(ticks, 40)})
            ticks -= 40

    def act(self, kind, **kwargs):
        self.steps.append({"type": "act", "action": dict(type=kind, **kwargs)})

    def key(self, key, action="tap"):
        self.act("key", key=key, action=action)

    def select(self, number):
        self.key(str(number))
        self.wait(7)

    def shot(self, name):
        self.steps.append({"type": "screenshot", "save": name + ".png", "non_blank": True})

    def click(self, state="tap", button="right"):
        self.act("click", x=640, y=360, button=button, action=state)

    def fire(self, ticks=30, photo=""):
        self.click("down")
        if photo:
            self.wait(min(6, ticks))
            self.shot(photo)
            ticks -= 6
        self.wait(ticks)
        self.click("up")
        self.wait(10)

    def arena(self):
        self.cmd("fill -8 63 -8 8 63 12 minecraft:stone")
        self.cmd("tp @p 0.5 64 0.5 0 0")
        self.wait(20)

    def dark_room(self):
        # Flowing water from the preceding test can push the player out
        # of reach before the liquid ticks finish, especially at low FPS.
        self.cmd("fill -6 63 -4 6 69 6 minecraft:deepslate hollow")
        self.cmd("setblock 0 65 3 minecraft:stone")
        self.cmd("tp @p 0.5 64 0.5 0 0")
        self.select(3)
        self.wait(15)

    def node(self, name, shift=False, button="left"):
        self.steps.append(
            {
                "type": "click_node",
                "id_suffix": name,
                "button": button,
                "mods": ["shift"] if shift else [],
                "hold_ticks": 3,
                "timeout_ms": 5000,
            }
        )
        self.wait(10)

    def hover(self, name):
        self.steps.append({"type": "hover_node", "id_suffix": name, "timeout_ms": 2500})
        self.wait(8)

    def esc(self):
        self.key("escape")
        self.wait(8)

    def inv(self, slot, shift=True):
        self.node(f"table.hotbar_{slot}", shift)

    def open_table(self):
        self.click()
        self.wait(15)

    def table_setup(self, stacks):
        self.arena()
        self.cmd("setblock 0 65 3 mininggadgets:modificationtable")
        self.cmd("gamemode survival @p")
        for i, item in enumerate(stacks):
            self.cmd(f"item replace entity @p hotbar.{i} with mininggadgets:{item}")
        self.wait(10)
        self.select(9)
        self.shot("tableBlock")
        self.open_table()
        self.shot("tableOpen")

    def configure(self, name="settings"):
        self.key("shift", "down")
        self.wait(4)
        self.click()
        self.wait(9)
        self.key("shift", "up")
        self.wait(5)
        self.shot(name)


def play():
    """A precision pulse, liquids, mode restrictions, FE boundaries and a dark room."""
    d = Driver("play")
    d.arena()
    d.cmd("fill -1 64 3 1 66 4 minecraft:diamond_ore")
    d.cmd("gamemode survival @p")
    d.wait(15)
    d.shot("armed")
    d.fire(65, "active")
    d.shot("after")
    d.cmd(
        'execute if entity @p[nbt={Inventory:[{id:"minecraft:diamond",count:9}]}] run say MG_NINE'
    )
    d.cmd(
        "execute if block 0 65 3 minecraft:air if block 1 66 3 minecraft:air if block -1 64 3 minecraft:air if block 0 65 4 minecraft:diamond_ore run say MG_PRECISION"
    )
    d.cmd("fill -1 64 3 1 66 4 minecraft:air")
    d.cmd("setblock 0 65 3 minecraft:stone")
    d.cmd("setblock 1 65 3 minecraft:water")
    d.cmd("setblock -1 65 3 minecraft:lava")
    d.select(2)
    d.fire(24)
    d.shot("frozen")
    d.cmd(
        "execute if block 1 65 3 minecraft:packed_ice if block -1 65 3 minecraft:obsidian run say MG_FROZEN"
    )
    d.cmd("fill -8 64 -8 8 67 12 minecraft:air")
    d.cmd("tp @p 0.5 64 0.5 0 0")
    d.wait(15)
    d.cmd("setblock 0 65 4 minecraft:stone")
    d.cmd("gamemode adventure @p")
    d.select(4)
    d.fire(15)
    d.cmd("execute if block 0 65 4 minecraft:stone run say MG_ADVENTURE")
    d.cmd("gamemode survival @p")
    d.select(5)
    d.fire(12)
    d.cmd("execute if block 0 65 4 minecraft:stone run say MG_LOW")
    d.select(6)
    d.fire(18)
    d.cmd("execute if block 0 65 4 minecraft:air run say MG_EXACT")
    d.dark_room()
    d.fire(6)
    d.shot("light")
    d.cmd("execute if block 0 65 2 mininggadgets:minerslight run say MG_LIGHT")
    d.wait(5)
    return d.data


def sparse():
    """Check the observed 3x3 threshold and one sustained hold through a tunnel."""
    d = Driver("sparse")
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("fill 0 65 3 1 65 3 stone")
    d.select(7)
    d.fire(44)
    d.shot("low")
    d.cmd(
        "execute if block 0 65 3 stone if block 1 65 3 stone "
        "unless entity @e[type=item] run say MG_SPARSE_LOW"
    )
    d.select(8)
    d.fire(48, "sparse")
    d.shot("cut")
    d.cmd(
        "execute if block 0 65 3 air if block 1 65 3 air "
        "if entity @e[type=item] run say MG_SPARSE_TWO"
    )
    d.cmd("fill 0 65 2 0 65 6 stone")
    d.wait(12)
    d.fire(46)
    d.cmd("execute if block 0 65 2 stone run say MG_SPARSE_LIMIT")
    d.configure()
    d.node("settings.size")
    d.shot("single")
    d.esc()
    d.fire(92, "tunnel")
    d.shot("depth")
    d.cmd(
        "execute if block 0 65 2 air if block 0 65 3 air if block 0 65 4 air "
        "if block 0 65 5 air if block 0 65 6 stone run say MG_HELD_RANGE"
    )
    d.cmd("tp @e[type=item] @p")
    d.wait(32)
    d.cmd("scoreboard objectives add mg dummy")
    d.cmd("execute store result score amount mg run clear @p cobblestone 0")
    d.cmd("execute if score amount mg matches 6 unless entity @e[type=item] run say MG_HELD_COUNT")
    d.cmd("setblock 0 65 3 stone")
    d.wait(24)
    d.cmd("execute if block 0 65 3 stone run say MG_HELD_IDLE")
    d.wait(10)
    return d.data


def laser():
    """Sustained use, release and gamerule changes while using Magnet."""
    d = Driver("laser")
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("setblock 0 65 3 obsidian")
    d.select(4)
    d.wait(12)
    d.shot("aim")
    d.click("down")
    d.wait(34)
    d.shot("beam")
    d.wait(15)
    d.click("up")
    d.wait(14)
    d.shot("released")
    d.cmd("execute if block 0 65 3 obsidian run say MG_STILL")
    d.cmd("fill -1 64 3 1 66 4 diamond_ore")
    d.select(1)
    d.fire(90, "precision")
    d.shot("loot")
    d.cmd(
        'execute if block 0 65 3 air if block 0 65 4 diamond_ore if entity @p[nbt={Inventory:[{id:"minecraft:diamond",count:9}]}] run say MG_NINE'
    )
    d.cmd("fill -1 64 3 1 66 4 stone")
    d.cmd("gamerule minecraft:block_drops false")
    d.wait(15)
    d.fire(34)
    d.cmd(
        'execute if block 0 65 3 air if block 0 65 4 stone unless entity @p[nbt={Inventory:[{id:"minecraft:cobblestone"}]}] unless entity @e[type=item] run say MG_NODROPS'
    )
    d.cmd("gamerule minecraft:block_drops true")
    d.wait(15)
    d.fire(34)
    d.cmd(
        'execute if block 0 65 4 air if entity @p[nbt={Inventory:[{id:"minecraft:cobblestone",count:9}]}] run say MG_NEXT'
    )
    d.wait(5)
    return d.data


def safety():
    """A protected center, left-click, simulation pause, slot change and occlusion."""
    d = Driver("safety")
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("fill -1 64 3 1 66 3 diamond_ore")
    d.cmd("setblock 0 65 3 bedrock")
    d.select(1)
    d.fire(54)
    d.shot("blocked")
    d.cmd(
        "execute if block 0 65 3 bedrock if block 1 66 3 diamond_ore if block -1 64 3 diamond_ore unless items entity @p hotbar.* diamond run say MG_BEDROCK"
    )
    d.cmd("fill -1 64 3 1 66 3 air")
    d.cmd("setblock 0 65 3 stone")
    d.select(4)
    d.click("down", "left")
    d.wait(45)
    d.click("up", "left")
    d.wait(12)
    d.cmd("execute if block 0 65 3 stone unless entity @e[type=item] run say MG_LEFT")
    d.cmd("tick freeze")
    d.wait(5)
    d.click("down")
    d.wait(22)
    d.shot("paused")
    d.cmd("execute if block 0 65 3 stone run say MG_PAUSE")
    d.cmd("tick step 2")
    d.wait(12)
    d.cmd("execute if block 0 65 3 stone run say MG_PARTIAL")
    d.cmd("tick step 8")
    d.wait(15)
    d.cmd("execute if block 0 65 3 air run say MG_STEPPED")
    d.click("up")
    d.cmd("tick unfreeze")
    d.wait(9)
    d.cmd("setblock 0 65 3 obsidian")
    d.click("down")
    d.wait(18)
    d.select(9)
    d.wait(10)
    d.click("up")
    d.wait(10)
    d.cmd("setblock 0 65 3 dirt")
    d.select(4)
    d.wait(20)
    d.shot("released")
    d.cmd("execute if block 0 65 3 dirt run say MG_STOPPED")
    d.cmd("gamemode adventure @p")
    d.fire(12)
    d.cmd("execute if block 0 65 3 dirt run say MG_LOCK")
    d.cmd("gamemode survival @p")
    d.cmd("setblock 0 65 3 stone")
    d.cmd("setblock 1 65 3 oak_stairs[waterlogged=true]")
    d.select(2)
    d.fire(20)
    d.cmd(
        "execute unless block 0 65 3 stone if block 1 65 3 oak_stairs[waterlogged=true] run say MG_WATERLOGGED"
    )
    d.cmd("fill -5 64 1 6 67 6 air")
    d.cmd("setblock 0 65 3 stone")
    d.cmd("setblock 0 65 2 glass")
    d.select(4)
    d.fire(3)
    d.wait(12)
    d.cmd("execute if block 0 65 3 stone run say MG_OCCLUSION")
    d.wait(5)
    return d.data


def tool():
    """A powered gadget with its tool rules removed must respect harvest checks."""
    d = Driver("tool")
    gadget = "mininggadget_simple[minecraft:tool={rules:[],default_mining_speed:1.0f,damage_per_block:0}]"
    d.table_setup([gadget, "upgrade_battery_creative", "upgrade_magnet"])
    for i in range(3):
        d.inv(i)
    d.hover("table.gadget")
    d.shot("tool")
    d.node("table.gadget", True)
    d.esc()
    d.wait(12)
    d.cmd("setblock 0 65 3 diamond_ore")
    d.select(1)
    d.cmd(
        f"execute if items entity @p weapon.mainhand mininggadgets:{gadget} run say MG_CUSTOM_TOOL"
    )
    d.fire(54)
    d.shot("refused")
    d.cmd(
        "execute if block 0 65 3 diamond_ore unless items entity @p hotbar.* diamond "
        "unless items entity @p inventory.* diamond unless entity @e[type=item] run say MG_TOOL_DENIED"
    )
    d.cmd("setblock 0 65 3 dirt")
    d.key("f")
    d.wait(13)
    d.fire(20)
    d.shot("offhand")
    d.cmd(
        "execute if items entity @p weapon.offhand mininggadgets:mininggadget_simple "
        "if block 0 65 3 dirt run say MG_OFFHAND"
    )
    d.key("f")
    d.wait(13)
    d.cmd("gamemode adventure @p")
    d.wait(10)
    d.fire(18)
    d.cmd(
        "execute if items entity @p weapon.mainhand mininggadgets:mininggadget_simple "
        "if block 0 65 3 dirt run say MG_ADVENTURE_TOOL"
    )
    d.cmd("gamemode survival @p")
    d.wait(12)
    d.fire(18)
    d.shot("allowed")
    d.cmd("execute if block 0 65 3 air if items entity @p hotbar.* dirt run say MG_HARVESTABLE")
    d.wait(10)
    return d.data


def deny():
    """Use the veto fixture to cancel a center and a peripheral block."""
    d = Driver("deny")
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("fill -1 64 3 1 66 3 minecraft:diamond_ore")
    d.wait(12)
    d.fire(52, "veto")
    d.shot("center")
    d.cmd(
        'execute if block 0 65 3 diamond_ore if block 1 66 3 diamond_ore if block -1 64 3 diamond_ore unless entity @p[nbt={Inventory:[{id:"minecraft:diamond"}]}] run say MG_DENIED_CENTER'
    )
    d.cmd("fill -1 64 3 1 66 3 minecraft:stone")
    d.wait(8)
    d.fire(35, "vetoSide")
    d.cmd(
        'execute if block 0 65 3 air if block 1 65 3 stone if block -1 65 3 air if entity @p[nbt={Inventory:[{id:"minecraft:cobblestone",count:8}]}] run say MG_DENIED_SIDE'
    )
    d.cmd("setblock 0 65 3 minecraft:stone")
    d.cmd("setblock 1 65 3 minecraft:water")
    d.select(2)
    d.fire(24)
    d.cmd("execute if block 1 65 3 minecraft:water run say MG_NO_ICE")
    d.dark_room()
    d.fire(6)
    d.shot("dark")
    d.cmd("execute unless block 0 65 2 mininggadgets:minerslight run say MG_NO_LIGHT")
    d.wait(5)
    return d.data


def overflow():
    """Preserve the single loot roll with all 36 player slots occupied."""
    d = Driver("overflow")
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("scoreboard objectives add mg dummy")
    for i in range(1, 36):
        slot = f"hotbar.{i}" if i < 9 else f"inventory.{i - 9}"
        d.cmd(f"item replace entity @p {slot} with minecraft:stone 64")
    d.cmd("fill -1 64 4 1 66 4 minecraft:diamond_ore")
    d.select(1)
    d.fire(57, "active")
    d.shot("full")
    d.cmd(
        'execute if block 0 65 4 air if entity @e[type=item,nbt={Item:{id:"minecraft:diamond"}}] unless items entity @p hotbar.* diamond unless items entity @p inventory.* diamond run say MG_OVERFLOW'
    )
    d.cmd("clear @p stone")
    # Give-command overflow has velocity. Collect only real diamond drops.
    d.cmd('tp @e[type=item,nbt={Item:{id:"minecraft:diamond"}}] @p')
    d.wait(26)
    d.cmd("execute store result score amount mg run clear @p minecraft:diamond 0")
    d.cmd(
        'execute if score amount mg matches 9 unless entity @e[type=item,nbt={Item:{id:"minecraft:diamond"}}] run say MG_RETURNED_NINE'
    )
    d.shot("recovered")
    d.wait(5)
    return d.data


def invalidation():
    """Revoke sessions on a player mode change or loss of reach."""
    d = Driver("invalidation")
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("setblock 0 65 3 obsidian")
    d.select(4)
    d.click("down")
    d.wait(28)
    d.cmd("gamemode adventure @p")
    d.wait(10)
    d.click("up")
    d.cmd("gamemode survival @p")
    d.cmd("setblock 0 65 3 stone")
    d.wait(28)
    d.cmd("execute if block 0 65 3 stone run say MG_MODE_STOP")
    d.cmd("setblock 0 65 3 obsidian")
    d.click("down")
    d.wait(18)
    d.cmd("tp @p 1048 65 1048 0 0")
    d.click("up")
    d.wait(22)
    d.cmd("tp @p 0.5 64 0.5 0 0")
    d.wait(20)
    d.cmd("setblock 0 65 3 stone")
    d.wait(25)
    d.cmd("execute if block 0 65 3 stone run say MG_MOVED")
    d.cmd("setblock 0 65 3 mininggadgets:modificationtable")
    d.select(9)
    d.open_table()
    d.inv(3)
    d.shot("beforeMove")
    d.cmd("tp @p 7.5 64 0.5 0 0")
    d.wait(25)
    d.shot("outOfReach")
    d.cmd("tp @p 0.5 64 0.5 0 0")
    d.wait(20)
    d.open_table()
    d.node("table.gadget", True)
    d.esc()
    d.wait(14)
    d.cmd("scoreboard objectives add mg dummy")
    d.cmd("execute store result score amount mg run clear @p mininggadgets:mininggadget_simple 0")
    d.cmd("execute if score amount mg matches 4 run say MG_ALL_RETURNED")
    d.wait(5)
    return d.data


def cursor():
    """Manual moves, partial stacks, table close and Creative Battery in survival."""
    d = Driver("cursor")
    d.table_setup(
        [
            "mininggadget",
            "upgrade_battery_creative",
            "upgrade_battery_1",
            "upgrade_magnet 3",
            "upgrade_size_1",
            "upgrade_size_3",
        ]
    )
    d.inv(0, False)
    d.node("table.gadget")
    d.inv(1, False)
    d.node("table.window")
    d.hover("table.upgrade.upgrade_battery_creative")
    d.shot("creativeCell")
    d.inv(2)
    d.hover("table.upgrade.upgrade_battery_creative")
    d.node("table.hotbar_3", False, "right")
    d.node("table.window")
    d.shot("afterInstall")
    d.esc()
    d.wait(16)
    d.cmd(
        "execute if items entity @p hotbar.* mininggadgets:upgrade_battery_1 unless items entity @p hotbar.* mininggadgets:upgrade_battery_creative run say MG_DUPLICATE_REFUSED"
    )
    d.cmd("scoreboard objectives add mg dummy")
    d.cmd("execute store result score amount mg run clear @p mininggadgets:upgrade_magnet 0")
    d.cmd("execute if score amount mg matches 2 run say MG_CURSOR")
    d.open_table()
    d.hover("table.upgrade.upgrade_magnet")
    d.shot("afterClose")
    d.node("table.gadget", True)
    d.esc()
    d.wait(12)
    d.cmd("setblock 0 65 3 stone")
    d.select(1)
    d.fire(22)
    d.cmd(
        "execute if block 0 65 3 air if items entity @p hotbar.* minecraft:cobblestone run say MG_INFINITE"
    )
    d.cmd("setblock 0 65 3 mininggadgets:modificationtable")
    d.select(9)
    d.open_table()
    d.inv(0)
    d.node("table.upgrade.upgrade_battery_creative")
    d.node("table.upgrade.upgrade_magnet")
    d.node("table.gadget", True)
    d.esc()
    d.wait(16)
    d.cmd("execute store result score amount mg run clear @p mininggadgets:upgrade_magnet 0")
    d.cmd("execute if score amount mg matches 3 run say MG_ALL_CARDS")
    d.cmd("execute store result score amount mg run clear @p mininggadgets:mininggadget 0")
    d.cmd("execute if score amount mg matches 1 run say MG_ONE_TOOL")
    d.cmd("setblock 0 65 3 stone")

    d.wait(5)
    return d.data


def battery():
    """Duplicate rejection, removal and tier replacement across a table reopen."""
    d = Driver("menuprobe")
    d.table_setup(
        [
            "mininggadget_simple",
            "upgrade_battery_1",
            "upgrade_battery_2",
            "upgrade_size_3",
            "upgrade_range_3",
            "upgrade_magnet",
            "upgrade_silk",
            "upgrade_void_junk",
        ]
    )
    d.inv(0)
    d.shot("tableInserted")
    d.inv(1)
    d.shot("battery")
    d.inv(2)
    d.shot("duplicate")
    d.hover("table.upgrade.upgrade_battery_1")
    d.shot("tooltip")
    d.esc()
    d.open_table()
    d.shot("reopen")
    d.node("table.upgrade.upgrade_battery_1")
    d.inv(2)
    for i in [3, 4, 5, 6, 7]:
        d.inv(i)
    d.shot("all")
    d.node("table.gadget", True)
    d.shot("taken")
    d.esc()
    d.cmd(
        "execute if items entity @p hotbar.* mininggadgets:mininggadget_simple run say MG_RECOVERED"
    )
    d.cmd(
        "execute if items entity @p hotbar.* mininggadgets:upgrade_battery_1 unless items entity @p hotbar.* mininggadgets:upgrade_battery_2 run say MG_REPLACED"
    )
    d.wait(5)
    return d.data


def menu(scale=2):
    """Native table, settings, visuals and filter interactions at a chosen scale."""
    d = Driver("menu" + str(scale))
    d.data["options"] = {"guiScale": scale}
    d.table_setup(
        [
            "mininggadget_simple",
            "upgrade_battery_1",
            "upgrade_size_3",
            "upgrade_range_3",
            "upgrade_void_junk",
            "upgrade_freezing",
            "upgrade_fortune_1",
            "upgrade_silk",
        ]
    )
    d.inv(0)
    d.shot("inserted")
    d.inv(1)
    d.hover("table.upgrade.upgrade_battery_1")
    d.shot("module")
    for i in range(2, 8):
        d.inv(i)
    d.hover("table.gadget")
    d.shot("all")
    d.key("shift", "down")
    d.wait(5)
    d.shot("expanded")
    d.key("shift", "up")
    d.wait(4)
    d.node("table.gadget", True)
    d.esc()
    d.cmd("setblock 0 65 3 air")
    d.select(1)
    d.wait(12)
    d.shot("held")
    d.configure()
    d.node("settings.size")
    d.node("settings.size")
    d.node("settings.mode")
    d.node("settings.precision")
    d.node("settings.range")
    d.node("settings.volume")
    d.node("settings.freeze_delay")
    d.node("settings.toggle.upgrade_silk")
    d.hover("settings.list_mode")
    d.shot("enabledSilk")
    d.node("settings.list_mode")
    d.shot("black")
    d.node("settings.visuals")
    d.shot("preview")
    d.node("visuals.style")
    d.node("visuals.outer.g")
    d.node("visuals.inner.b")
    d.shot("colors")
    d.esc()
    d.cmd("item replace entity @p hotbar.1 with minecraft:diamond 23")
    d.configure("settings2")
    d.node("settings.filters")
    d.shot("filters0")
    d.node("filter.hotbar_1", True)
    d.hover("filter.slot_12")
    d.shot("copied")
    d.node("filter.hotbar_1")
    d.node("filter.slot_1")
    d.hover("filter.slot_12")
    d.shot("cursor")
    d.node("filter.hotbar_1")
    d.node("filter.slot_0")
    d.hover("filter.slot_12")
    d.shot("returned")
    d.esc()
    d.wait(7)
    d.cmd(
        'execute if entity @p[nbt={Inventory:[{id:"minecraft:diamond",count:23}]}] run say MG_FILTERS'
    )
    d.cmd("execute if items entity @p hotbar.0 mininggadgets:mininggadget_simple run say MG_TOOL")
    d.cmd("item replace entity @p hotbar.2 with mininggadgets:mininggadget_simple")
    d.select(3)
    d.wait(11)
    d.configure("base")
    d.esc()
    d.select(2)
    d.wait(11)
    d.shot("normal")
    d.cmd("execute if items entity @p hotbar.1 diamond run say MG_NORMAL")
    d.wait(5)
    return d.data


def fortune():
    """Reach 20, 49-block harvest, mutually exclusive enchantments and both lists."""
    d = Driver("fortune")
    d.arena()
    d.cmd("setblock 0 65 3 mininggadgets:modificationtable")
    d.cmd("gamemode survival @p")
    for i, k in enumerate(
        [
            "upgrade_magnet",
            "upgrade_silk",
            "upgrade_fortune_3",
            None,
            "upgrade_range_3",
            "upgrade_size_3",
            "upgrade_efficiency_5",
            "upgrade_void_junk",
        ]
    ):
        if k:
            d.cmd(f"item replace entity @p hotbar.{i} with mininggadgets:{k}")
    d.wait(15)
    d.select(9)
    d.open_table()
    for i in [3, 0, 1, 2, 4, 5, 6, 7]:
        d.inv(i)
    d.shot("loaded")
    d.node("table.gadget", True)
    d.esc()
    d.select(1)
    d.cmd("setblock 0 65 3 air")
    d.cmd("fill -3 64 20 3 70 20 diamond_ore")
    d.fire(48, "extended")
    d.shot("silk")
    d.cmd(
        'execute if block -3 64 20 air if block 3 70 20 air if entity @p[nbt={Inventory:[{id:"minecraft:diamond_ore",count:49}]}] unless items entity @p hotbar.* diamond run say MG_SILK'
    )
    d.configure("options")
    d.node("settings.toggle.upgrade_fortune_3")
    d.shot("fortune")
    d.esc()
    d.cmd("fill -3 64 20 3 70 20 diamond_ore")
    d.fire(44)
    d.shot("drops")
    d.cmd(
        'execute if block -3 64 20 air if block 3 70 20 air if items entity @p hotbar.* diamond[minecraft:count~{min:50}] if entity @p[nbt={Inventory:[{id:"minecraft:diamond_ore",count:49}]}] run say MG_FORTUNE'
    )
    d.cmd("fill -3 64 21 3 70 21 stone")
    d.fire(30)
    d.cmd("execute if block 0 65 21 stone run say MG_FAR")
    d.cmd("item replace entity @p hotbar.7 with cobblestone 5")
    d.configure("preFilter")
    d.node("settings.filters")
    d.node("filter.hotbar_7", True)
    d.shot("copied")
    d.esc()
    d.cmd("fill -3 64 20 3 70 20 dirt")
    d.cmd("setblock 0 65 20 stone")
    d.fire(27)
    d.shot("keep")
    d.cmd(
        'execute if block 0 65 20 air if block -3 64 20 air unless items entity @p hotbar.* dirt unless entity @e[type=item] if entity @p[nbt={Inventory:[{id:"minecraft:cobblestone",count:6}]}] run say MG_KEEP'
    )
    d.configure("keepList")
    d.node("settings.list_mode")
    d.esc()
    d.cmd("fill -3 64 20 3 70 20 stone")
    d.cmd("setblock 0 65 20 dirt")
    d.fire(29)
    d.shot("destroy")
    d.cmd(
        'execute if block 0 65 20 air if block -3 64 20 air if items entity @p hotbar.* dirt unless entity @e[type=item] if entity @p[nbt={Inventory:[{id:"minecraft:cobblestone",count:6}]}] run say MG_DESTROY'
    )

    d.wait(5)
    return d.data


def reload():
    """Reopen the same save in a second process and break the loaded table."""
    d = Driver("reload")
    d.table_setup(["mininggadget_fancy", "upgrade_battery_3", "upgrade_silk", "upgrade_void_junk"])
    for i in range(4):
        d.inv(i)
    d.shot("stored")
    d.esc()
    d.cmd(
        "execute unless items entity @p inventory.* mininggadgets:mininggadget_fancy unless items entity @p hotbar.* mininggadgets:mininggadget_fancy run say MG_SAVED"
    )
    d.wait(12)
    d.data["relaunch"] = {"reuse_game_dir": True, "world_name": "reload"}
    d.steps = d.data["reload_steps"] = []
    d.wait(18)
    d.cmd("tp @p 0.5 64 0.5 0 0")
    d.wait(9)
    d.select(9)
    d.open_table()
    d.hover("table.upgrade.upgrade_battery_3")
    d.shot("restored")
    d.node("table.gadget", True)
    d.esc()
    d.wait(5)
    d.cmd(
        "execute if items entity @p hotbar.0 mininggadgets:mininggadget_fancy run say MG_RESTORED"
    )
    d.open_table()
    d.inv(0)
    d.shot("second")
    d.esc()
    d.wait(6)
    d.cmd("item replace entity @p hotbar.7 with diamond_pickaxe")
    d.select(8)
    d.click("down", "left")
    d.wait(22)
    d.click("up", "left")
    d.wait(8)
    d.shot("broken")
    d.cmd(
        'execute if block 0 65 3 air if entity @e[type=item,nbt={Item:{id:"mininggadgets:mininggadget_fancy"}}] run say MG_SPILL'
    )
    d.cmd("tp @p 0.5 64 3.5 0 0")
    d.wait(34)
    d.cmd(
        'execute if items entity @p hotbar.* mininggadgets:mininggadget_fancy unless entity @e[type=item,nbt={Item:{id:"mininggadgets:mininggadget_fancy"}}] run say MG_PICKED'
    )
    d.cmd("tp @p 0.5 64 0.5 0 0")
    d.cmd("setblock 0 65 3 mininggadgets:modificationtable")
    d.wait(12)
    d.select(9)
    d.open_table()
    d.shot("afterBreak")
    d.node("table.gadget", True)
    d.esc()
    d.cmd("clear @p mininggadgets:mininggadget_fancy 1")
    d.cmd(
        "execute unless items entity @p inventory.* mininggadgets:mininggadget_fancy unless items entity @p hotbar.* mininggadgets:mininggadget_fancy run say MG_ONLY_ONE"
    )
    d.wait(5)
    return d.data


def craft():
    """Construct an MK1 at the crafting screen, then inspect the creative tab."""
    d = Driver("craft")
    d.data["options"] = {"guiScale": 2}
    d.arena()
    d.cmd("setblock 0 65 3 crafting_table")
    d.cmd("gamemode survival @p")
    for i, it in enumerate(
        [
            "diamond",
            "iron_ingot",
            "gold_ingot",
            "diamond",
            "mininggadgets:upgrade_empty",
            "redstone",
            "diamond",
            "iron_ingot",
            "iron_ingot",
        ]
    ):
        d.cmd(f"item replace entity @p hotbar.{i} with " + it)
    d.wait(15)
    d.select(9)
    d.open_table()
    d.shot("craftEmpty")

    def slot(x, y, shift=False):
        d.act(
            "click",
            space="gui",
            x=x,
            y=y,
            button="left",
            mods=["shift"] if shift else [],
            action="tap",
            hold_ticks=2,
        )
        d.wait(4)

    for i in range(9):
        slot(248 + i * 18, 247)
        slot(270 + i % 3 * 18, 122 + i // 3 * 18)
        if i == 0:
            d.shot("first")
    d.wait(10)
    d.shot("recipe")
    slot(364, 140, True)
    d.wait(10)
    d.shot("crafted")
    d.esc()
    d.wait(10)
    d.cmd(
        "execute if items entity @p hotbar.* mininggadgets:mininggadget_simple unless items entity @p hotbar.* minecraft:diamond unless items entity @p inventory.* minecraft:diamond run say MG_CRAFT"
    )

    d.cmd("gamemode creative @p")
    d.wait(8)
    d.key("e")
    d.wait(14)
    d.shot("creative")
    slot(407, 72)
    d.wait(8)
    d.shot("page")
    slot(237, 97)
    d.wait(8)
    d.shot("gadgets")
    d.act("mouse_move", space="gui", x=311, y=174)
    d.wait(8)
    d.shot("batteryItem")
    d.act("mouse_move", space="gui", x=257, y=138)
    d.wait(8)
    d.shot("creativeCharge")
    slot(257, 138)
    slot(239, 233)
    d.esc()
    d.cmd("gamemode survival @p")
    d.cmd("setblock 0 65 3 stone")
    d.select(1)
    d.fire(24)
    d.shot("used")
    d.cmd(
        "execute if block 0 65 3 air if items entity @p hotbar.0 mininggadgets:mininggadget_simple run say MG_CREATIVE_PAIR"
    )
    d.wait(5)
    return d.data


def interop(reviewed):
    """Install a Battery I and charge past the base capacity with a real station."""
    d = Driver("interop")
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("setblock 0 65 3 mininggadgets:modificationtable")
    d.cmd("setblock 3 65 3 charginggadgets:charging_station")
    d.cmd("item replace entity @p hotbar.6 with mininggadgets:upgrade_battery_1")
    d.cmd("item replace entity @p hotbar.7 with minecraft:coal")
    d.wait(10)
    d.select(9)
    d.open_table()
    d.inv(0)
    d.inv(6)
    d.shot("upgraded")
    d.node("table.gadget", True)
    d.esc()
    d.cmd("tp @p 3.5 64 0.5 0 0")
    d.wait(18)
    d.open_table()
    d.shot("station")
    d.node("station.slot.29", True)
    d.node("station.slot.36", True)
    d.wait(55)
    d.hover("station.slot.1")
    d.shot("charged")
    d.node("station.slot.1", True)
    d.esc()
    d.cmd("tp @p 0.5 64 0.5 0 0")
    d.wait(15)
    d.open_table()
    d.inv(8)
    d.hover("table.gadget")
    d.shot("verified")
    d.node("table.upgrade.upgrade_battery_1")
    d.hover("table.upgrade.upgrade_battery_1")
    d.shot("locked")
    d.node("table.gadget", True)
    d.esc()
    d.cmd(
        "execute unless items entity @p hotbar.* mininggadgets:upgrade_battery_1 unless items entity @p inventory.* mininggadgets:upgrade_battery_1 if items entity @p hotbar.* mininggadgets:mininggadget_simple run say MG_PROTECTED"
    )
    d.cmd("setblock 0 65 3 minecraft:stone")
    d.cmd("setblock 1 65 3 minecraft:water")
    d.cmd("setblock -1 65 3 minecraft:lava")
    d.select(2)
    d.fire(25)
    d.shot("ice")
    if reviewed:
        d.cmd(
            "execute if block 1 65 3 minecraft:packed_ice if block -1 65 3 minecraft:obsidian run say MG_ICE"
        )
    else:
        # With no freezing, water can reach the lava and create vanilla
        # obsidian. Check the original water and the zero-conversion debit.
        d.cmd("execute if block 1 65 3 minecraft:water run say MG_UNFROZEN")
    d.dark_room()
    d.fire(8)
    d.shot("lamp")
    if reviewed:
        d.cmd("execute if block 0 65 2 mininggadgets:minerslight run say MG_LAMP")
    else:
        d.cmd("execute if block 0 65 2 air run say MG_DARK")
    d.wait(5)
    return d.data


def bounds():
    """Charge seven tagged stacks through the actual station, then check their final components."""
    d = Driver("bounds")
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("setblock 0 65 3 charginggadgets:charging_station")
    d.cmd("item replace entity @p hotbar.7 with coal")
    d.wait(10)
    d.select(9)
    d.open_table()
    d.shot("seven")
    for i in range(7):
        d.node(f"station.slot.{29 + i}", True)
        if i == 0:
            d.node("station.slot.36", True)
        d.wait(22)
        d.hover("station.slot.1")
        d.shot(f"sample{i + 1}")
        d.node("station.slot.1", True)
    d.esc()
    d.cmd("item replace entity @p weapon.offhand with emerald")
    d.wait(15)
    d.cmd("execute if items entity @p weapon.offhand emerald run say MG_END_PROBE")
    d.wait(10)
    return d.data


def models():
    """Use all three physical tools against obsidian, releasing before a break."""
    d = Driver("models")
    d.data["options"] = {"guiScale": 2}
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("setblock 0 65 3 obsidian")
    for model, slot in enumerate((4, 2, 3), start=1):
        d.select(slot)
        d.wait(24)
        d.shot(f"mk{model}")
        d.click("down")
        d.wait(26)
        d.shot(f"beam{model}")
        d.click("up")
        d.wait(15)
    d.cmd("execute if block 0 65 3 obsidian run say MG_VISUAL")
    d.select(7)
    d.wait(25)
    d.shot("noTool")
    d.wait(5)
    return d.data


def death():
    """Remove an active use on death and require a fresh press after immediate respawn."""
    d = Driver("death")
    d.arena()
    d.cmd("gamemode survival @p")
    d.cmd("scoreboard objectives add died deathCount")
    d.cmd("gamerule minecraft:immediate_respawn true")
    d.cmd("spawnpoint @p 0 64 0 0")
    d.cmd("setblock 0 65 3 obsidian")
    d.select(4)
    d.click("down")
    d.wait(25)
    d.shot("before")
    d.cmd("kill @p")
    d.click("up")
    d.wait(27)
    d.shot("respawned")
    d.cmd("tp @p 0.5 64 0.5 0 0")
    d.wait(10)
    d.cmd("execute if entity @p[scores={died=1}] if block 0 65 3 obsidian run say MG_LIFE")
    d.cmd("setblock 0 65 3 stone")
    d.wait(30)
    d.shot("idle")
    d.cmd(
        "execute if block 0 65 3 stone if items entity @p hotbar.3 mininggadgets:mininggadget_simple run say MG_IDLE"
    )
    d.select(4)
    d.fire(28)
    d.cmd("execute if block 0 65 3 air run say MG_FRESH_USE")
    d.wait(5)
    return d.data
