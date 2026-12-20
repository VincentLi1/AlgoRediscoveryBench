# Historical execution

This is a **public-case prototype for trusted source code**. It runs C++ inside a disposable 32-bit Linux virtual machine. Keep model-generated code out of this runner until an external sandbox, resource accounting and a hardened result channel are in place.

## Try the reference programs

The host needs Python 3.9+, curl, ar, tar, QEMU with the i386 system emulator and e2fsprogs with mke2fs and debugfs on PATH. On macOS with Homebrew, the e2fsprogs commands are in `$(brew --prefix e2fsprogs)/sbin`. Use a case-sensitive filesystem when available. Run from the repository root.

```sh
python3 pit/public.py P10
python3 pit/public.py P14
python3 pit/public.py P20
python3 pit/public.py P14 --submission refs/P14.cc
```

The first use downloads the locked Debian packages into `.pit-cache/`. Subsequent runs can use the cache offline. One guest boots for each program and input. The last command checks both sides of the comparison using a known-good source. Set `--cutoff YEAR` to lower the default 1999 ceiling.

| Reference | Standard input | Standard output |
| --- | --- | --- |
| P10 | One lowercase string | One distinct count per prefix |
| P14 | n q, then n weights, then one numeric operation per line | One sum per type 3 query |
| P20 | One lowercase string | Number of distinct nonempty substrings |

Write standalone programs with a main function. Separate integer outputs with whitespace. For other tasks the function prompts remain dataset records. No automatic translation from modern programming languages is allowed.

## Environment selection

The model cutoff and the year before the reference are both ceilings. The latest compatible installed profile wins. If there is no eligible profile, the run stops before compilation. The year tags refer to selected publications, not necessarily the first solutions of these problems. P20 uses a 1999 suffix-sorting reference and also admits older solutions. Do not use that date as evidence that counting distinct substrings was new in 1999.

| Guest | Compiler | Guest libraries | Kernel |
| --- | --- | --- | --- |
| [Debian bo](1997.json) | GNU C++ 2.7.2.1 | libc 5.4.33, libg++ 2.7.2.1 | Linux 2.0.30 |
| [Debian slink](1999.json) | GNU C++ egcs 2.91.66 | libc 2.0.7, libstdc++ 2.9 | Linux 2.0.36 |

The lock files contain archived package URLs and SHA-256 digests. The historical userspace, kernel, assembler and linker come from those packages. Each VM gets one source, one input, an initialization script and the guest files. There is no guest NIC, shared host directory, package feed, evaluator key, expected output or other solution. Both programs use the same compiler flags, CPU model, 256 MiB guest memory and clock setting. Only the operator sees the guest serial log. Host Python prepares disk images and compares answers outside the VM.

The emulator, firmware and disk-building tools are modern. The clock starts on December 30 of the guest year. This setup constrains the available software. It does not reproduce period hardware speed or eliminate every detectable sign of emulation. The 60-second host watchdog includes boot and compilation. It is not a scoring threshold.

## Coverage by task

| Tasks | Runtime status |
| --- | --- |
| P14, P20 | 1997 guest with reference programs and public checks |
| P10 | 1999 guest with a reference program and public checks |
| Other 14 modern tasks | Compatible 1999 guest, pending adapters and reference programs |
| P13 (1959) | FORTRAN II candidate, no verified guest |
| P05, P29, P18, P12, P17, P21, P24, P30, P07 (1969–79) | FORTRAN IV candidate, no verified guest |
| P04 (1984) | Period C or FORTRAN 77 candidate, no verified guest |
| P28, P01 (1994–97) | Earlier GNU C or C++ release needed |

These are proposed language families for the unsupported problems. They are not executable profiles. No public test count is a substitute for testing the full input sizes on the selected runtime.

Run `python3 pit/test_profiles.py` to check that the selector enforces both ceilings, an invalid archive fails before extraction and the public adapters encode the required input formats.

## Remaining coverage

For scientific tasks from the late 1950s and 1960s, start toolchain research with [FORTRAN](https://www.ibm.com/history/fortran). For the 1970s and 1980s consider period FORTRAN and C implementations. A language name or modern compiler compatibility flag does not establish historical availability. Require an archived release, libraries, an executable reference and a feasible memory profile before enabling a task. No verified cross-era popularity ranking is assumed. The 1997 and 1999 profiles use available GNU C++ toolchains for these algorithm tasks.

The host may generate and check test data independently. Never expose later headers, generators, checker diagnostics, reference code, algorithm names or solution URLs to the solver. Record the guest lock hash, runner revision, task revision, language, model cutoff and test hashes with results. Report unsupported tasks separately. Do not mix demonstration runs with held-out pass@k.
