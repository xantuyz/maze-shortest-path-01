import os

# Translate table: wall '#' and row separator '\n' become 1, open cells
# ('.', 'S', 'E') become 0.  Every other byte never occurs in a maze.
_TO_GRID = bytes(1 if i in (10, 35) else 0 for i in range(256))
# Second grid: walls become 2 so that 1 there means only "visited by B".
_TO_GRID_B = bytes(2 if i == 1 else i for i in range(256))


def solve(chunk):
    """Shortest S->E move count for one maze chunk (no trailing blank line)."""
    s = chunk.find(83)  # 'S'
    e = chunk.find(69)  # 'E'
    nl = chunk.find(10)
    width = len(chunk) if nl < 0 else nl
    stride = width + 1

    if 35 not in chunk:  # no walls at all: Manhattan distance
        sr, sc = divmod(s, stride)
        er, ec = divmod(e, stride)
        return abs(sr - er) + abs(sc - ec)

    # Padded grids: one wall row above and below; the '\n' column (now 1)
    # guards the left/right edges, so neighbour offsets never wrap.
    pad = b"\x01" * stride
    ga = bytearray(pad)
    ga += chunk.translate(_TO_GRID)
    ga += pad
    gb = ga.translate(_TO_GRID_B)

    s += stride
    e += stride
    ga[s] = 1
    gb[e] = 1
    fa = [s]
    fb = [e]
    da = 0
    db = 0

    # Bidirectional BFS, one whole level at a time, always expanding the
    # smaller frontier.  The first generated cell already visited by the
    # other side closes a shortest path: before that expansion the two
    # visited balls have radii da and db with da + db < answer, and the
    # expansion raises the sum by exactly one, so it lands on the answer.
    # In grid ga a 1 is a wall or A-visited; in gb walls are 2 and 1 is
    # B-visited, so for a cell open in g, h[q] truthy means the other
    # side has visited it.
    w = stride
    while fa and fb:
        if len(fa) <= len(fb):
            g, h, front, d, other = ga, gb, fa, da, db
            is_a = True
        else:
            g, h, front, d, other = gb, ga, fb, db, da
            is_a = False
        if len(front) == 1:
            # Corridor walk: successive single-cell levels without
            # allocating a frontier list per step (serpentines and
            # perfect mazes are mostly this).  Stops at a branch or a
            # dead end, handing a normal frontier back to the loop.
            p = front[0]
            while True:
                nxt = []
                ap = nxt.append
                q = p - 1
                if not g[q]:
                    if h[q]:
                        return d + other + 1
                    ap(q)
                q = p + 1
                if not g[q]:
                    if h[q]:
                        return d + other + 1
                    ap(q)
                q = p - w
                if not g[q]:
                    if h[q]:
                        return d + other + 1
                    ap(q)
                q = p + w
                if not g[q]:
                    if h[q]:
                        return d + other + 1
                    ap(q)
                d += 1
                if len(nxt) != 1:
                    for q in nxt:
                        g[q] = 1
                    front = nxt
                    break
                p = nxt[0]
                g[p] = 1
        else:
            nxt = []
            ap = nxt.append
            for p in front:
                q = p - 1
                if not g[q]:
                    if h[q]:
                        return d + other + 1
                    g[q] = 1
                    ap(q)
                q = p + 1
                if not g[q]:
                    if h[q]:
                        return d + other + 1
                    g[q] = 1
                    ap(q)
                q = p - w
                if not g[q]:
                    if h[q]:
                        return d + other + 1
                    g[q] = 1
                    ap(q)
                q = p + w
                if not g[q]:
                    if h[q]:
                        return d + other + 1
                    g[q] = 1
                    ap(q)
            front = nxt
            d += 1
        if is_a:
            fa, da = front, d
        else:
            fb, db = front, d
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    if data.endswith(b"\n"):
        data = data[:-1]
    answers = [str(solve(chunk)) for chunk in data.split(b"\n\n")]
    out = os.path.join(out_dir, name.rsplit(".", 1)[0] + ".out")
    with open(out, "w") as f:
        f.write("\n".join(answers))
        f.write("\n")


main()
