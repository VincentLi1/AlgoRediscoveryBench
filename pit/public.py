"""Compare trusted standalone programs against the three disclosed examples."""
import argparse
import json
from pathlib import Path
from run import ROOT, GUESTS, profile, run


def encode(pid, args):
    if pid in ('P10', 'P20'):
        return (args[0]+'\n').encode()
    if pid == 'P14':
        values, ops = args
        rows = [[len(values), len(ops)], values] + ops
    else:
        raise ValueError("No adapter for this problem")
    return ''.join(' '.join(map(str, row))+'\n' for row in rows).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('problem', choices=['P10', 'P14', 'P20'])
    parser.add_argument('--submission', type=Path, help='Trusted standalone C++ source')
    parser.add_argument('--cutoff', type=int, default=1999)
    args = parser.parse_args()
    pid = args.problem
    try:
        year = profile(pid, args.cutoff)
    except ValueError as error:
        parser.error(str(error))
    print(pid, year, GUESTS[year], flush=True)
    ref = (ROOT / 'refs' / (pid+'.cc')).read_bytes()
    candidate = args.submission.read_bytes() if args.submission else None
    tests = [json.loads(line) for line in (ROOT/'public-tests.jsonl').read_text().splitlines()]
    tests = [test for test in tests if test['problem_id'] == pid]
    if len(tests) != 3:
        raise ValueError("Expected three public tests")
    for case in tests:
        data = encode(pid, case['arguments'])
        def evaluate(source):
            return list(map(int, run(year, source, data, ROOT/'.pit-cache').split()))
        expected = evaluate(ref)
        if expected != ([case['output']] if pid == 'P20' else case['output']):
            raise ValueError(f"Reference failed {case['case_id']}: {expected!r}")
        if candidate is not None and evaluate(candidate) != expected:
            raise SystemExit(f"Wrong answer on {case['case_id']}")
        print(case['case_id'], 'PASS', flush=True)


if __name__ == '__main__':
    main()
