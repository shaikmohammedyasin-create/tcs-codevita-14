import sys

DIR_MAP = {"north": 0, "east": 1, "south": 2, "west": 3}
DR = (-1, 0, 1, 0)
DC = (0, 1, 0, -1)


def main():
    lines = [ln.strip() for ln in sys.stdin.read().splitlines() if ln.strip()]
    if not lines:
        return

    idx = 0
    r_cnt, c_cnt = map(int, lines[idx].split())
    idx += 1

    grid = []
    robot_pos = {}
    checkpoints = set()
    for r in range(r_cnt):
        row = lines[idx].split()
        idx += 1
        clean_row = []
        for c, cell in enumerate(row):
            if cell in (".", "#", "/", "\\"):
                clean_row.append(cell)
            elif cell[0] == "c" and cell[1:].isdigit():
                checkpoints.add((r, c))
                clean_row.append(".")
            else:
                robot_pos[cell] = (r, c)
                clean_row.append(".")
        grid.append(clean_row)

    laser_range, cooldown_val = map(int, lines[idx].split())
    idx += 1

    names = lines[idx].split()
    idx += 1
    num_robots = len(names)

    cmds = {}
    for name in names:
        cmds[name] = lines[idx].strip()
        idx += 1

    dirs = {}
    for _ in range(num_robots):
        nm, dstr = lines[idx].split()
        idx += 1
        dirs[nm] = DIR_MAP[dstr.lower()]

    robots = {}
    for name in names:
        rr, cc = robot_pos[name]
        robots[name] = {
            "name": name,
            "team": name[0],
            "r": rr,
            "c": cc,
            "dir": dirs[name],
            "strength": 0,
            "range": laser_range,
            "cooldown": 0,
            "alive": True,
            "revive": None,
            "cmds": cmds[name],
        }

    collected_cp = set()
    max_turns = max((len(cmds[nm]) for nm in names), default=0)

    for turn in range(max_turns):
        alive_list = [robots[nm] for nm in names if robots[nm]["alive"]]
        if not alive_list:
            break

        for rob in alive_list:
            if turn < len(rob["cmds"]):
                ch = rob["cmds"][turn]
                if ch == "L":
                    rob["dir"] = (rob["dir"] - 1) % 4
                elif ch == "R":
                    rob["dir"] = (rob["dir"] + 1) % 4
                nr = rob["r"] + DR[rob["dir"]]
                nc = rob["c"] + DC[rob["dir"]]
                if 0 <= nr < r_cnt and 0 <= nc < c_cnt and grid[nr][nc] == ".":
                    rob["r"] = nr
                    rob["c"] = nc

        newly_collected = set()
        for rob in alive_list:
            pos = (rob["r"], rob["c"])
            if pos in checkpoints and pos not in collected_cp:
                rob["strength"] += 10
                rob["range"] += 1
                rob["revive"] = (rob["r"], rob["c"], rob["dir"], rob["strength"])
                newly_collected.add(pos)
        collected_cp.update(newly_collected)

        pre_str = {rob["name"]: rob["strength"] for rob in alive_list}
        cell_occ = {}
        for rob in alive_list:
            cell_occ.setdefault((rob["r"], rob["c"]), []).append(rob)

        hits = {rob["name"]: set() for rob in alive_list}

        for rob in alive_list:
            if rob["cooldown"] != 0:
                continue
            cr, cc = rob["r"], rob["c"]
            d = rob["dir"]
            rem = rob["range"]
            while True:
                cr += DR[d]
                cc += DC[d]
                if cr < 0 or cr >= r_cnt or cc < 0 or cc >= c_cnt:
                    break
                cell = grid[cr][cc]
                if cell == "#":
                    break
                if cell == "\\":
                    d = 3 - d
                    continue
                if cell == "/":
                    d = d ^ 1
                    continue
                if rem <= 0:
                    break
                rem -= 1
                occ = cell_occ.get((cr, cc))
                if occ:
                    for target in occ:
                        if target["team"] != rob["team"]:
                            hits[rob["name"]].add(target["name"])
                    break
                if rem == 0:
                    break

        for occ in cell_occ.values():
            if len(occ) > 1:
                for i in range(len(occ)):
                    for j in range(i + 1, len(occ)):
                        a, b = occ[i], occ[j]
                        if a["team"] != b["team"]:
                            hits[a["name"]].add(b["name"])
                            hits[b["name"]].add(a["name"])

        destroyed = set()
        tied_destroyed = set()
        kills = {rob["name"]: 0 for rob in alive_list}

        pairs = set()
        for a_nm, tset in hits.items():
            for b_nm in tset:
                pair = (a_nm, b_nm) if a_nm < b_nm else (b_nm, a_nm)
                pairs.add(pair)

        for a_nm, b_nm in pairs:
            a_hits_b = b_nm in hits[a_nm]
            b_hits_a = a_nm in hits[b_nm]
            if a_hits_b and b_hits_a:
                if pre_str[a_nm] > pre_str[b_nm]:
                    destroyed.add(b_nm)
                    kills[a_nm] += 1
                elif pre_str[b_nm] > pre_str[a_nm]:
                    destroyed.add(a_nm)
                    kills[b_nm] += 1
                else:
                    destroyed.add(a_nm)
                    destroyed.add(b_nm)
                    tied_destroyed.add(a_nm)
                    tied_destroyed.add(b_nm)
            elif a_hits_b:
                destroyed.add(b_nm)
                kills[a_nm] += 1
            elif b_hits_a:
                destroyed.add(a_nm)
                kills[b_nm] += 1

        for rob in alive_list:
            nm = rob["name"]
            if kills[nm] > 0:
                rob["strength"] += 5 * kills[nm]
                rob["cooldown"] = cooldown_val
            elif rob["cooldown"] > 0:
                rob["cooldown"] -= 1

        for nm in destroyed:
            rob = robots[nm]
            if rob["revive"] is not None:
                rr, rc, rd, rs = rob["revive"]
                rob["r"] = rr
                rob["c"] = rc
                rob["dir"] = rd
                rob["strength"] = rs
                if nm in tied_destroyed:
                    rob["cooldown"] = cooldown_val
            else:
                rob["alive"] = False

    survivors = [robots[nm] for nm in names if robots[nm]["alive"]]
    if not survivors:
        sys.stdout.write("0")
        return

    survivors.sort(key=lambda r: (-r["strength"], r["name"]))
    best = survivors[0]
    sys.stdout.write(f"{best['name']} {best['strength']}")


if __name__ == "__main__":
    main()
