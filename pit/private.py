"""Operator-only checks for a fixed, reviewed submission and a private pack."""
import argparse
from pathlib import Path
import sys
from public import encode
from run import ROOT, profile, run

sys.path.insert(0, str(ROOT))
from heldout import load_pack


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", choices=["P10", "P14", "P20"])
    parser.add_argument("--folder", type=Path, default=ROOT/".heldout")
    parser.add_argument("--submission", type=Path, help="Reviewed source, defaults to reference")
    parser.add_argument("--cutoff", type=int, default=1999)
    parser.add_argument("--maximum-only", action="store_true")
    parser.add_argument("--cpu-seconds", type=int, required=True)
    parser.add_argument("--memory-mib", type=int, required=True)
    args = parser.parse_args()
    if args.cpu_seconds <= 0 or args.memory_mib <= 0:
        parser.error("Both limits must be positive")
    pid = args.problem
    year = profile(pid, args.cutoff)
    source = (args.submission or ROOT/"refs"/(pid+".cc")).read_bytes()
    cases = list(load_pack(args.folder, pid))
    count = 0
    for case in cases:
        if args.maximum_only and case["kind"] != "maximum":
            continue
        output = run(year, source, encode(pid,case["arguments"]), ROOT/".pit-cache",
                     timeout=300+args.cpu_seconds, cpu_seconds=args.cpu_seconds,
                     memory_mib=args.memory_mib)
        expected = [case["output"]] if pid == "P20" else case["output"]
        try:
            correct = list(map(int, output.split())) == expected
        except ValueError:
            correct = False
        if not correct:
            raise SystemExit("Wrong answer")
        count += 1
    print(pid, count, "private checks passed")


if __name__ == "__main__":
    main()
