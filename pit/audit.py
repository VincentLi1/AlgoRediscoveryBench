"""Operator-only integration checks for each historical guest."""

from datetime import datetime, timezone
from run import HERE, ROOT, GUESTS, run, toolchain, profile


def audit(year):
    vintage = toolchain(year)
    result = run(
        year, (HERE / "probe.cc").read_bytes(), b"", ROOT / ".pit-cache"
    ).decode("ascii")
    clock, wall, build, compiler, release, kernel = result.splitlines()
    expected = datetime(year, 12, 30, 12, tzinfo=timezone.utc)
    for field in (clock, wall):
        seconds = int(field) - int(expected.timestamp())
        if not 0 <= seconds < 120:
            raise ValueError(f"Clock outside expected interval for {year}")
    if build != f"Dec 30 {year}" or release != GUESTS[vintage][0]:
        raise ValueError(f"Build date or kernel mismatch for {year}")
    if GUESTS[vintage][1] not in compiler or str(vintage) not in kernel:
        raise ValueError(f"Compiler or kernel build mismatch: {compiler}, {kernel}")
    print(f"{year} PASS — UNIX time {clock}, {build}, {compiler}, Linux {release}")


def audit_pdp(year):
    import struct
    from pdp11 import invoke

    source = b"main(){int t[2];time(t);write(1,t,4);return(0); }\n"
    binary, _ = invoke(year, "compile", source)
    data, _ = invoke(year, str(len(binary)), binary + b"1\n")
    hi, lo = struct.unpack("<HH", data)
    expected = datetime(year, 12, 30, 12, tzinfo=timezone.utc).timestamp()
    if not 0 <= hi * 65536 + lo - expected < 120:
        raise ValueError("Bad PDP-11 time")
    print(year, "PDP-11 clock PASS")


if __name__ == "__main__":
    from grade import PDP, CPU
    from python34 import run_python

    for pid in PDP:
        audit_pdp(profile(pid))
    for year in sorted(set(GUESTS) | {profile(pid) for pid in CPU if pid != "P09"}):
        audit(year)
    year = profile("P09")
    result = run_python(
        year, b"import time,sys;print(sys.version.split()[0],time.gmtime()[:3])", [b""]
    )
    if result != [("3.4.2 (%d, 12, 30)\n" % year).encode()]:
        raise ValueError("Bad Python guest")
    print(year, "Python clock PASS")
