"""Boot an offline 32-bit Debian Jessie Python guest."""

import gzip, io, tarfile, stat, struct, hashlib, json, tempfile, subprocess
from run import ROOT, HERE, Path, execute, isolate, parse_results


def runtime(fetch=False):
    cache = ROOT / ".pit-cache/python34"
    cache.mkdir(exist_ok=True, parents=True)
    files = {}
    for name, (path, sha) in json.loads((HERE / "python34.json").read_text()).items():
        deb = cache / (name + ".deb")
        if fetch and not deb.exists():
            execute(
                "curl",
                "-q",
                "-fsSL",
                "--retry",
                "2",
                "--proto",
                "=https",
                "-o",
                deb,
                "https://archive.debian.org/debian/" + path,
            )
        if hashlib.sha256(deb.read_bytes()).hexdigest() != sha:
            raise ValueError("Bad archive " + name)
        member = next(
            x
            for x in execute("ar", "t", deb).decode().splitlines()
            if x.startswith("data.tar")
        )
        with tarfile.open(fileobj=io.BytesIO(execute("ar", "p", deb, member))) as t:
            for f in t:
                p = f.name.removeprefix("./")
                if p.startswith("boot/vmlinuz-"):
                    kernel = t.extractfile(f).read()
                if p.startswith(
                    (
                        "lib/i386-linux-gnu/",
                        "usr/lib/i386-linux-gnu/",
                        "usr/lib/python3.4/",
                    )
                ) or p in ("usr/bin/python3.4", "lib/ld-linux.so.2"):
                    if f.isfile() or f.islnk():
                        files[p] = (0o100755, t.extractfile(f).read())
                    if f.issym():
                        files[p] = (0o120777, f.linkname.encode())
    return kernel, files


def archive(files, year):
    import calendar

    stamp = calendar.timegm((year, 1, 1, 0, 0, 0))
    data = bytearray()

    def add(name, mode, body, major=0, minor=0):
        key = name.encode() + b"\0"
        data.extend(
            b"070701"
            + b"".join(
                b"%08x" % x
                for x in (
                    len(data) + 1,
                    mode,
                    0,
                    0,
                    1,
                    stamp,
                    len(body),
                    0,
                    0,
                    major,
                    minor,
                    len(key),
                    0,
                )
            )
        )
        data.extend(key)
        data.extend(bytes(-len(data) % 4))
        data.extend(body)
        data.extend(bytes(-len(data) % 4))

    dirs = {"dev"}
    for path in files:
        dirs.update(str(p) for p in Path(path).parents if str(p) != ".")
    for d in sorted(dirs):
        add(d, 0o40755, b"")
    add("dev/console", 0o20600, b"", 5, 1)
    add("dev/null", 0o20666, b"", 1, 3)
    add("dev/urandom", 0o20444, b"", 1, 9)
    for p, (mode, body) in files.items():
        add(p, mode, body)
    add("TRAILER!!!", 0, b"")
    return gzip.compress(data, compresslevel=1, mtime=0)


def run_python(year, source, inputs, cpu_seconds=120, memory_mib=512, metrics=None):
    if year < 2019:
        raise ValueError("Wrong Python vintage")
    kernel, files = runtime()
    init = (
        (HERE / "pyinit.py.in")
        .read_bytes()
        .replace(b"YEAR", str(year).encode())
        .replace(b"SECONDS", str(cpu_seconds).encode())
        .replace(b"MEMORY", str(memory_mib).encode())
    )
    files.update(
        {
            "init": (0o100700, init),
            "program.py": (0o100444, source),
            "cases": (
                0o100600,
                b"".join(struct.pack("<I", len(x)) + x for x in inputs),
            ),
        }
    )
    with tempfile.TemporaryDirectory() as work:
        temp = Path(work)
        (temp / "boot.img").write_bytes(kernel)
        (temp / "root.img").write_bytes(archive(files, year))
        cmd = [
            "qemu-system-i386",
            "-no-user-config",
            "-cpu",
            "Haswell",
            "-m",
            "1024",
            "-nic",
            "none",
            "-display",
            "none",
            "-serial",
            "stdio",
            "-monitor",
            "none",
            "-no-reboot",
            "-kernel",
            "boot.img",
            "-initrd",
            "root.img",
            "-append",
            "console=ttyS0 quiet panic=1 nokaslr",
            "-rtc",
            "base=%d-12-30T12:00:00,clock=vm" % year,
        ]
        cmd, env = isolate(cmd, temp)
        log = subprocess.run(
            cmd,
            env=env,
            cwd=temp,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=cpu_seconds * 3 + 90,
        ).stdout.replace(b"\r\n", b"\n")
        if b"ARB_STATUS_0\n" not in log:
            raise ValueError("Guest failed " + repr(log[:750:]))
        return parse_results(
            log.split(b"ARB_STATUS_0")[0] + b"ARB_STATUS_0\n",
            len(inputs),
            cpu_seconds,
            metrics,
            True,
        )


if __name__ == "__main__":
    runtime(True)
