import math
import sys

EPS = 1e-6


def pt_dist2(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy


def on_segment(p, a, b):
    ax, ay = a
    bx, by = b
    px, py = p
    if px < (ax if ax < bx else bx) - EPS or px > (ax if ax > bx else bx) + EPS:
        return False
    if py < (ay if ay < by else by) - EPS or py > (ay if ay > by else by) + EPS:
        return False
    cr = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    dx = bx - ax
    dy = by - ay
    return cr * cr <= 1e-10 * (dx * dx + dy * dy + 1.0)


def seg_intersections(a, b, c, d):
    res = []
    dx1 = b[0] - a[0]
    dy1 = b[1] - a[1]
    dx2 = d[0] - c[0]
    dy2 = d[1] - c[1]
    denom = dx1 * dy2 - dy1 * dx2
    if abs(denom) > 1e-9:
        t = ((c[0] - a[0]) * dy2 - (c[1] - a[1]) * dx2) / denom
        u = ((c[0] - a[0]) * dy1 - (c[1] - a[1]) * dx1) / denom
        if -EPS <= t <= 1.0 + EPS and -EPS <= u <= 1.0 + EPS:
            if t < 0.0:
                t = 0.0
            elif t > 1.0:
                t = 1.0
            res.append((a[0] + t * dx1, a[1] + t * dy1))
    else:
        if on_segment(c, a, b):
            res.append(c)
        if on_segment(d, a, b):
            res.append(d)
    return res


def build_shape(raw_segs):
    elem_segs = []
    n = len(raw_segs)
    for i in range(n):
        a, b = raw_segs[i]
        if pt_dist2(a, b) < 1e-12:
            continue
        pts = [a, b]
        for j in range(n):
            if i == j:
                continue
            c, d = raw_segs[j]
            if pt_dist2(c, d) < 1e-12:
                continue
            pts.extend(seg_intersections(a, b, c, d))
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        pts.sort(key=lambda p: (p[0] - a[0]) * dx + (p[1] - a[1]) * dy)
        uniq = [pts[0]]
        for p in pts[1:]:
            if pt_dist2(p, uniq[-1]) > 1e-10:
                uniq.append(p)
        for k in range(len(uniq) - 1):
            elem_segs.append((uniq[k], uniq[k + 1]))

    verts = []

    def get_vid(p):
        for i, v in enumerate(verts):
            if pt_dist2(p, v) < 1e-10:
                return i
        verts.append(p)
        return len(verts) - 1

    edge_set = set()
    for p, q in elem_segs:
        u = get_vid(p)
        v = get_vid(q)
        if u != v:
            if u > v:
                u, v = v, u
            edge_set.add((u, v))

    adj = [[] for _ in range(len(verts))]
    for u, v in edge_set:
        adj[u].append(v)
        adj[v].append(u)

    for u in range(len(verts)):
        ux, uy = verts[u]
        adj[u].sort(key=lambda v: math.atan2(verts[v][1] - uy, verts[v][0] - ux))

    pos = {}
    for u in range(len(verts)):
        for idx, v in enumerate(adj[u]):
            pos[(u, v)] = idx

    visited_he = set()
    he_face = {}
    faces = []
    for u, v in edge_set:
        for start in ((u, v), (v, u)):
            if start in visited_he:
                continue
            cycle = []
            cur = start
            while cur not in visited_he:
                visited_he.add(cur)
                cycle.append(cur)
                a, b = cur
                idx_back = pos[(b, a)]
                nxt = adj[b][(idx_back - 1) % len(adj[b])]
                cur = (b, nxt)
            poly = [verts[a] for a, _ in cycle]
            area2 = 0.0
            for k in range(len(poly)):
                x1, y1 = poly[k]
                x2, y2 = poly[(k + 1) % len(poly)]
                area2 += x1 * y2 - x2 * y1
            fid = len(faces)
            faces.append((poly, area2 * 0.5))
            for he in cycle:
                he_face[he] = fid

    bounded_faces = []
    face_bboxes = []
    total_area = 0.0
    for poly, area in faces:
        if area > EPS:
            bounded_faces.append(poly)
            xs = [p[0] for p in poly]
            ys = [p[1] for p in poly]
            face_bboxes.append((min(xs), max(xs), min(ys), max(ys)))
            total_area += area

    is_bounded = [area > EPS for _, area in faces]
    boundary_edges = []
    internal_edges = []
    for u, v in edge_set:
        b1 = is_bounded[he_face[(u, v)]]
        b2 = is_bounded[he_face[(v, u)]]
        if b1 and b2:
            internal_edges.append((verts[u], verts[v]))
        elif b1 and not b2:
            boundary_edges.append((verts[u], verts[v]))
        elif b2 and not b1:
            boundary_edges.append((verts[v], verts[u]))

    all_edges = [(verts[u], verts[v]) for u, v in edge_set]
    if verts:
        xs = [p[0] for p in verts]
        ys = [p[1] for p in verts]
        bbox = (min(xs), max(xs), min(ys), max(ys))
        cx = sum(xs) / len(xs)
        cy = sum(ys) / len(ys)
    else:
        bbox = (0.0, 0.0, 0.0, 0.0)
        cx = 0.0
        cy = 0.0

    return {
        "verts": verts,
        "faces": bounded_faces,
        "face_bboxes": face_bboxes,
        "area": total_area,
        "boundary": boundary_edges,
        "internal": internal_edges,
        "all_edges": all_edges,
        "bbox": bbox,
        "center": (cx, cy),
    }


def point_in_poly_strict(p, poly, bb):
    px, py = p
    if px < bb[0] - EPS or px > bb[1] + EPS or py < bb[2] - EPS or py > bb[3] + EPS:
        return False
    n = len(poly)
    for i in range(n):
        if on_segment(p, poly[i], poly[(i + 1) % n]):
            return False
    inside = False
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            if px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
    return inside


def point_in_region_closed(p, shape):
    bb = shape["bbox"]
    if p[0] < bb[0] - EPS or p[0] > bb[1] + EPS or p[1] < bb[2] - EPS or p[1] > bb[3] + EPS:
        return False
    for e in shape["all_edges"]:
        if on_segment(p, e[0], e[1]):
            return True
    for poly, fbb in zip(shape["faces"], shape["face_bboxes"]):
        if point_in_poly_strict(p, poly, fbb):
            return True
    return False


def point_in_region_open(p, shape):
    bb = shape["bbox"]
    if p[0] < bb[0] - EPS or p[0] > bb[1] + EPS or p[1] < bb[2] - EPS or p[1] > bb[3] + EPS:
        return False
    for e in shape["boundary"]:
        if on_segment(p, e[0], e[1]):
            return False
    for e in shape["internal"]:
        if on_segment(p, e[0], e[1]):
            return True
    for poly, fbb in zip(shape["faces"], shape["face_bboxes"]):
        if point_in_poly_strict(p, poly, fbb):
            return True
    return False


def split_seg_against(a, b, other_segs):
    pts = [a, b]
    for c, d in other_segs:
        pts.extend(seg_intersections(a, b, c, d))
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    pts.sort(key=lambda p: (p[0] - a[0]) * dx + (p[1] - a[1]) * dy)
    uniq = [pts[0]]
    for p in pts[1:]:
        if pt_dist2(p, uniq[-1]) > 1e-10:
            uniq.append(p)
    return [(uniq[i], uniq[i + 1]) for i in range(len(uniq) - 1)]


def eval_placement(A, r_vertsB, r_bndB, r_intB, r_facesB, tx, ty):
    for vx, vy in r_vertsB:
        if not point_in_region_closed((vx + tx, vy + ty), A):
            return None

    b_bnd = [((p[0] + tx, p[1] + ty), (q[0] + tx, q[1] + ty)) for p, q in r_bndB]
    b_int = [((p[0] + tx, p[1] + ty), (q[0] + tx, q[1] + ty)) for p, q in r_intB]
    b_faces = [[(p[0] + tx, p[1] + ty) for p in poly] for poly in r_facesB]
    b_fbbs = []
    for poly in b_faces:
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        b_fbbs.append((min(xs), max(xs), min(ys), max(ys)))

    all_x = [v[0] + tx for v in r_vertsB]
    all_y = [v[1] + ty for v in r_vertsB]
    B_t = {
        "boundary": b_bnd,
        "internal": b_int,
        "faces": b_faces,
        "face_bboxes": b_fbbs,
        "all_edges": b_bnd + b_int,
        "bbox": (min(all_x), max(all_x), min(all_y), max(all_y)),
    }

    for a, b in b_int:
        for p, q in split_seg_against(a, b, A["internal"]):
            if pt_dist2(p, q) < 1e-8:
                continue
            mid = ((p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5)
            if not any(on_segment(mid, c, d) for c, d in A["internal"]):
                return None

    cut_segs = []
    for a, b in b_bnd:
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L
        for p, q in split_seg_against(a, b, A["all_edges"]):
            seg_len = math.hypot(q[0] - p[0], q[1] - p[1])
            if seg_len < 1e-4:
                continue
            mid = ((p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5)
            if not point_in_region_closed(mid, A):
                return None
            step = 1e-4 if seg_len >= 4e-4 else seg_len * 0.25
            if not point_in_region_closed((mid[0] - step * nx, mid[1] - step * ny), A):
                return None
            if point_in_region_open((mid[0] + step * nx, mid[1] + step * ny), A):
                cut_segs.append((p, q))

    for a, b in A["boundary"]:
        for p, q in split_seg_against(a, b, B_t["all_edges"]):
            if pt_dist2(p, q) < 1e-8:
                continue
            if point_in_region_open(((p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5), B_t):
                return None

    for a, b in A["internal"]:
        for p, q in split_seg_against(a, b, B_t["all_edges"]):
            if pt_dist2(p, q) < 1e-8:
                continue
            mid = ((p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5)
            if point_in_region_open(mid, B_t):
                if not any(on_segment(mid, c, d) for c, d in b_int):
                    return None

    if not cut_segs:
        return 0

    lines = {}
    for p, q in cut_segs:
        dx = q[0] - p[0]
        dy = q[1] - p[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        if nx < -1e-6 or (abs(nx) <= 1e-6 and ny < 0):
            nx, ny = -nx, -ny
        c = nx * p[0] + ny * p[1]
        ux, uy = -ny, nx
        t1 = p[0] * ux + p[1] * uy
        t2 = q[0] * ux + q[1] * uy
        if t1 > t2:
            t1, t2 = t2, t1
        found = None
        for key in lines:
            if abs(key[0] - nx) < 1e-5 and abs(key[1] - ny) < 1e-5 and abs(key[2] - c) < 1e-5:
                found = key
                break
        if found is None:
            lines[(nx, ny, c)] = [(t1, t2)]
        else:
            lines[found].append((t1, t2))

    both_edges = A["all_edges"] + B_t["all_edges"]
    total_cuts = 0
    for (nx, ny, c), ivs in lines.items():
        ux, uy = -ny, nx
        ivs.sort()
        cur_r = ivs[0][1]
        cnt = 1
        for lo, hi in ivs[1:]:
            if lo <= cur_r + 1e-5:
                if hi > cur_r:
                    cur_r = hi
            else:
                gp1 = (nx * c + ux * cur_r, ny * c + uy * cur_r)
                gp2 = (nx * c + ux * lo, ny * c + uy * lo)
                can_bridge = True
                for s1, s2 in split_seg_against(gp1, gp2, both_edges):
                    if pt_dist2(s1, s2) < 1e-8:
                        continue
                    gm = ((s1[0] + s2[0]) * 0.5, (s1[1] + s2[1]) * 0.5)
                    if not point_in_region_closed(gm, A) or point_in_region_open(gm, B_t):
                        can_bridge = False
                        break
                if can_bridge:
                    if hi > cur_r:
                        cur_r = hi
                else:
                    cnt += 1
                    cur_r = hi
        total_cuts += cnt
    return total_cuts


def solve_min_cuts(segsA, segsB):
    A = build_shape(segsA)
    B = build_shape(segsB)
    if not A["faces"] or not B["faces"] or B["area"] > A["area"] + 1e-5:
        return -1
    if B["internal"] and not A["internal"]:
        return -1

    angles = []

    def add_angle(th):
        th = th % (2.0 * math.pi)
        for old in angles:
            diff = abs(th - old)
            if diff < 1e-6 or abs(diff - 2.0 * math.pi) < 1e-6:
                return
        angles.append(th)

    if B["internal"]:
        p, q = B["internal"][0]
        db = math.atan2(q[1] - p[1], q[0] - p[0])
        for a, b in A["internal"]:
            add_angle(math.atan2(b[1] - a[1], b[0] - a[0]) - db)
            add_angle(math.atan2(a[1] - b[1], a[0] - b[0]) - db)
    else:
        for k in range(8):
            add_angle(k * math.pi * 0.25)
        dirsA_map = {}
        for p, q in A["boundary"]:
            ang = math.atan2(q[1] - p[1], q[0] - p[0])
            dirsA_map.setdefault(round(ang, 6), ang)
        for p, q in A["internal"]:
            a1 = math.atan2(q[1] - p[1], q[0] - p[0])
            a2 = math.atan2(p[1] - q[1], p[0] - q[0])
            dirsA_map.setdefault(round(a1, 6), a1)
            dirsA_map.setdefault(round(a2, 6), a2)
        dirsB_map = {}
        for p, q in B["boundary"]:
            ang = math.atan2(q[1] - p[1], q[0] - p[0])
            dirsB_map.setdefault(round(ang, 6), ang)
        for da in dirsA_map.values():
            for db in dirsB_map.values():
                add_angle(da - db)

    best = 10**9
    vertsA = A["verts"]
    minAx, maxAx, minAy, maxAy = A["bbox"]
    cAx, cAy = A["center"]

    a_lines = []
    for a, b in A["all_edges"]:
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        if nx < -1e-6 or (abs(nx) <= 1e-6 and ny < 0):
            nx, ny = -nx, -ny
        c = nx * a[0] + ny * a[1]
        if not any(abs(nx - u[4]) < 1e-5 and abs(ny - u[5]) < 1e-5 and abs(c - u[6]) < 1e-5 for u in a_lines):
            a_lines.append((a, dx, dy, L, nx, ny, c))

    for th in angles:
        ca, sa = math.cos(th), math.sin(th)
        r_vertsB = [(v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca) for v in B["verts"]]
        rxs = [v[0] for v in r_vertsB]
        rys = [v[1] for v in r_vertsB]
        minBx, maxBx = min(rxs), max(rxs)
        minBy, maxBy = min(rys), max(rys)

        if (maxBx - minBx) > (maxAx - minAx) + 1e-5 or (maxBy - minBy) > (maxAy - minAy) + 1e-5:
            continue

        r_bndB = [
            ((p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca), (q[0] * ca - q[1] * sa, q[0] * sa + q[1] * ca))
            for p, q in B["boundary"]
        ]
        r_intB = [
            ((p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca), (q[0] * ca - q[1] * sa, q[0] * sa + q[1] * ca))
            for p, q in B["internal"]
        ]
        r_facesB = [[(p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca) for p in poly] for poly in B["faces"]]
        r_allB = r_bndB + r_intB

        tx_lo = minAx - minBx - 1e-5
        tx_hi = maxAx - maxBx + 1e-5
        ty_lo = minAy - minBy - 1e-5
        ty_hi = maxAy - maxBy + 1e-5

        trans_map = {}

        def add_t(tx, ty):
            if tx_lo <= tx <= tx_hi and ty_lo <= ty <= ty_hi:
                key = (round(tx, 5), round(ty, 5))
                if key not in trans_map:
                    trans_map[key] = (tx, ty)

        for va in vertsA:
            for vb in r_vertsB:
                add_t(va[0] - vb[0], va[1] - vb[1])

        uniq_c = []
        for a, adx, ady, al, nx, ny, _ in a_lines:
            for p, q in r_allB:
                bdx = q[0] - p[0]
                bdy = q[1] - p[1]
                if abs(adx * bdy - ady * bdx) < 1e-5 * al * math.hypot(bdx, bdy):
                    rhs = nx * (a[0] - p[0]) + ny * (a[1] - p[1])
                    if not any(abs(nx - u[0]) < 1e-5 and abs(ny - u[1]) < 1e-5 and abs(rhs - u[2]) < 1e-5 for u in uniq_c):
                        uniq_c.append((nx, ny, rhs))

        for i in range(len(uniq_c)):
            n1x, n1y, r1 = uniq_c[i]
            for j in range(i + 1, len(uniq_c)):
                n2x, n2y, r2 = uniq_c[j]
                det = n1x * n2y - n1y * n2x
                if abs(det) > 1e-6:
                    add_t((r1 * n2y - r2 * n1y) / det, (n1x * r2 - n2x * r1) / det)

        for n1x, n1y, r1 in uniq_c:
            for a, _, _, _, n2x, n2y, _ in a_lines:
                det = n1x * n2y - n1y * n2x
                if abs(det) > 1e-6:
                    for vb in r_vertsB:
                        r2 = n2x * (a[0] - vb[0]) + n2y * (a[1] - vb[1])
                        add_t((r1 * n2y - r2 * n1y) / det, (n1x * r2 - n2x * r1) / det)

        cBx, cBy = B["center"]
        add_t(cAx - (cBx * ca - cBy * sa), cAy - (cBx * sa + cBy * ca))

        for tx, ty in trans_map.values():
            res = eval_placement(A, r_vertsB, r_bndB, r_intB, r_facesB, tx, ty)
            if res is not None and res < best:
                best = res
                if best == 0:
                    return 0

    return -1 if best == 10**9 else best


def main():
    raw = sys.stdin.buffer.read().split()
    if not raw:
        return
    data = list(map(int, raw))
    idx = 0
    n = data[idx]
    idx += 1
    segsA = []
    for _ in range(n):
        segsA.append(((float(data[idx]), float(data[idx + 1])), (float(data[idx + 2]), float(data[idx + 3]))))
        idx += 4
    m = data[idx]
    idx += 1
    segsB = []
    for _ in range(m):
        segsB.append(((float(data[idx]), float(data[idx + 1])), (float(data[idx + 2]), float(data[idx + 3]))))
        idx += 4

    ans = solve_min_cuts(segsA, segsB)
    sys.stdout.write(str(ans))


if __name__ == "__main__":
    main()
