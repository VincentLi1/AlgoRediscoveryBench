"""Generate the open evaluation track independently of the sealed cases."""

import argparse, gzip, json, tempfile, os
from pathlib import Path
from benchmark import ROOT, records
from heldout import load_pack
from random import Random
from collections import Counter
from itertools import product, combinations
from math import isqrt


def reach(u, e):
    seen = {u}
    todo = [u]
    while todo:
        x = todo.pop()
        for a, b in e:
            if a == x and b not in seen:
                seen.add(b)
                todo.append(b)
    return seen


def comp(u, e):
    return reach(u, list(e) + [(b, a) for a, b in e])


def lis(a):
    d = []
    for j, x in enumerate(a):
        d.append(max((d[k] for k in range(j) if a[k] < x), key=len, default=[]) + [j])
    return max(d, key=len)


def pals(s):
    return {
        s[l:h]
        for l in range(len(s))
        for h in range(l + 1, len(s) + 1)
        if s[l:h] == s[l:h][::-1]
    }


def rec(a, P):
    c = [1]
    b = [1]
    L = 0
    m = 1
    z = 1
    for j, v in enumerate(a):
        d = sum(c[k] * a[j - k] for k in range(L + 1)) % P
        if not d:
            m += 1
            continue
        old = c[:]
        c += [0] * max(0, len(b) + m - len(c))
        for k, x in enumerate(b):
            c[k + m] = (c[k + m] - d * pow(z, -1, P) * x) % P
        if 2 * L <= j:
            L = j + 1 - L
            b = old
            z = d
            m = 1
        else:
            m += 1
    return [(-x) % P for x in c[1 : L + 1]]


def sample(i, j, r):
    R, C = r.randrange, r.choice
    P = 257 if i in (5, 29) else 998244353
    n = R(2, 10) if j < 20 else R(10, 30)
    q = R(1, 8) if j < 20 else R(10, 50)
    V = lambda: R(n)

    def val():
        return C([0, 1, 2, 10**9, R(10**9)])

    a = [val() for _ in range(n)]
    alpha = C(["ab", "abc", "abcde", "aaab", "xyz"])

    def word(k):
        return "".join(C(alpha) for _ in range(k))

    s = word(n)
    if j % 6 == 0:
        s = (s[:2] * n)[:n]
    if j % 6 == 1:
        s = s[: n // 2] + s[: n - n // 2][::-1]

    def interval():
        l = V()
        return [l, R(l + 1, n + 1)]

    qs = [[0, n], [n - 1, n]] + [interval() for _ in range(q)]
    ans = []
    ops = []
    if i == 1:
        for k in range(n):
            z = 0
            while k + z < n and s[z] == s[k + z]:
                z += 1
            ans.append(z)
        return [s], ans
    if i == 2:
        t = R(1, 50)
        a = [R(1, t + 1) for _ in a]
        d = [1] + [0] * t
        for x in a:
            for k in range(t, x - 1, -1):
                d[k] = (d[k] + d[k - x]) % P
        return [a, t], d[1:]
    if i == 3:
        a = [x % 10000001 for x in a]
        b = a[:]
        e = [(R(k), k) for k in range(1, n)]
        orig = e[:]
        for z in range(q + 1):
            u, v = C(e)
            e.remove((u, v))
            if R(2):
                u, v = v, u
            branch = comp(u, e)
            op = 2 if z == q else R(3)
            if op == 0:
                w = C(sorted(branch))
                x = C(sorted(set(range(n)) - branch))
                ops.append([0, u, v, w, x])
                e.append((w, x))
                continue
            e.append((u, v))
            if op == 1:
                x = R(10000001)
                ops.append([1, u, v, x])
                for k in branch:
                    b[k] += x
            else:
                ops.append([2, u, v])
                ans.append(sum(b[k] for k in branch))
        return [a, orig, ops], ans
    if i == 4:
        p = [R(k) for k in range(1, n)]
        qs = [[V(), V()] for _ in range(q)]
        for u, v in qs:
            while u != v:
                u, v = p[max(u, v) - 1], min(u, v)
            ans.append(u)
        return [p, qs], ans
    if i == 5:
        a = [x % P for x in a]
        if j % 3 == 0:
            for k in range(2, n):
                a[k] = (3 * a[k - 1] - a[k - 2]) % P
        c = rec(a, P)
        assert all(
            sum(x * a[k - l - 1] for l, x in enumerate(c)) % P == a[k]
            for k in range(len(c), n)
        )
        return [a], c
    if i == 6:
        return [a, qs], [list(Counter(a[l:h]).most_common(1)[0]) for l, h in qs]
    if i == 7:
        n = R(1, 10)
        e = [[C([-1, 1]) * (V() + 1) for _ in range(2)] for _ in range(q)]
        return [n, e], next(
            (
                list(x)
                for x in product([0, 1], repeat=n)
                if all(any(x[abs(k) - 1] == (k > 0) for k in pair) for pair in e)
            ),
            [],
        )
    if i == 8:
        x = R(2, 160) ** 2 + C([-1, 0, 1])
        return [x], sum(
            all(t % (k * k) for k in range(2, isqrt(t) + 1)) for t in range(1, x + 1)
        )
    if i == 9:
        s = ""
        for _ in range(q):
            k = R(4 if s else 2)
            c = C(alpha)
            ops.append([k, c] if k < 2 else [k])
            s = [c + s, s + c, s[1:], s[:-1]][k]
            p = pals(s)
            ans.append(
                [
                    len(p),
                    max((len(x) for x in p if s.startswith(x)), default=0),
                    max((len(x) for x in p if s.endswith(x)), default=0),
                ]
            )
        return [ops], ans
    if i == 10:
        return [s], [len(pals(s[:k])) for k in range(1, n + 1)]
    if i == 11:
        a = [x % P for x in a]
        c = [val() % P for _ in a]
        k = R(200)
        d = a[:]
        while len(d) <= k:
            d.append(sum(x * y for x, y in zip(c, reversed(d))) % P)
        return [a, c, k], d[k]
    if i == 12:
        n = R(1, 9)
        m = R(1, 9)
        e = r.sample(list(product(range(n), range(m))), R(n * m + 1))
        d = {0: []}
        for u in range(n):
            for mask, p in list(d.items()):
                for v in range(m):
                    if (u, v) in e and not mask >> v & 1:
                        d[mask | 1 << v] = p + [[u, v]]
        return [n, m, e], max(d.values(), key=len)
    if i == 13:
        e = [
            [u, v, val()]
            for u, v in r.sample(
                [(u, v) for u in range(n) for v in range(n) if u != v],
                min(q, n * (n - 1)),
            )
        ]
        u, v = r.sample(range(n), 2)
        d = {u: [0, [u]]}
        for _ in range(n):
            for x, y, w in e:
                if x in d and d[x][0] + w < d.get(y, [10**20])[0]:
                    d[y] = [d[x][0] + w, d[x][1] + [y]]
        return [n, e, u, v], d.get(v, [-1, []])
    if i in (14, 21):
        b = a[:]
        e = set()
        for z in range(q + 1):
            u, v = sorted(r.sample(range(n), 2))
            op = 3 if z == q else R(4)
            if i == 21:
                ops.append([int(op >= 2), u, v])
                if op < 2:
                    e.add((u, v))
                else:
                    ans.append(int(v in comp(u, e)))
            elif op == 0 and e:
                x, y = C(sorted(e))
                e.remove((x, y))
                ops.append([1, y, x])
            elif op <= 1 and (u, v) not in e:
                e.add((u, v))
                ops.append([0, u, v])
            elif op == 2:
                x = val()
                b[v] += x
                ops.append([2, v, x])
            else:
                ops.append([3, u])
                ans.append(sum(b[t] for t in comp(u, e)))
        return [a if i == 14 else n, ops], ans
    if i == 15:
        t = word(n)
        qs = [[R(n + 1), *sorted([R(n + 1), R(n + 1)])] for _ in range(q)]
        for k, l, h in qs:
            d = [0] * (h - l + 1)
            for x in s[:k]:
                old = d
                d = [0]
                for z, y in enumerate(t[l:h]):
                    d.append(max(d[-1], old[z + 1], old[z] + (x == y)))
            ans.append(d[-1])
        return [s, t, qs], ans
    if i == 16:
        alpha += "*"
        s = word(n)
        t = word(R(1, n + 1))
        return [s, t], [
            int(all(x == y or "*" in (x, y) for x, y in zip(s[z:], t)))
            for z in range(n - len(t) + 1)
        ]
    if i == 17:
        p = [[R(-n, n), R(-n, n)] for _ in a]
        return [p], list(
            min(
                combinations(range(n), 2),
                key=lambda z: sum((x - y) ** 2 for x, y in zip(p[z[0]], p[z[1]])),
            )
        )
    if i == 18:
        e = [[V(), V()] for _ in range(q)]
        d = [reach(v, e) for v in range(n)]
        left = set(range(n))
        while left:
            u = max(left, key=lambda x: len(d[x]))
            g = [x for x in sorted(left) if u in d[x] and x in d[u]]
            ans.append(g)
            left -= set(g)
        return [n, e], ans
    if i == 19:
        a = r.sample(range(n), n)
        return [a, qs], [len(lis(a[l:h])) for l, h in qs]
    if i == 20:
        return [s], len({s[l:h] for l in range(n) for h in range(l + 1, n + 1)})
    if i in (22, 28):
        b = a[:]
        for l, h in qs + [[0, n]]:
            if (l, h) == (0, n) or R(4) == 0:
                ops.append([3 if i == 22 else 1, l, h])
                ans.append(sum(b[l:h]))
            elif i == 28:
                x = val()
                ops.append([0, l, x])
                b[l] += x
            else:
                k = R(3)
                x = val() * C([-1, 1])
                ops.append([k, l, h, x])
                for z in range(l, h):
                    b[z] = [min(b[z], x), max(b[z], x), b[z] + x][k]
        return [a, ops], ans
    if i == 23:
        return [s], sorted(range(n), key=lambda k: s[k:])
    if i == 24:
        return [a], lis(a)
    if i == 25:
        m = 1 << R(7)
        a, b = [[val() % P for _ in range(m)] for _ in range(2)]
        return [a, b], [
            sum(a[t] * b[k ^ t] for t in range(m) if t & k == t) % P for k in range(m)
        ]
    if i == 26:
        qs = [[l, h, R(h - l)] for l, h in qs]
        return [a, qs], [sorted(a[l:h])[k] for l, h, k in qs]
    if i == 27:
        for l in range(n):
            for h in range(l + 2, n + 1):
                for p in range(1, (h - l) // 2 + 1):
                    if s[l : h - p] == s[l + p : h]:
                        if (not l or s[l - 1] != s[l + p - 1]) and (
                            h == n or s[h] != s[h - p]
                        ):
                            ans.append([p, l, h])
                        break
        return [s], sorted(ans)
    if i == 29:
        a = [x % P for x in a]
        b = [val() % P for _ in range(q)]
        ans = [0] * (n + q - 1)
        for k, x in enumerate(a):
            for l, y in enumerate(b):
                ans[k + l] = (ans[k + l] + x * y) % P
        return [a, b], ans
    if i == 30:
        for z in range(2 * n - 1):
            l = z // 2
            h = (z + 1) // 2
            while l >= 0 and h < n and s[l] == s[h]:
                l -= 1
                h += 1
            ans.append(h - l - 1)
        return [s], ans


def maximum(i, r):
    """Construct large inputs whose answers follow from their structure."""
    n = 500000
    x = r.randrange(3, 99)
    a, b = r.sample("abcdefghijklmnopqrstuv", 2)
    if i == 1:
        return [a * 8000], list(range(8000, 0, -1))
    if i == 2:
        # Sum 2j selects j of a million identical weights.
        ans = [0] * n
        c = 1
        for j in range(1, n // 2 + 1):
            c = c * (1000001 - j) * pow(j, -1, 998244353) % 998244353
            ans[2 * j - 1] = c
        return [[2] * 1000000, n], ans
    if i == 3:
        n = 200000
        return [
            [x] * n,
            [[j - 1, j] for j in range(1, n)],
            [[1, 0, 1, x], [2, 0, 1]] * (n // 2),
        ], [(j + 2) * x for j in range(n // 2)]
    if i == 4:
        return [[0] * 1599, [[1599, j] for j in range(1600)]], [0] * 1599 + [1599]
    if i == 5:
        return [[x] * 512], [1]
    if i == 6:
        n = 100000
        return [[x] * n, [[j, n] for j in range(n)]], [[x, n - j] for j in range(n)]
    if i == 7:
        return [500, [[-1, -1]] + [[j, -j - 1] for j in range(1, 500)]], [0] * 500
    if i == 8:
        # 10^18 and its neighbour below are separated by a non-squarefree number.
        return [10**18 - 1], 607927101854022750
    if i == 9:
        return [[[0, a]] * n], [[j] * 3 for j in range(1, n + 1)]
    if i == 10:
        return [a * 1000000], list(range(1, 1000001))
    if i == 11:
        d = 8192
        return [list(range(d)), [0] * (d - 1) + [1], 10**18], 10**18 % d
    if i == 12:
        pairs = [[j, 999 - j] for j in range(1000)]
        return [1000, 1000, pairs + [[j, j] for j in range(1000)]], pairs
    if i == 13:
        edges = (
            [[0, j, j * x] for j in range(1, 1000)]
            + [[j, 999, 10**9] for j in range(1, 999)]
            + [[j, 0, 1] for j in (4, 5, 6)]
        )
        r.shuffle(edges)
        return [1000, edges, 0, 999], [999 * x, [0, 999]]
    if i == 14:
        n = 300000
        return [
            [x] * n,
            [[0, 0, j] for j in range(1, n // 2 + 1)] + [[3, j] for j in range(n // 2)],
        ], [x * (n // 2 + 1)] * (n // 2)
    if i == 15:
        q = [[j % 1001, j // 1001, 1000] for j in range(n)]
        return [a * 1000, b * 1000, q], [0] * n
    if i == 16:
        return [a * 524288, "*" * 262144], [1] * 262145
    if i == 17:
        return [[[(j % 100) * 2, (j // 100) * 2] for j in range(2499)] + [[0, 0]]], [
            0,
            2499,
        ]
    if i == 18:
        return [1500, [[j, (j - 1) % 1500] for j in range(1500)]], [list(range(1500))]
    if i == 19:
        n = 100000
        return [list(reversed(range(n))), [[0, j] for j in range(1, n + 1)]], [1] * n
    if i == 20:
        return [(a + b) * (n // 2)], 2 * n - 1
    if i == 21:
        return [
            8000,
            [[0, 0, j] for j in range(1, 4001)]
            + [[1, j, 1] for j in range(4000, 8000)],
        ], [1] + [0] * 3999
    if i == 22:
        n = 200000
        return [[x] * n, [[2, 0, n, -1], [3, 0, n]] * (n // 2)], [
            n * (x - j) for j in range(1, n // 2 + 1)
        ]
    if i == 23:
        return [a * n], list(reversed(range(n)))
    if i == 24:
        return [list(reversed(range(4000)))], [0]
    if i == 25:
        n = 1 << 20
        return [[x] * n, [1] * n], [(x << j.bit_count()) % 998244353 for j in range(n)]
    if i == 26:
        n = 200000
        return [list(range(n)), [[j, n, 0] for j in range(n)]], list(range(n))
    if i == 27:
        return [a * 200000], [[1, 0, 200000]]
    if i == 28:
        return [[x] * 3000, [[1, 0, j] for j in range(1, 3001)]], [
            x * j for j in range(1, 3001)
        ]
    if i == 29:
        return [[x] * 128, [1] * 128], [
            x * j % 257 for j in list(range(1, 129)) + list(range(127, 0, -1))
        ]
    if i == 30:
        return [(a + b) * 3000], [
            0 if j % 2 else min(j + 1, 11999 - j) for j in range(11999)
        ]
    raise ValueError("Unknown task")


def generate(pid, seed, folder):
    rng = Random(f"arb-open-v1/{seed}/{pid}")
    i = int(pid[1:])
    public = [t for t in records("public-tests.jsonl") if t["problem_id"] == pid]

    def dump(x):
        return json.dumps(x, separators=(",", ":"))

    seen = {dump(t["arguments"]) for t in public}
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as work:
        name = pid + ".jsonl.gz"
        path = Path(work) / name
        with gzip.GzipFile(str(path), "wb", mtime=0, compresslevel=3) as f:
            for j in range(75):
                for _ in range(1000):
                    args, out = sample(i, j, rng) if j < 74 else maximum(i, rng)
                    key = dump(args)
                    if key not in seen:
                        break
                else:
                    raise ValueError("Unable to sample unique inputs")
                seen.add(key)
                row = dict(
                    problem_id=pid,
                    case_id=f"{pid}-H{j+1:02}",
                    visibility="private",
                    validation=public[0]["validation"],
                    kind="small" if j < 74 else "maximum",
                    arguments=args,
                    output=out,
                )
                f.write((dump(row) + "\n").encode())
        del args, out, row, seen, key
        for _ in load_pack(Path(work), pid):
            pass
        os.replace(path, folder / name)
    print(pid, "75 local cases ready", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    ids = [t["id"] for t in records("prompts.jsonl")]
    parser.add_argument("problem", nargs="?", choices=ids)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    for pid in [args.problem] if args.problem else ids:
        generate(pid, args.seed, ROOT / ".local-cases" / str(args.seed))
