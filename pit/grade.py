"""Grade one fixed source file. Only the operator sees this result."""

import argparse, sys
from run import ROOT, Path, profile, run
from formats import CARDS, LINUX, card_input, linux_input, decode

sys.path.insert(0, str(ROOT))
from heldout import accepts, load_pack, records

PDP = {"P01": 8, "P04": 6, "P07": 2, "P28": 45}
IBM = {
    "P05": 22,
    "P12": 20,
    "P13": 20,
    "P17": 30,
    "P18": 15,
    "P21": 75,
    "P24": 45,
    "P29": 4,
    "P30": 55,
}
CPU = {
    "P02": 240,
    "P03": 18,
    "P06": 4,
    "P08": 25,
    "P09": 180,
    "P10": 6,
    "P11": 60,
    "P14": 12,
    "P15": 10,
    "P16": 180,
    "P19": 12,
    "P20": 4,
    "P22": 6,
    "P23": 4,
    "P25": 220,
    "P26": 8,
    "P27": 4,
}


def suffix(pid):
    if pid in PDP:
        return ".c"
    if pid in IBM:
        return ".f"
    if pid == "P09":
        return ".py"
    if pid in CPU:
        return ".cc"
    raise ValueError("Unknown task")


def grade(pid, source, rows):
    year = profile(pid)

    def check(case, answer):
        if not accepts(pid, case["arguments"], case["output"], answer):
            raise ValueError("Wrong answer")

    peak = 0
    if pid in CARDS:
        if pid in PDP:
            from pdp11 import invoke

            exe, _ = invoke(year, "compile", source)
        else:
            from ibm704 import assets, build, evaluate, execute_deck

            files = assets()
            deck = build(files, source)
        for row in rows:
            a = row["arguments"]
            m = {}
            if pid in PDP:
                out, steps = invoke(year, str(len(exe)), exe + card_input(pid, a))
                ans = decode(pid, list(map(int, out.split())))
            else:
                if pid == "P13":
                    ans = evaluate(files, deck, a, m)
                else:
                    ans = decode(pid, execute_deck(files, deck, card_input(pid, a), m))
                steps = m["steps"]
            peak = max(peak, steps)
            if peak > (PDP | IBM)[pid] * 1000000:
                raise ValueError("Instruction limit exceeded")
            check(row, ans)
        return str(peak) + " instructions"
    for group in (
        [r for r in rows if r.get("kind") != "maximum"],
        [r for r in rows if r.get("kind") == "maximum"],
    ):
        if not group:
            continue
        data = [linux_input(pid, r["arguments"]) for r in group]
        m = {}
        if pid == "P09":
            from python34 import run_python

            outs = run_python(year, source, data, CPU[pid], 512, m)
        else:
            outs = run(
                year,
                source,
                data,
                ROOT / ".pit-cache",
                timeout=3 * CPU[pid] + 180,
                cpu_seconds=CPU[pid],
                memory_mib=96 if year < 1999 else 220,
                metrics=m,
            )
        peak = max(peak, m["cpu_ms"])
        for r, out in zip(group, outs, strict=True):
            check(r, decode(pid, list(map(int, out.split()))))
    return str(peak) + " ms guest CPU"


def main(private=False):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", choices=sorted(set(CARDS) | set(LINUX)))
    parser.add_argument("--private", action="store_true", default=private)
    parser.add_argument("--folder", type=Path, default=ROOT / ".heldout")
    parser.add_argument("--submission", type=Path)
    args = parser.parse_args()
    pid = args.problem
    rows = [r for r in records("public-tests.jsonl") if r["problem_id"] == pid]
    if len(rows) != 5:
        raise ValueError("Expected five examples")
    if args.private:
        pack = list(load_pack(args.folder, pid))
        if len(pack) != 75 or sum(r["kind"] == "maximum" for r in pack) != 1:
            raise ValueError("Invalid pack")
        rows += pack
    source = (args.submission or ROOT / "refs" / (pid + suffix(pid))).read_bytes()
    peak = grade(pid, source, rows)
    print(
        pid, len(rows), "ACCEPTED" if args.private else "public only", peak, flush=True
    )


if __name__ == "__main__":
    main()
