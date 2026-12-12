# Problem D: Magnetic Path

## Overview
Find the minimum number of magnetic rods needed to travel from a Source coordinate to a Destination coordinate. Rods may rotate in 90-degree increments around their centers up to their `rotationSteps` limit, and consecutive rods can only connect when opposite poles meet at the exact same integer coordinate with combined strength at least `requiredStrength`.

## Approach & Data Structures
- **Integer Rotation Enumeration (`pts`):** Using doubled center coordinates `(cx2, cy2)` and pole offset `(dx2, dy2)`, `90°` rotations yield integer coordinates if and only if `((nx + rx + ny + ry) & 1) == 0`; invalid non-integer placements are discarded and duplicate orientations are deduplicated.
- **Dual-Mode BFS (`mode in (0, 1)`):** Since opposite poles must connect (`S -> N` or `N -> S`), every rod along a valid path is traversed in the same pole direction (`N -> S` or `S -> N`). Separate breadth-first searches over `(rod_id, orientation)` states indexed in `by_entry` find the shortest valid chain.

## Edge Cases Handled
- `Source == Destination` returns `0` immediately.
- Strength requirement is bypassed at Source and Destination (single-rod direct paths return `1` regardless of pole strengths).
- Prevents back-to-back reuse of the same rod (`rid_v == rid_u`) while still allowing a rod to be visited again later in a different or same orientation.
- Rejects `90°` rotations whose half-integer centers produce non-integer pole coordinates while still permitting `180°` flips when `rotationSteps == 2`.

## Complexity
- **Time Complexity:** $O(N^2)$ worst case across at most $8N$ orientation states ($N \le 50$).
- **Space Complexity:** $O(N)$ for the orientation list, entry index map, and BFS distance array.

## How to Run
```bash
python3 magnetic_path.py < input.txt
```
