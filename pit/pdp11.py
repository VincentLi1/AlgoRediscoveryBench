"""Build a pinned PDP-11 simulator. Compilation and execution use separate V6 disks."""

import hashlib
import subprocess
import tempfile
import tarfile
from pathlib import Path
from run import HERE, ROOT
from verdict import Rejected

URL = "https://codeload.github.com/rsc/unix/tar.gz/026f13eb61ea2a668af39dc2a0b9105cb7a48100"
DIGEST = "a4042a5729115244599fb630b81a385843206518003653b5316cf0eb21a75e6a"
CACHE = ROOT / ".pit-cache/pdp11"
EXE = CACHE / "v6"


def prepare():
    CACHE.mkdir(parents=True, exist_ok=True)
    archive = CACHE / "v6.tar.gz"
    subprocess.run(
        [
            "curl",
            "-q",
            "-fsS",
            "--proto",
            "=https",
            "--max-time",
            "120",
            "-o",
            archive,
            URL,
        ],
        check=True,
    )
    if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unrecognized PDP-11 sources")
    with tempfile.TemporaryDirectory() as tmp, tarfile.open(archive) as tar:
        for item in tar:
            path = Path(*Path(item.name).parts[1:])
            if not item.isfile() or not (
                str(path) in ("go.mod", "go.sum", "v6unix/disk.txtar")
                or (path.parent.name in ("v6unix", "pdp11") and path.suffix == ".go")
            ):
                continue
            dest = Path(tmp) / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(tar.extractfile(item).read())

        def patch(name, old, new):
            p = Path(tmp) / "v6unix" / name
            s = p.read_text()
            if s.count(old) != 1:
                raise ValueError("Simulator source mismatch")
            p.write_text(s.replace(old, new))

        patch(
            "sys4.go", "const boottime = 177300290", "var Epoch int64\nvar Steps int64"
        )
        patch("sys4.go", "t := boottime +", "t := Epoch +")
        patch(
            "proc.go",
            "n := 100\n",
            "n := 1\n Steps++\n if Steps>150000000 {os.Exit(90)}\n",
        )
        (Path(tmp) / "v6unix/bridge.go").write_bytes(
            (HERE / "pdp11/bridge.go.in").read_bytes()
        )
        (Path(tmp) / "main.go").write_bytes((HERE / "pdp11/main.go").read_bytes())
        subprocess.run(
            ["go", "build", "-trimpath", "-mod=readonly", "-o", EXE, "main.go"],
            cwd=tmp,
            check=True,
        )
        (CACHE / "digest").write_text(hashlib.sha256(EXE.read_bytes()).hexdigest())


def invoke(year, mode, data):
    if (
        year < 1975
        or hashlib.sha256(EXE.read_bytes()).hexdigest()
        != (CACHE / "digest").read_text()
    ):
        raise ValueError("Invalid PDP-11 image")
    p = subprocess.run(
        [
            "/usr/bin/sandbox-exec",
            "-D",
            f"EXE={EXE.resolve()}",
            "-f",
            HERE / "pdp11.sb",
            EXE,
            str(year),
            mode,
        ],
        input=data,
        env={"GOMAXPROCS": "1"},
        timeout=60,
        capture_output=True,
    )
    if p.returncode == 90:
        raise Rejected("PDP-11 step limit")
    if p.returncode == 91 or (mode == "compile" and b"panic: no such file" in p.stderr):
        raise Rejected("PDP-11 compilation or execution failed")
    if p.returncode or not p.stderr.startswith(b"STEPS "):
        raise ValueError("PDP-11 compilation or execution failed")
    return p.stdout, int(p.stderr.split()[-1])


if __name__ == "__main__":
    prepare()
