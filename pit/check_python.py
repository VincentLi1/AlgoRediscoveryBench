"""Check Python guest time, then compare two programs on a disclosed input."""

from python34 import run_python, ROOT
from run import ProgramFailure

if __name__ == "__main__":
    probe = b'import sys,time,os;print(sys.version.split()[0],time.gmtime()[:3],os.getuid(),os.path.exists("/cases"),os.path.exists("/init"))'
    if (
        run_python(2021, probe, [b""])[0].strip()
        != b"3.4.2 (2021, 12, 30) 100 False False"
    ):
        raise ValueError("Guest probe failed")
    data = b"220\n" + 220 * b"1 a\n"
    answer = [j for i in range(1, 221) for j in [i] * 3]
    for name, seconds, slow in [
        ("refs", 2, False),
        ("controls", 2, True),
        ("controls", 150, False),
    ]:
        m = {}
        try:
            out = run_python(
                2021, (ROOT / name / "P09.py").read_bytes(), [data], seconds, 512, m
            )[0]
        except ProgramFailure as e:
            if not slow or e.signal not in (9, 24) or e.cpu_ms < 1900:
                raise
            print(name, "stopped at CPU limit", m, flush=True)
        else:
            if slow or list(map(int, out.split())) != answer:
                raise ValueError("Unexpected calibration result")
            print(name, "correct", m, flush=True)
