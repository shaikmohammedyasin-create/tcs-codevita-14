# Problem B: Ambulance Path

## Overview
Find the earliest arrival route from a hospital (`S`) to an accident site (`D`) across a bidirectional road network whose travel times and closures change at scheduled timestamps. Ties in arrival time are broken first by fewest locations visited, then lexicographically by the sequence of location IDs.

## Approach & Data Structures
- **Piecewise-Constant Road Intervals (`intervals`):** Each road's initial weight and sorted schedule changes are converted into open `(lo, hi, w)` intervals; `earliest_arrive` computes the best departure at or after arrival time `t_arr`, and `latest_dep` finds the latest departure that still meets a downstream deadline `t_limit`.
- **Phase 1 — Dijkstra (`dist`, `pq`):** Finds the global minimum arrival time `t_opt` at `D`, since waiting at any location is always free and earlier arrival is never worse for time alone.
- **Phase 2 — Backward DP (`latest`):** Computes `latest[rem][u]`, the latest time one can be at `u` and still reach `D` by `t_opt` in `rem` edges. The smallest `rem` with `latest[rem][S] >= 0` gives the exact minimum path length `l_opt` (and guarantees distinct locations, since any cycle would admit a shorter path).
- **Phase 3 — Greedy Lexicographical Reconstruction:** Walks forward from `S` for `l_opt` steps, picking the smallest neighbor `nxt` whose earliest arrival time satisfies `best_arr <= latest[l_opt - step][nxt]`.

## Edge Cases Handled
- `S == D` outputs `0`, `S`, and `1` immediately.
- Unreachable destinations (`t_opt == INF` or `M = 0` with `S != D`) output `NO ROUTE`.
- Parallel roads between the same endpoints are grouped in `adj_map` during reconstruction.
- Correctly resolves cases where a slower intermediate route catches up at a downstream road opening and wins on fewer locations or smaller lexicographical order.

## Complexity
- **Time Complexity:** $O((N + M \cdot K) \log N + N \cdot M \cdot K)$ for $N \le 50$ locations, $M \le 100$ roads, and $K \le 15$ changes per road.
- **Space Complexity:** $O(N^2 + M \cdot K)$ for the DP table and road intervals.

## How to Run
```bash
python3 ambulance_path.py < input.txt
```
