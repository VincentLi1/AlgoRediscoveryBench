"""Build a step-counting simulator from a pinned upstream source archive."""

import io
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile


def instrument(data):
    mono = shutil.which("mono")
    if not mono:
        raise ValueError("Mono runtime missing")
    compiler = Path(mono).resolve().parent.parent / "lib/mono/4.5/mcs.exe"
    with tempfile.TemporaryDirectory() as tmp, tarfile.open(
        fileobj=io.BytesIO(data)
    ) as archive:
        sources = []
        for member in archive:
            path = Path(member.name)
            if (
                not member.isfile()
                or path.suffix != ".cs"
                or path.parent.name != "Sim704"
            ):
                continue
            source = archive.extractfile(member).read().decode("utf-8-sig")
            if path.name == "CPU704.cs":
                if source.count("transfer = Step();") != 1:
                    raise ValueError("Unexpected simulator loop")
                source = source.replace(
                    "int HaltCnt = 0;", "int HaltCnt = 0; long steps = 0;"
                )
                source = source.replace(
                    "transfer = Step();",
                    """
                    if (++steps > 250000000) Environment.Exit(90);
                    transfer = Step();
                    if (halt) Console.Error.WriteLine("ARB_STEPS " + steps);
                """,
                )
            (Path(tmp) / path.name).write_text(source)
            sources.append(path.name)
        subprocess.run(
            [mono, compiler, "-optimize+", "-out:Sim704.exe", *sorted(sources)],
            cwd=tmp,
            timeout=30,
            check=True,
        )
        return (Path(tmp) / "Sim704.exe").read_bytes()
