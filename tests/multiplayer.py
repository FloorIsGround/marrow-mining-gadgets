"""Two synchronized, non-operator clients sharing a wall and a table."""


def scenario(is_a):
    s = []
    expected = []

    def step(kind, **kwargs):
        s.append(dict(type=kind, **kwargs))

    def barrier(name):
        step("barrier", name=name, timeout_ms=120000)

    def cmd(text, assertion=None, delay=250):
        if is_a:
            props = {"text": text, "wait_ms": delay}
            if assertion:
                props["expect_log"] = assertion
                props["timeout_ms"] = 10000
            step("server_cmd", **props)

    def wait(ms=650):
        step("wait", ms=ms)

    def shot(n):
        expected.append(n + ".png")
        step("screenshot", file=expected[-1])

    def key(k):
        step("act", action={"type": "key", "key": k, "action": "tap"})
        wait(450)

    def click(action="tap", x=320, y=180, shift=False):
        item = {
            "type": "click",
            "button": "right" if y == 180 else "left",
            "action": action,
            "space": "gui",
            "x": x,
            "y": y,
        }
        if shift:
            item.update(mods=["shift"], hold_ticks=4)
        step("act", action=item)

    def count(item, total, signal):
        cmd(f"execute store result score amount mg run clear @a {item} 0")
        cmd(f"execute if score amount mg matches {total} run say {signal}", signal)

    barrier("online")
    cmd("scoreboard objectives add mg dummy")
    cmd("fill -8 63 -8 8 63 12 stone")
    cmd("gamemode survival @a")
    cmd("tp MinerA 0.5 64 0.5 0 0")
    cmd("tp MinerB 2.5 64 1.5 50 0")
    cmd("setblock 0 65 3 obsidian")
    barrier("placed")
    key("4")
    wait()
    if is_a:
        click("down")
    barrier("start")
    wait(1450)
    shot("local" if is_a else "remote")
    barrier("observed")
    if is_a:
        click("up")
    wait(850)
    cmd("execute if block 0 65 3 obsidian run say MG_RELEASE", "MG_RELEASE")
    cmd("fill -1 64 3 1 66 3 diamond_ore")
    cmd("fill -1 64 4 1 66 4 bedrock")
    cmd("tp MinerA -0.5 64 0.5 -18.435 0")
    cmd("tp MinerB 1.5 64 0.5 18.435 0")
    barrier("wall")
    key("1")
    wait()
    barrier("synchronized")
    click("down")
    wait(3650)
    click("up")
    wait(1100)
    shot("loot")
    barrier("mined")
    cmd("execute if block 0 65 3 air if block 0 65 4 bedrock run say MG_SINGLE", "MG_SINGLE")
    count("minecraft:diamond", 9, "MG_NINE")
    cmd("fill -1 64 3 1 66 4 air")
    cmd("setblock 0 65 3 mininggadgets:modificationtable")
    cmd("item replace entity MinerA hotbar.6 with mininggadgets:upgrade_battery_2")
    cmd("item replace entity MinerB hotbar.6 with mininggadgets:upgrade_silk")
    barrier("bench")
    key("9")
    click()
    wait(1200)
    shot("empty")
    step("state", save_as="open.json")
    barrier("open")
    if is_a:
        click(x=248 + 18 * 3, y=247, shift=True)
    wait(1000)
    barrier("inserted")
    if not is_a:
        click(x=248 + 18 * 6, y=247, shift=True)
    wait(900)
    barrier("silked")
    if is_a:
        click(x=248 + 18 * 6, y=247, shift=True)
    wait(1200)
    shot("shared")
    barrier("remove")
    click(x=224, y=189, shift=True)
    wait(1100)
    shot("removed")
    key("escape")
    wait()
    barrier("closed")
    count("mininggadgets:mininggadget_simple", 8, "MG_EXACT_EIGHT")
    cmd(
        "execute unless items entity @a hotbar.* mininggadgets:upgrade_battery_2 "
        "unless items entity @a inventory.* mininggadgets:upgrade_battery_2 "
        "unless items entity @a hotbar.* mininggadgets:upgrade_silk "
        "unless items entity @a inventory.* mininggadgets:upgrade_silk "
        "unless entity @e[type=item] run say MG_SPENT",
        "MG_SPENT",
    )
    barrier("checked")

    # Quit the second client during a real, unfinished use. The first
    # keeps the server and the target chunk loaded across the disconnect.
    cmd("setblock 0 65 3 obsidian")
    cmd("tp MinerA 2.5 64 1.5 50 0")
    cmd("tp MinerB 0.5 64 0.5 0 0")
    barrier("disconnect-target")
    if not is_a:
        key("2")
        wait()
        click("down")
    barrier("firing")
    wait(1400)
    shot("beforeDisconnect")
    barrier("seen")
    if not is_a:
        step("disconnect", timeout_ms=45000)
    barrier("left")
    cmd(
        "execute unless entity @a[name=MinerB] if block 0 65 3 obsidian run say MG_LOGOUT",
        "MG_LOGOUT",
    )
    cmd("setblock 0 65 3 dirt")
    if is_a:
        wait(1200)
        shot("quiet")
    barrier("offline")
    if not is_a:
        step("reconnect", timeout_ms=100000)
    barrier("back")
    wait(1300)
    shot("afterReconnect")
    cmd(
        "execute if entity @a[name=MinerB] if block 0 65 3 dirt run say MG_IDLE_REJOIN",
        "MG_IDLE_REJOIN",
    )
    count("mininggadgets:mininggadget_fancy", 2, "MG_EXACT_TWO")
    count("mininggadgets:mininggadget_simple", 8, "MG_REJOIN_COUNT")
    barrier("restored")
    if not is_a:
        key("2")
        click("down")
        wait(950)
        click("up")
    barrier("reused")
    cmd("execute if block 0 65 3 air run say MG_ACTIVE_REJOIN", "MG_ACTIVE_REJOIN")
    barrier("done")
    name = "MinerA" if is_a else "MinerB"
    return {
        "name": name,
        "op": False,
        "steps": s,
        "expect_logs": ["laser drawn local=true" if is_a else "laser drawn local=false"],
        "expect_shots": expected,
        "forbid_logs": ["MG_UNSAFE", "CMD_EXEC_FAIL", "MOD_TRAP"],
    }
