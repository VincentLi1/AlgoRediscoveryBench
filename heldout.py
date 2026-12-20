"""Check an operator's private case packs without printing their contents."""
import argparse
from bisect import bisect_left
from collections import defaultdict
import gzip
import json
from pathlib import Path
from benchmark import ROOT, records, check


def accepts(pid, args, expected, answer):
    """Compare a well-typed answer with a trusted oracle or optimum witness."""
    if pid == "P05":
        a, = args
        p = 257
        d = len(answer)
        if d != len(expected) or any(not 0 <= x < p for x in answer):
            return False
        terms = [(j,x) for j,x in enumerate(answer, 1) if x]
        return all(sum(a[i-j]*x for j,x in terms) % p == a[i] for i in range(d,len(a)))
    if pid == "P06":
        a, queries = args
        positions = defaultdict(list)
        for i, x in enumerate(a):
            positions[x].append(i)
        if len(answer) != len(queries):
            return False
        for (l,r), (v,c), (_,best) in zip(queries, answer, expected):
            loc = positions[v]
            if c != best or bisect_left(loc,r)-bisect_left(loc,l) != c:
                return False
        return True
    if pid == "P07":
        n, clauses = args
        if not expected:
            return answer == []
        return (len(answer) == n and all(x in (0,1) for x in answer)
                and all(any(answer[abs(x)-1] == (x>0) for x in pair) for pair in clauses))
    if pid == "P12":
        edges = set(map(tuple, args[2]))
        return (len(answer) == len(expected) == len({x for x,y in answer})
                == len({y for x,y in answer}) and all(tuple(e) in edges for e in answer))
    if pid == "P13":
        n, edges, s, t = args
        cost, path = answer
        if expected[0] == -1:
            return answer == [-1,[]]
        weight = {(u,v):w for u,v,w in edges}
        return (cost == expected[0] and bool(path) and path[0] == s and path[-1] == t
                and len(path) == len(set(path))
                and sum(weight.get(edge, float("inf")) for edge in zip(path,path[1:])) == cost)
    if pid == "P17":
        points, = args
        def distance(pair):
            u,v = pair
            return sum((x-y)**2 for x,y in zip(points[u],points[v]))
        return (len(answer) == 2 and answer[0] != answer[1]
                and all(0 <= x < len(points) for x in answer)
                and distance(answer) == distance(expected))
    if pid == "P18":
        n, edges = args
        group = [-1]*n
        if len(answer) != len(expected) or set(map(frozenset,answer)) != set(map(frozenset,expected)):
            return False
        for i, vertices in enumerate(answer):
            if not vertices:
                return False
            for v in vertices:
                if not 0 <= v < n or group[v] != -1:
                    return False
                group[v] = i
        return -1 not in group and all(group[u] <= group[v] for u,v in edges)
    if pid == "P24":
        a, = args
        return (len(answer) == len(expected) and all(0 <= i < len(a) for i in answer)
                and all(i < j and a[i] < a[j] for i,j in zip(answer,answer[1:])))
    return answer == expected


def load_pack(folder, pid):
    public = [x for x in records("public-tests.jsonl") if x["problem_id"] == pid]
    def key(args):
        return json.dumps(args, separators=(",",":"))
    seen = {key(x["arguments"]) for x in public}
    for case in public:
        check(accepts(pid, case["arguments"], case["output"], case["output"]), case["case_id"])
    maximum = count = 0
    with gzip.open(folder / (pid+".jsonl.gz"), "rt", encoding="utf-8") as stream:
        for count, line in enumerate(stream, 1):
            item = json.loads(line)
            label = f"{pid}-H{count:02}"
            check(item["visibility"] == "private" and item["problem_id"] == pid
                  and item["case_id"] == label and item["validation"] == public[0]["validation"], label)
            args, answer = item["arguments"], item["output"]
            encoded = key(args)
            check(encoded not in seen, f"Duplicate input {label}")
            seen.add(encoded)
            check(accepts(pid, args, answer, answer), f"Invalid witness {label}")
            check(item["kind"] in ("small", "maximum"), label)
            maximum += item["kind"] == "maximum"
            yield item
    check(count == 75 and maximum == 1, f"Incomplete private pack for {pid}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=ROOT/".heldout")
    args = parser.parse_args()
    for task in records("prompts.jsonl"):
        for case in load_pack(args.folder, task["id"]):
            pass
        print(task["id"], "75 private cases checked", flush=True)
