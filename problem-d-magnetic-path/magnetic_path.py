from collections import deque
import sys


def main():
    raw = sys.stdin.buffer.read().split()
    if not raw:
        return

    data = list(map(int, raw))
    sx, sy = data[0], data[1]
    dx, dy = data[2], data[3]
    n, req = data[4], data[5]

    if sx == dx and sy == dy:
        sys.stdout.write("0")
        return

    src = (sx, sy)
    dst = (dx, dy)

    orients = []
    idx = 6
    for rid in range(n):
        nx = data[idx]
        ny = data[idx + 1]
        rx = data[idx + 2]
        ry = data[idx + 3]
        steps = data[idx + 4]
        nstr = data[idx + 5]
        sstr = data[idx + 6]
        idx += 7

        pts = [(nx, ny, rx, ry)]
        if steps >= 1 and ((nx + rx + ny + ry) & 1) == 0:
            cx2 = nx + rx
            cy2 = ny + ry
            dx2 = nx - rx
            dy2 = ny - ry
            pts.append(
                ((cx2 + dy2) // 2, (cy2 - dx2) // 2, (cx2 - dy2) // 2, (cy2 + dx2) // 2)
            )
            pts.append(
                ((cx2 - dy2) // 2, (cy2 + dx2) // 2, (cx2 + dy2) // 2, (cy2 - dx2) // 2)
            )
        if steps >= 2:
            pts.append((rx, ry, nx, ny))

        for a, b, c, d in set(pts):
            orients.append((rid, (a, b), (c, d), nstr, sstr))

    INF = 10**9
    best = INF

    for mode in (0, 1):
        nodes = []
        by_entry = {}
        for rid, npt, spt, nstr, sstr in orients:
            if mode == 0:
                entry_pt, exit_pt, entry_s, exit_s = npt, spt, nstr, sstr
            else:
                entry_pt, exit_pt, entry_s, exit_s = spt, npt, sstr, nstr
            pid = len(nodes)
            nodes.append((rid, entry_pt, exit_pt, entry_s, exit_s))
            by_entry.setdefault(entry_pt, []).append(pid)

        dist = [-1] * len(nodes)
        q = deque()
        for pid in by_entry.get(src, ()):
            dist[pid] = 1
            if nodes[pid][2] == dst:
                sys.stdout.write("1")
                return
            q.append(pid)

        while q:
            u = q.popleft()
            d_u = dist[u]
            if d_u + 1 >= best:
                continue
            rid_u, _, exit_u, _, exit_s = nodes[u]
            for v in by_entry.get(exit_u, ()):
                if dist[v] != -1:
                    continue
                rid_v, _, exit_v, entry_s, _ = nodes[v]
                if rid_v == rid_u:
                    continue
                if exit_s + entry_s < req:
                    continue
                if exit_v == dst:
                    best = d_u + 1
                    break
                dist[v] = d_u + 1
                q.append(v)

    sys.stdout.write("-1" if best == INF else str(best))


if __name__ == "__main__":
    main()
