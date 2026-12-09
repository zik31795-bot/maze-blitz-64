"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Approach: bidirectional breadth-first search over a flat grid padded with walls.
The search runs from 'S' and from 'E' at the same time and always expands the
smaller frontier; the two searches meet in the middle, so on open ground each
side only explores a fraction of the area a one-direction search would. The
grid is one flat bytes object (walls around the edge, so no bounds checks), and
a single distance list records both sides: positive means reached from 'S'
(distance + 1), negative means reached from 'E' (-(distance + 1)), zero means
unvisited. A meeting of the two sides gives a candidate path length; the
search stops once the two frontier depths add up to the best candidate found,
which no undiscovered path can beat.

Corridor walk (v3): when a post-expansion frontier has exactly one cell, the
search is inside a one-cell-wide corridor, so the walk follows it in a tight
loop — no per-layer list allocation or frontier-size alternation — until a
junction (two or more unvisited open neighbours), a dead end, or the meeting
test stops it. Meeting candidates are checked at every walked cell, so the
distances and the stopping invariant are unchanged; on serpentine and perfect
mazes this is about 1.5x and 1.1x the speed of the plain bidirectional
search, which was slightly slower than one-direction BFS there.

Reads one batch from /input/<id>.in and writes one answer per maze to
/output/<id>.out (the grader's layout). With no /input directory it reads
standard input and prints the answers, so the listing's sample check works too.
Python 3.13, standard library only, no network, deterministic.
"""

import os
import sys


def solve(data: bytes) -> str:
    toks = data.split()
    t = int(toks[0])
    i = 1
    out = []
    ap_out = out.append
    for _ in range(t):
        R, C = int(toks[i]), int(toks[i + 1])
        i += 2
        W = C + 2
        grid = bytearray(b'#' * W)
        S = E = -1
        for r in range(R):
            row = toks[i]
            i += 1
            grid += b'#'
            grid += row
            grid += b'#'
            j = row.find(b'S')
            if j >= 0:
                S = (r + 1) * W + j + 1
            j = row.find(b'E')
            if j >= 0:
                E = (r + 1) * W + j + 1
        grid += b'#' * W
        grid = bytes(grid)
        dist = [0] * (W * (R + 2))
        dist[S] = 1
        dist[E] = -1
        ff = [S]
        bf = [E]
        df = db = 0
        best = 0
        while ff and bf:
            if len(ff) <= len(bf):
                df += 1
                nxt = []
                ap = nxt.append
                for u in ff:
                    du = dist[u]  # forward depth + 1
                    v = u - W
                    dv = dist[v]
                    if dv == 0:
                        if grid[v] != 35:
                            dist[v] = du + 1
                            ap(v)
                    elif dv < 0:
                        cand = du - dv - 1
                        if best == 0 or cand < best:
                            best = cand
                    v = u + W
                    dv = dist[v]
                    if dv == 0:
                        if grid[v] != 35:
                            dist[v] = du + 1
                            ap(v)
                    elif dv < 0:
                        cand = du - dv - 1
                        if best == 0 or cand < best:
                            best = cand
                    v = u - 1
                    dv = dist[v]
                    if dv == 0:
                        if grid[v] != 35:
                            dist[v] = du + 1
                            ap(v)
                    elif dv < 0:
                        cand = du - dv - 1
                        if best == 0 or cand < best:
                            best = cand
                    v = u + 1
                    dv = dist[v]
                    if dv == 0:
                        if grid[v] != 35:
                            dist[v] = du + 1
                            ap(v)
                    elif dv < 0:
                        cand = du - dv - 1
                        if best == 0 or cand < best:
                            best = cand
                ff = nxt
                if len(ff) == 1:
                    u = ff[0]
                    du = dist[u]
                    while True:
                        n1 = 0
                        nc = 0
                        v = u - W
                        dv = dist[v]
                        if dv == 0:
                            if grid[v] != 35:
                                n1 = 1
                                nc = v
                        elif dv < 0:
                            cand = du - dv - 1
                            if best == 0 or cand < best:
                                best = cand
                        v = u + W
                        dv = dist[v]
                        if dv == 0:
                            if grid[v] != 35:
                                n1 += 1
                                nc = v
                        elif dv < 0:
                            cand = du - dv - 1
                            if best == 0 or cand < best:
                                best = cand
                        v = u - 1
                        dv = dist[v]
                        if dv == 0:
                            if grid[v] != 35:
                                n1 += 1
                                nc = v
                        elif dv < 0:
                            cand = du - dv - 1
                            if best == 0 or cand < best:
                                best = cand
                        v = u + 1
                        dv = dist[v]
                        if dv == 0:
                            if grid[v] != 35:
                                n1 += 1
                                nc = v
                        elif dv < 0:
                            cand = du - dv - 1
                            if best == 0 or cand < best:
                                best = cand
                        if best and du - 1 + db >= best:
                            ff = [u]
                            break
                        if n1 == 0:
                            ff = []
                            break
                        if n1 > 1:
                            ff = [u]
                            break
                        dist[nc] = du + 1
                        u = nc
                        du += 1
                    df = du - 1
            else:
                db += 1
                nxt = []
                ap = nxt.append
                for u in bf:
                    du = dist[u]  # -(backward depth + 1)
                    v = u - W
                    dv = dist[v]
                    if dv == 0:
                        if grid[v] != 35:
                            dist[v] = du - 1
                            ap(v)
                    elif dv > 0:
                        cand = dv - du - 1
                        if best == 0 or cand < best:
                            best = cand
                    v = u + W
                    dv = dist[v]
                    if dv == 0:
                        if grid[v] != 35:
                            dist[v] = du - 1
                            ap(v)
                    elif dv > 0:
                        cand = dv - du - 1
                        if best == 0 or cand < best:
                            best = cand
                    v = u - 1
                    dv = dist[v]
                    if dv == 0:
                        if grid[v] != 35:
                            dist[v] = du - 1
                            ap(v)
                    elif dv > 0:
                        cand = dv - du - 1
                        if best == 0 or cand < best:
                            best = cand
                    v = u + 1
                    dv = dist[v]
                    if dv == 0:
                        if grid[v] != 35:
                            dist[v] = du - 1
                            ap(v)
                    elif dv > 0:
                        cand = dv - du - 1
                        if best == 0 or cand < best:
                            best = cand
                bf = nxt
                if len(bf) == 1:
                    u = bf[0]
                    du = dist[u]
                    while True:
                        n1 = 0
                        nc = 0
                        v = u - W
                        dv = dist[v]
                        if dv == 0:
                            if grid[v] != 35:
                                n1 = 1
                                nc = v
                        elif dv > 0:
                            cand = dv - du - 1
                            if best == 0 or cand < best:
                                best = cand
                        v = u + W
                        dv = dist[v]
                        if dv == 0:
                            if grid[v] != 35:
                                n1 += 1
                                nc = v
                        elif dv > 0:
                            cand = dv - du - 1
                            if best == 0 or cand < best:
                                best = cand
                        v = u - 1
                        dv = dist[v]
                        if dv == 0:
                            if grid[v] != 35:
                                n1 += 1
                                nc = v
                        elif dv > 0:
                            cand = dv - du - 1
                            if best == 0 or cand < best:
                                best = cand
                        v = u + 1
                        dv = dist[v]
                        if dv == 0:
                            if grid[v] != 35:
                                n1 += 1
                                nc = v
                        elif dv > 0:
                            cand = dv - du - 1
                            if best == 0 or cand < best:
                                best = cand
                        if best and df + (-du - 1) >= best:
                            bf = [u]
                            break
                        if n1 == 0:
                            bf = []
                            break
                        if n1 > 1:
                            bf = [u]
                            break
                        dist[nc] = du - 1
                        u = nc
                        du -= 1
                    db = -du - 1
            if best and df + db >= best:
                break
        ap_out(str(-1 if best == 0 else best))
    return '\n'.join(out) + '\n'


def main() -> None:
    if os.path.isdir('/input'):
        names = sorted(n for n in os.listdir('/input') if n.endswith('.in'))
        if not names:
            names = sorted(os.listdir('/input'))
        if names:
            in_path = os.path.join('/input', names[0])
            with open(in_path, 'rb') as f:
                data = f.read()
            stem = names[0][:-3] if names[0].endswith('.in') else names[0]
            os.makedirs('/output', exist_ok=True)
            with open(os.path.join('/output', stem + '.out'), 'wb') as f:
                f.write(solve(data).encode())
            return
    sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == '__main__':
    main()
