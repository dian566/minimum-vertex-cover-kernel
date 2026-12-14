import os
import sys


def max_clique(cadj, verts):
    # Tomita MCQ: branch and bound with greedy coloring bound.
    # cadj[v] is a bitmask of v's neighbours in the graph being cliqued.
    best = 0

    # Greedy clique first: a good lower bound prunes the search hard.
    cand = sorted(verts, key=lambda v: -cadj[v].bit_count())
    size = 0
    while cand:
        v = cand[0]
        size += 1
        nv = cadj[v]
        cand = [u for u in cand[1:] if (nv >> u) & 1]
    best = size

    def color_sort(p):
        ordered = []
        colors = []
        rest = p
        color = 0
        while rest:
            color += 1
            nxt = []
            class_mask = 0
            for v in rest:
                if cadj[v] & class_mask == 0:
                    ordered.append(v)
                    colors.append(color)
                    class_mask |= 1 << v
                else:
                    nxt.append(v)
            rest = nxt
        return ordered, colors

    def expand(rsize, p, colors):
        nonlocal best
        for i in range(len(p) - 1, -1, -1):
            if rsize + colors[i] <= best:
                return
            v = p[i]
            nv = cadj[v]
            new_p = [u for u in p[:i] if (nv >> u) & 1]
            if new_p:
                ordered, new_colors = color_sort(new_p)
                expand(rsize + 1, ordered, new_colors)
            elif rsize + 1 > best:
                best = rsize + 1

    ordered, colors = color_sort(
        sorted(verts, key=lambda v: cadj[v].bit_count()))
    expand(0, ordered, colors)
    return best


class _Budget(Exception):
    pass


def mvc_branch(adj, comp, budget=6000):
    # Exact cover by branching, for sparse components where the
    # complement is dense and coloring bounds go weak. Kernel rules:
    # isolated vertices drop out, a leaf forces its neighbour in.
    # Branch on a max-degree vertex v: take v, or take all of N(v).
    # A maximal matching lower-bounds what is still needed.
    mask = comp
    greedy = 0
    while True:
        best_v = -1
        best_d = 0
        m = mask
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            d = (adj[v] & mask).bit_count()
            if d > best_d:
                best_d = d
                best_v = v
        if best_d == 0:
            break
        greedy += 1
        mask &= ~(1 << best_v)
    best = greedy

    calls = [0]

    def rec(mask, taken):
        nonlocal best
        calls[0] += 1
        if calls[0] > budget:
            raise _Budget
        while True:
            leaf_parent = -1
            alive = 0
            m = mask
            while m:
                b = m & -m
                v = b.bit_length() - 1
                m ^= b
                nb = adj[v] & mask
                if nb:
                    alive |= b
                    if nb & (nb - 1) == 0:
                        leaf_parent = nb.bit_length() - 1
            mask = alive
            if leaf_parent < 0 or not mask:
                break
            taken += 1
            if taken >= best:
                return
            mask &= ~(1 << leaf_parent)
        if not mask:
            if taken < best:
                best = taken
            return
        bv = -1
        bd = -1
        m = mask
        while m:
            b = m & -m
            v = b.bit_length() - 1
            m ^= b
            d = (adj[v] & mask).bit_count()
            if d > bd:
                bd = d
                bv = v
        lb = 0
        mm = mask
        while mm:
            b = mm & -mm
            v = b.bit_length() - 1
            nb = adj[v] & mm
            if nb:
                lb += 1
                mm &= ~b & ~(nb & -nb)
            else:
                mm &= ~b
        if taken + lb >= best:
            return
        rec(mask & ~(1 << bv), taken + 1)
        nb = adj[bv] & mask
        rec(mask & ~nb & ~(1 << bv), taken + nb.bit_count())

    rec(comp, 0)
    return best


def cover_size(n, adj):
    # Minimum vertex cover = n - maximum independent set, and a maximum
    # independent set is a maximum clique of the complement graph.
    active = 0
    for v in range(n):
        if adj[v]:
            active |= 1 << v
    total = 0
    seen = 0
    rest = active
    while rest:
        lsb = rest & -rest
        start = lsb.bit_length() - 1
        # Flood one connected component.
        comp = 0
        stack = [start]
        seen |= lsb
        while stack:
            v = stack.pop()
            comp |= 1 << v
            nb = adj[v] & ~seen
            while nb:
                b = nb & -nb
                seen |= b
                stack.append(b.bit_length() - 1)
                nb ^= b
        rest = active & ~seen
        verts = []
        m = comp
        while m:
            b = m & -m
            verts.append(b.bit_length() - 1)
            m ^= b
        if len(verts) == 1:
            continue
        deg_sum = 0
        deg_min = 99
        deg_max = 0
        for v in verts:
            d = (adj[v] & comp).bit_count()
            deg_sum += d
            if d < deg_min:
                deg_min = d
            if d > deg_max:
                deg_max = d
        # Kernel branching wins on sparse irregular graphs (leaves and
        # hubs to exploit); on near-regular graphs its matching bound
        # is too weak and clique coloring is far faster. The branch
        # budget caps the damage if a graph fools the dispatch.
        if deg_sum <= 7 * len(verts) and deg_max - deg_min >= 4:
            try:
                total += mvc_branch(adj, comp)
                continue
            except _Budget:
                pass
        cadj = [0] * n
        for v in verts:
            cadj[v] = comp ^ (1 << v) ^ adj[v]
        total += len(verts) - max_clique(cadj, verts)
    return total


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[pos]
            v = nums[pos + 1]
            pos += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(cover_size(n, adj)))
    return "\n".join(out) + "\n"


def main():
    names = []
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        os.makedirs("/output", exist_ok=True)
        for name in names:
            with open("/input/" + name, "rb") as fh:
                data = fh.read()
            with open("/output/" + name[:-3] + ".out", "w") as fh:
                fh.write(solve(data))
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
