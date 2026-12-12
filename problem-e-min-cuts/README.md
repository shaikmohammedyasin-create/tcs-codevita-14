# Problem E: Min Cuts

## Overview
Given two 2D geometric shapes (`Shape A` and `Shape B`) defined by line segments that may enclose filled faces and internal lines, find the minimum number of straight cuts needed to trim `Shape A` into a piece congruent to `Shape B` under arbitrary translation and rotation (or `-1` if impossible).

## Approach & Data Structures
- **Planar Arrangement & Face Extraction (`build_shape`):** Splits input segments at all intersections, orders half-edges around each vertex by angle (`atan2`), extracts bounded CCW faces (`area > EPS`), and separates edges into outer `boundary` edges and `internal` edges.
- **Candidate Rigid Alignments (`solve_min_cuts`):** Generates candidate rotation angles from internal-segment or boundary-edge pairs (plus `45°` increments) and candidate translations via bounding-box-filtered vertex matches, parallel line alignments, and line-vertex intersections.
- **Placement Validation & Cut Counting (`eval_placement`):** Verifies that `B` fits inside closed `A`, internal segments match without leaving unmatched internal splits inside `B`, and `A`'s outer boundary never enters `B`'s open interior. Boundary segments of `B` whose outward normals enter `A`'s open interior are grouped by supporting line and merged across continuous stretches (including `can_bridge` gaps inside `A \ open(B)`).

## Edge Cases Handled
- Returns `0` when `Shape A` and `Shape B` are already congruent under translation and rotation.
- Returns `-1` when `B`'s area exceeds `A`'s, when `B` requires internal segments absent in `A`, or when only reflection (not rotation) would match.
- Handles diagonal cuts, internal segments preserved inside `B`, and collinear segments bridged across concavities without slicing `B`.

## Complexity
- **Time Complexity:** Polynomial in the number of arrangement vertices/edges ($N, M \le 15$), testing deduplicated candidate transforms against split-segment checks.
- **Space Complexity:** $O((N + M)^2)$ for split arrangement segments, faces, and candidate transformations.

## How to Run
```bash
python3 min_cuts.py < input.txt
```
