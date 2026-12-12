import os

# Bidirectional BFS. Frontiers are Python big-int bitsets (one bit per cell,
# wall-padded columns), so a whole BFS layer expands with a few C-level
# shifts/ors. If after 16 layers both frontiers are still tiny (corridor /
# serpentine mazes), switch to a flat cell-by-cell bidirectional BFS, which
# is cheaper when the frontier is only a cell or two wide.
table = bytes.maketrans(b".SE#", b"1110")
for name in os.listdir("/input"):
    toks = open("/input/" + name, "rb").read().split()
    out = []
    i = 1
    for _ in range(int(toks[0])):
        R = int(toks[i]); C = int(toks[i + 1]); i += 2
        W = C + 2
        rows = toks[i:i + R]; i += R
        joined = b"#" + b"##".join(rows) + b"#"
        total = R * W
        sb = 1 << (total - 1 - joined.find(83))
        eb = 1 << (total - 1 - joined.find(69))
        openm = int(joined.translate(table), 2)
        avail = openm ^ sb ^ eb
        fs, fe = sb, eb
        ds = de = 0
        ans = -1
        while fs and fe:
            fs = fs << 1 | fs >> 1 | fs << W | fs >> W
            ds += 1
            if fs & fe:
                ans = ds + de
                break
            fs &= avail; avail ^= fs
            if not fs:
                break
            fe = fe << 1 | fe >> 1 | fe << W | fe >> W
            de += 1
            if fe & fs:
                ans = ds + de
                break
            fe &= avail; avail ^= fe
            if ds == 16 and total > 6000 and fs.bit_count() + fe.bit_count() <= 10:
                # Corridor-like maze: finish with flat bidirectional BFS.
                visited = openm ^ avail
                vs = sb; rem = visited ^ sb; f = sb
                while f:
                    f = (f << 1 | f >> 1 | f << W | f >> W) & rem
                    rem ^= f; vs |= f
                g = b"#" * W + joined + b"#" * W
                dist = [0] * len(g)
                for bits, val in ((vs, 1), (visited ^ vs, -1)):
                    x = bits
                    while x:
                        lsb = x & -x
                        dist[W + total - lsb.bit_length()] = val
                        x ^= lsb
                fl = []
                for bits, val in ((fs, ds + 1), (fe, -de - 1)):
                    lst = []; x = bits
                    while x:
                        lsb = x & -x
                        p = W + total - lsb.bit_length()
                        dist[p] = val; lst.append(p); x ^= lsb
                    fl.append(lst)
                fs, fe = fl
                while fs and fe and ans < 0:
                    if len(fs) <= len(fe):
                        ds += 1; nd = ds + 1; nxt = []
                        for p in fs:
                            for q in (p - 1, p + 1, p - W, p + W):
                                if g[q] != 35:
                                    d = dist[q]
                                    if d == 0:
                                        dist[q] = nd; nxt.append(q)
                                    elif d < 0:
                                        ans = ds - d - 1; break
                            if ans >= 0:
                                break
                        fs = nxt
                    else:
                        de += 1; nd = -de - 1; nxt = []
                        for p in fe:
                            for q in (p - 1, p + 1, p - W, p + W):
                                if g[q] != 35:
                                    d = dist[q]
                                    if d == 0:
                                        dist[q] = nd; nxt.append(q)
                                    elif d > 0:
                                        ans = de + d - 1; break
                            if ans >= 0:
                                break
                        fe = nxt
                break
        out.append(str(ans))
    os.makedirs("/output", exist_ok=True)
    open("/output/" + name[:-3] + ".out", "w").write("\n".join(out) + "\n")
