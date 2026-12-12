import heapq
import sys

INF = 10**18


def earliest_arrive(intervals, t_arr):
    best = INF
    for lo, hi, w in intervals:
        if t_arr < hi:
            dep = t_arr if t_arr > lo else lo
            arr = dep + w
            if arr < best:
                best = arr
    return best


def latest_dep(intervals, t_limit):
    best = -1
    for lo, hi, w in intervals:
        dep = t_limit - w
        if dep >= hi:
            dep = hi - 1
        if dep >= lo and dep > best:
            best = dep
    return best


def main():
    raw = sys.stdin.buffer.read().split()
    if not raw:
        return

    data = list(map(int, raw))
    idx = 0
    n = data[idx]
    m = data[idx + 1]
    idx += 2

    adj = [[] for _ in range(n + 1)]
    edges = []

    for _ in range(m):
        u = data[idx]
        v = data[idx + 1]
        cur_w = data[idx + 2]
        k = data[idx + 3]
        idx += 4

        intervals = []
        cur_lo = 0
        for _ in range(k):
            t_chg = data[idx]
            new_w = data[idx + 1]
            idx += 2
            if cur_w != -1:
                intervals.append((cur_lo, t_chg, cur_w))
            cur_lo = t_chg
            cur_w = new_w
        if cur_w != -1:
            intervals.append((cur_lo, INF, cur_w))

        if intervals:
            adj[u].append((v, intervals))
            adj[v].append((u, intervals))
            edges.append((u, v, intervals))

    s = data[idx]
    d = data[idx + 1]

    if s == d:
        sys.stdout.write(f"0\n{s}\n1")
        return

    dist = [INF] * (n + 1)
    dist[s] = 0
    pq = [(0, s)]
    heappush = heapq.heappush
    heappop = heapq.heappop

    while pq:
        cur_t, u = heappop(pq)
        if cur_t != dist[u]:
            continue
        if u == d:
            break
        for v, intervals in adj[u]:
            nt = earliest_arrive(intervals, cur_t)
            if nt < dist[v]:
                dist[v] = nt
                heappush(pq, (nt, v))

    t_opt = dist[d]
    if t_opt == INF:
        sys.stdout.write("NO ROUTE")
        return

    latest = [[-1] * (n + 1)]
    latest[0][d] = t_opt

    l_opt = -1
    for rem in range(1, n):
        prev = latest[rem - 1]
        cur = [-1] * (n + 1)
        for u, v, intervals in edges:
            pv = prev[v]
            if pv >= 0:
                ld = latest_dep(intervals, pv)
                if ld > cur[u]:
                    cur[u] = ld
            pu = prev[u]
            if pu >= 0:
                ld = latest_dep(intervals, pu)
                if ld > cur[v]:
                    cur[v] = ld
        latest.append(cur)
        if cur[s] >= 0:
            l_opt = rem
            break

    adj_map = [{} for _ in range(n + 1)]
    for u, v, intervals in edges:
        adj_map[u].setdefault(v, []).append(intervals)
        adj_map[v].setdefault(u, []).append(intervals)

    path = [s]
    cur_u = s
    cur_t = 0
    for step in range(1, l_opt + 1):
        req = latest[l_opt - step]
        for nxt in sorted(adj_map[cur_u]):
            if req[nxt] < 0:
                continue
            best_arr = INF
            for intervals in adj_map[cur_u][nxt]:
                arr = earliest_arrive(intervals, cur_t)
                if arr < best_arr:
                    best_arr = arr
            if best_arr <= req[nxt]:
                path.append(nxt)
                cur_u = nxt
                cur_t = best_arr
                break

    sys.stdout.write(f"{t_opt}\n{' '.join(map(str, path))}\n{len(path)}")


if __name__ == "__main__":
    main()
