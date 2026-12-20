"""Operator-only integration checks for each historical guest."""
from datetime import datetime, timezone
from run import HERE, ROOT, GUESTS, run, toolchain, profile


def audit(year):
    vintage = toolchain(year)
    result = run(year, (HERE/'probe.cc').read_bytes(), b'',
                 ROOT/'.pit-cache').decode('ascii')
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


if __name__ == '__main__':
    for year in sorted(set(GUESTS) | {profile(pid) for pid in ("P10","P14","P20")}):
        audit(year)
