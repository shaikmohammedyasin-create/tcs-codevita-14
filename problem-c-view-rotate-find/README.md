# Problem C: View Rotate Find

## Overview
Given a grid of shape IDs (`1` to `50` from a reference chart) and a 1-indexed clockwise rotation step `K`, rotate every cell's shape by `((K - 1) mod 4) × 90°`, replace each rotated shape with its matching chart ID (or `0` if absent), and return the sum—or `-1` if the matrix is invalid.

## Approach & Data Structures
- **Rotation Lookup Table (`ROT`):** A precomputed dictionary mapping each of the `50` reference shapes to its 4-tuple `(rot1_0deg, rot2_90cw, rot3_180cw, rot4_270cw)` of resulting shape IDs (`0` when a rotated orientation does not appear in the reference chart).
- **Single-Pass Validation (`seen`):** Iterates through all `R × C` matrix entries, checking range (`1 <= val <= 50`) and uniqueness via a `set` while accumulating `ROT[val][(k - 1) % 4]`.

## Edge Cases Handled
- Outputs `-1` immediately if any cell falls outside `[1, 50]` or appears more than once (including whenever `R * C > 50`).
- Handles periodic rotation counts `1 <= K <= 50` cleanly via `(k - 1) % 4`.
- Shapes that rotate into an unmapped orientation contribute `0` to the total sum.

## Complexity
- **Time Complexity:** $O(R \cdot C)$ ($R \le 20, C \le 30$).
- **Space Complexity:** $O(R \cdot C)$ for storing seen shape IDs and input tokens (plus the constant `50`-entry table).

## How to Run
```bash
python3 view_rotate_find.py < input.txt
```
