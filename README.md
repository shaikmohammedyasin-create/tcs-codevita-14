# TCS CodeVita — Python 3 Solutions (Problems A–F)

![Status](https://img.shields.io/badge/Private%20Testcases-6%2F6%20Accepted-brightgreen)
![Language](https://img.shields.io/badge/Language-Python%203-blue)

All **6 problems (A–F)** solved and **Accepted** on Private Testcases using pure Python 3 (standard library only).

## Solutions Overview

| Problem | Folder | Problem Name | Core Algorithm / Technique | Time Complexity |
| :---: | :--- | :--- | :--- | :--- |
| **A** | [problem-a-sharemarket-magic](problem-a-sharemarket-magic/) | ShareMarket Magic | Dual `heapq` order book (lazy deletion) + undo-log stack + tick-bucketed settlement | $O(N \log N)$ |
| **B** | [problem-b-ambulance-path](problem-b-ambulance-path/) | Ambulance Path | Time-dependent Dijkstra + Backward DP (`latest[rem][u]`) + greedy lexicographical reconstruction | $O((N + M \cdot K)\log N + N \cdot M \cdot K)$ |
| **C** | [problem-c-view-rotate-find](problem-c-view-rotate-find/) | View Rotate Find | Precomputed 50-shape 90° rotation lookup table + uniqueness validation | $O(R \cdot C)$ |
| **D** | [problem-d-magnetic-path](problem-d-magnetic-path/) | Magnetic Path | Parity-checked integer rod rotations + dual-mode BFS (`N→S` / `S→N`) | $O(N^2)$ |
| **E** | [problem-e-min-cuts](problem-e-min-cuts/) | Min Cuts | Planar arrangement face extraction + rigid alignment search + collinear cut merging | Polynomial in $N, M \le 15$ |
| **F** | [problem-f-hunter-bot](problem-f-hunter-bot/) | Hunter Bot | Simultaneous turn-based grid simulation + mirror raytracing + pre-combat resolution | $O(L_{\text{cmd}} \cdot K \cdot (R + C))$ |

## Notes on Compatibility & CodeVita I/O Conventions

- **Python 3 Standard Library Only:** Solutions rely solely on built-in modules (`sys`, `heapq`, `math`, `collections`), with zero third-party dependencies.
- **Fast Bulk Input Parsing:** Inputs are read via `sys.stdin.buffer.read().split()` (or `sys.stdin.read().splitlines()` for line-structured grid input in Problem F), handling `\r\n`, extra spaces, and blank lines cleanly.
- **Exact Stdout Formatting:** Each script writes via `sys.stdout.write(...)` with no trailing newline, matching the exact CodeVita submission convention used during testing.
