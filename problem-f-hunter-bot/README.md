# Problem F: Hunter Bot

## Overview
Simulate a simultaneous turn-based grid battle where named robots move, claim checkpoints for strength/range upgrades and revival points, reflect laser beams off `/` and `\` mirrors, and battle opposing teams. Output the surviving robot with the highest strength (tie-broken lexicographically by name), or `0` if none survive.

## Approach & Data Structures
- **Grid & Robot State (`grid`, `robots`, `checkpoints`):** Stores obstacles (`#`) and mirrors (`/`, `\`) on the `R × C` grid, tracks checkpoints separately from floor cells, and keeps per-robot position, direction, strength, range, cooldown, alive flag, and saved revival snapshot.
- **4-Stage Turn Loop:**
  1. **Simultaneous Movement:** Executes `F`, `L`, or `R` (`dir ± 1 mod 4`), updating direction even when movement is blocked by walls, obstacles, or mirrors.
  2. **Checkpoint Collection:** Any active robots stepping onto an unclaimed checkpoint simultaneously gain `+10` strength, `+1` laser range, and update their revival point before the checkpoint is marked claimed (`collected_cp`).
  3. **Simultaneous Combat:** Resolves both laser raycasts (reflection via `3 - d` for `\` and `d ^ 1` for `/`, consuming `1` range per non-mirror cell) and same-cell opposing-team encounters using pre-combat strengths (`pre_str`).
  4. **Revival & Cooldowns:** Killers gain `+5` strength per kill and set cooldown to `S`; non-killers decrement positive cooldowns by `1`; destroyed robots with a checkpoint restore their saved `(r, c, dir, strength)` while retaining current laser range (and receive cooldown `S` on tie revivals).

## Edge Cases Handled
- Mirrors reflect beams without consuming laser range, while same-team robots block beams without taking damage.
- Robots destroyed on a turn still shoot and block lasers during that same turn's combat phase.
- Robots with shorter command sequences remain stationary without turning on later turns.

## Complexity
- **Time Complexity:** $O(L_{\text{cmd}} \cdot K \cdot (R + C))$ for $L_{\text{cmd}}$ max commands, $K \le 5$ robots, and $7 \le R, C \le 11$.
- **Space Complexity:** $O(R \cdot C + K)$ for the grid and robot state records.

## How to Run
```bash
python3 hunter_bot.py < input.txt
```
