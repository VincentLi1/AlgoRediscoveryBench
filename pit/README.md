# Historical execution

Export a single task with `python3 pit/offline.py P09 --text`. The [message digests](messages.json) cover all five examples, the input and output rules, and the assigned language. Only this text enters the one-shot session. The model receives no shell, files, compiler messages, timings or test feedback. Either disable web search or provide [point-in-time search](#optional-retrieval).

Use `--hide-complexity` with both `pit/offline.py` and `pit/grade.py` for [prompts without complexity hints](../README.md#complexity-hints). These have [separate pinned digests](messages-no-complexity.json). Omitting the flag preserves the original prompts and grading limits.

## Setup

Prompt export requires Python 3.10 or later. Execution requires macOS with sandbox-exec and Xcode Command Line Tools. Install QEMU with qemu-system-i386, e2fsprogs, Mono with mcs, and Go 1.21 or newer. The following commands run from the repository root. You can prepare just the guest you need.

```sh
brew install qemu e2fsprogs mono go
export PATH="$(brew --prefix e2fsprogs)/sbin:$PATH"
python3 pit/ibm704.py --prepare
python3 pit/pdp11.py
python3 pit/run.py --prepare
python3 pit/python34.py
```

Preparation downloads the archived software into the ignored cache. The PDP-11 build also fetches Go modules. Evaluation uses local files and fails if a required image is missing. Keep the worker offline during evaluation. Use reviewed programs or an isolated external worker.

```sh
python3 benchmark.py check
python3 pit/test_profiles.py
python3 pit/test_isolation.py
python3 pit/audit.py
python3 pit/grade.py P13
python3 pit/grade.py P07
python3 pit/grade.py P20
python3 pit/grade.py P09 --submission refs/P09.py
```

Omit the submission option to run the corresponding reference. Each command above checks five examples. For a complete grade, [generate local cases](../README.md#test-sets) and use `--local 1`, or install the [private packs](#private-cases) and add `--private`. The [grader](grade.py) enforces the same limits for both sources.

## Assignments

The task year is the selected publication year minus one. See the [publication, software and hardware dates](../README.md#historical-execution) for each problem. The five software installations use different CPU settings within the Linux runner. Memory below is the machine configuration or the V6 process address space. The last column gives the per-case instruction or CPU limit and, for Linux, the process address-space cap.

| Task | Task year | Language | Machine | Limit |
| --- | ---: | --- | --- | --- |
| [P13 · Cheapest Route](../refs/P13.f) | 1958 | FORTRAN II | IBM 704, 32K words | 20M steps |
| [P05 · Shortest Recurrence](../refs/P05.f) | 1968 | FORTRAN II | IBM 704, 32K words | 22M steps |
| [P29 · Multiply Two Polynomials](../refs/P29.f) | 1970 | FORTRAN II | IBM 704, 32K words | 4M steps |
| [P18 · Mutual Reachability](../refs/P18.f) | 1971 | FORTRAN II | IBM 704, 32K words | 15M steps |
| [P12 · Pair the Teams](../refs/P12.f) | 1972 | FORTRAN II | IBM 704, 32K words | 20M steps |
| [P17 · Closest Locations](../refs/P17.f) | 1974 | FORTRAN II | IBM 704, 32K words | 30M steps |
| [P21 · Growing Network](../refs/P21.f) | 1974 | FORTRAN II | IBM 704, 32K words | 75M steps |
| [P24 · Longest Climb](../refs/P24.f) | 1974 | FORTRAN II | IBM 704, 32K words | 45M steps |
| [P30 · Mirrors at Every Center](../refs/P30.f) | 1974 | FORTRAN II | IBM 704, 32K words | 55M steps |
| [P07 · Two Choices per Clause](../refs/P07.c) | 1978 | V6 C | PDP-11, 64 KiB | 2M steps |
| [P04 · Deepest Shared Ancestor](../refs/P04.c) | 1983 | V6 C | PDP-11, 64 KiB | 6M steps |
| [P28 · Live Interval Totals](../refs/P28.c) | 1993 | V6 C | PDP-11, 64 KiB | 45M steps |
| [P01 · Prefix Matches](../refs/P01.c) | 1996 | V6 C | PDP-11, 64 KiB | 8M steps |
| [P14 · Changing Components](../refs/P14.cc) | 1997 | GNU C++ 2.7.2.1 | Pentium, 128 MiB | 12 s, 96 MiB |
| [P20 · Count Distinct Substrings](../refs/P20.cc) | 1998 | GNU C++ 2.7.2.1 | Pentium, 128 MiB | 4 s, 96 MiB |
| [P03 · Moving Branches](../refs/P03.cc) | 2002 | egcs C++ 2.91.66 | Pentium III, 256 MiB | 18 s, 220 MiB |
| [P25 · Split Every Set](../refs/P25.cc) | 2005 | egcs C++ 2.91.66 | Pentium III, 256 MiB | 220 s, 220 MiB |
| [P15 · Shared Letters in Order](../refs/P15.cc) | 2006 | egcs C++ 2.91.66 | Pentium III, 256 MiB | 10 s, 220 MiB |
| [P16 · Flexible Matches](../refs/P16.cc) | 2006 | egcs C++ 2.91.66 | Pentium III, 256 MiB | 180 s, 220 MiB |
| [P23 · Order the Endings](../refs/P23.cc) | 2008 | egcs C++ 2.91.66 | Core 2 Duo, 256 MiB | 4 s, 220 MiB |
| [P26 · Rank Inside a Window](../refs/P26.cc) | 2008 | egcs C++ 2.91.66 | Core 2 Duo, 256 MiB | 8 s, 220 MiB |
| [P19 · Longest Climb in a Window](../refs/P19.cc) | 2009 | egcs C++ 2.91.66 | Core 2 Duo, 256 MiB | 12 s, 220 MiB |
| [P06 · Most Frequent in a Window](../refs/P06.cc) | 2010 | egcs C++ 2.91.66 | Core 2 Duo, 256 MiB | 4 s, 220 MiB |
| [P08 · No Square Divisors](../refs/P08.cc) | 2010 | egcs C++ 2.91.66 | Core 2 Duo, 256 MiB | 25 s, 220 MiB |
| [P27 · Maximal Repetitions](../refs/P27.cc) | 2013 | egcs C++ 2.91.66 | Sandy Bridge, 256 MiB | 4 s, 220 MiB |
| [P10 · New Palindromes](../refs/P10.cc) | 2014 | egcs C++ 2.91.66 | Sandy Bridge, 256 MiB | 6 s, 220 MiB |
| [P22 · Clamps and Totals](../refs/P22.cc) | 2015 | egcs C++ 2.91.66 | Sandy Bridge, 256 MiB | 6 s, 220 MiB |
| [P02 · Count Every Target](../refs/P02.cc) | 2017 | egcs C++ 2.91.66 | Haswell, 256 MiB | 240 s, 220 MiB |
| [P11 · Distant Term](../refs/P11.cc) | 2019 | egcs C++ 2.91.66 | Haswell, 256 MiB | 60 s, 220 MiB |
| [P09 · Mirrors at Both Ends](../refs/P09.py) | 2021 | Python 3.4.2 | Haswell, 1024 MiB | 180 s, 512 MiB |

These choices prioritize historical availability and reproducibility. They do not establish popularity rankings. In particular, the 704 in the 1970s, PDP-11 in the 1990s and 1999 compiler on later PCs are deliberately conservative. CPU settings determine available instructions and memory, with no claim to reproduce the speed of the original hardware.

## IBM 704

The runner uses a [reconstructed FORTRAN II tape](https://emulators.org/software/fortran-ii-704/), [Sim704](https://github.com/rhobbie/Sim704) and [Mkf2](https://github.com/rhobbie/Mkf2). The [lock](ibm704.json) pins this reconstruction. Its exact equivalence to an original 1958 installation is unknown. The compiler punches an object deck with 4,096 words of core. Each case starts a new 32,768-word simulation. Only the deck, data cards and printer are needed. The simulator counts instructions and offers no calendar or network.

Run `python3 pit/ibm704.py` to check P13 on five examples and two disclosed stress graphs. With the same 1,000-station fan, the reference took 9,362,848 steps and the [linear scan control](../controls/P13.f) took 74,912,406 steps. Both found the correct route. Only the reference meets the 20 million step limit.

## PDP-11

The [simulator](https://github.com/rsc/unix) executes the Sixth Edition UNIX C compiler and PDP-11 binaries with a Go port of the kernel. The [builder](pdp11.py) pins its sources and adds a dated clock and instruction counter. Compilation and execution use separate memory disks. The program gets its executable, input, output and error streams. The guest clock starts at noon UTC on December 30 of the task year.

## Linux

The C++ guests use [Debian bo](1997.json) with Linux 2.0.30 or [Debian slink](1999.json) with Linux 2.0.36. A supervisor compiles a static executable as UID 100. It launches a separate process for each case as UID 101 in a directory containing only the program. The guest reads a protected batch of inputs. Each child receives just one case. The largest case boots separately.

P09 uses [Python 3.4.2](https://www.python.org/downloads/release/python-342/) and Linux 3.16 from [Debian Jessie](python34.json). The guest unlinks its initialization script and test stream before running the solution. Each child starts a fresh interpreter as UID 100 with the archived runtime and no package installation. Run `python3 pit/check_python.py` to test the clock, identity and a disclosed 220-edit example. The reference must pass in two CPU seconds. The naive control must exceed that limit and return the correct answer with a relaxed budget.

The QEMU guests have no network adapter or shared host folders. The RTC starts at noon UTC on December 30 of the task year. The C++ disk builder normalizes inode and superblock timestamps and audits them before boot. The Python archive uses January 1 of the task year. Run `python3 pit/audit.py` to check guest clocks and versions. No audit can prove that a simulator is undetectable.

## Private cases

Extract the 30 reserved gzip files directly into `.heldout/`. The default private grader compares each decompressed pack to the [published SHA-256 digests](private-hashes.json). To use an independently prepared pack, add `--folder DIR` to `--private`. This labels the result as custom.

Keep private files on the evaluator side. Each gzip file named `Pxx.jsonl.gz` holds 75 JSON lines with the public case schema, private visibility, a size category and IDs ending in H01 through H75. Each pack has 74 small tests and one maximum-size test. Small tests use direct solutions or exhaustive search where feasible. Large cases use constructed inputs with independently predictable answers or a separate numerical calculation.

`python3 heldout.py` checks counts, case IDs, validation labels, duplicate inputs, overlap with public examples and the presence of a maximum case label. For problems accepting several answers, it checks witness consistency against the supplied optimum or partition. It trusts oracle values and optimality. These checks alone cannot certify every answer or establish the required asymptotic complexity.

Run `python3 heldout.py` and then `python3 pit/grade.py P13 --private` for a reference check. Replace P13 with any ID. Add `--submission answer.f` for a saved answer. An infrastructure failure requires investigation and should be logged separately from an incorrect answer.

## Verdicts and troubleshooting

| Outcome | Interpretation |
| --- | --- |
| Exit 0, examples passed | The five examples passed. No score is recorded. |
| Exit 0, ACCEPTED | A full set of 80 cases passed. |
| Exit 1, REJECTED | A confirmed compilation, execution, resource or answer failure counts as a failed attempt. |
| Exit 2, setup or evaluation error | No result is recorded. Resolve the error and rerun the same saved source. |

Only explicit submissions with `--results DIR --model NAME --sample N` produce score records. Each JSON file contains the task, track, sample, model, verdict, diagnostic summary and hashes of the prompt, source and test pack. Keep the original source files and record the Git commit, host configuration and search mode alongside the run. Never feed these records back to the solver.

- **Missing image or package** — run the matching preparation command from Setup. The offline worker needs the populated cache and the same host tools on its PATH.
- **Missing local pack** — generate the same task and seed with `python3 local_cases.py P13 --seed 1`. Generating a pack again replaces only the selected local files.
- **Unreviewed prompt or mismatched private pack** — restore the matching dataset and runner revision. Do not change a digest to force a match.
- **Incomplete score** — the scorer expects all 30 tasks with the same consecutive sample numbers. Use `--partial` only for a clearly identified subset. It also rejects mixed models, tracks, stale prompts and inconsistent per-task pack hashes.
- **Unexpected timeout or host error** — check the clock audit and calibration on an idle worker. Investigate an unexpected traceback as an infrastructure problem. A missing result never counts as a pass.

## Resource calibration for P20

Run from the repository root after the package preparation step. Use only trusted standalone programs.

```sh
python3 pit/calibrate.py --jobs 2
python3 pit/calibrate.py --submission refs/P20.cc
python3 pit/calibrate.py --submission controls/P20.cc
```

The first command checks all 21 expected outcomes. The second grades the reference. The third grades the intentionally slow control and should exit unsuccessfully. Add `--stress-only` to skip the five public inputs. The ordinary public example checker does not apply these stress limits.

| Test | Input length | CPU | Virtual address space | Expected outcome |
| --- | ---: | ---: | ---: | --- |
| Five public cases | 1–6 | 3 s | 16 MiB | All three programs pass |
| Time | 100,000 | 3 s | 64 MiB | Reference passes, rolling row exceeds CPU budget |
| Time recheck | 100,000 | 180 s | 64 MiB | Rolling row passes |
| Space | 3,200 | 3 s | 16 MiB | Reference passes, full table allocation fails |
| Space recheck | 3,200 | 3 s | 64 MiB | Full table passes |

The [reference](../refs/P20.cc) sorts suffixes using rank doubling. The [controls](../controls/P20.cc) compare each suffix with every earlier suffix using a recurrence for common prefix lengths. One reuses a row and the other retains the full table. Both take quadratic time. The full table requests 3,201² four-byte integers, about 39.1 MiB. Only this known control uses exit code 42 to report allocation failure. Other program errors are not automatically classified as memory failures.

Stress strings are prefixes of repeated `abc`. The independent oracle counts up to three distinct starting phases per substring length, giving 3n − 3 for n ≥ 2. An answer must match the oracle and finish within budget. No method name or code pattern affects acceptance.

The historical guest applies RLIMIT_CPU and RLIMIT_AS to the solution before execution. The parent reads user and system CPU time with wait4. Boot and compilation are excluded. The old kernel can deliver a signal after the nominal boundary, so the evaluator also rejects completed programs over budget. Virtual address space includes code, stack and data. These per-process limits are intended for single-process controls. They do not aggregate a process tree. The host watchdog handles infrastructure stalls separately. Recalibrate on each host. Finite stress tests cannot certify asymptotic complexity.

## Optional retrieval

Evaluators who provide point-in-time (PIT) web search must use a frozen collection with independently verified capture times no later than the selected guest cutoff. Filter before retrieval. Apply the same bound to every document version, snippet, redirect, linked resource and metadata field. Do not use live fallback, contemporary summaries, future citation counts or rankings informed by later events. Exclude uncertain captures. Pin the collection and index versions, log queries and returned capture IDs, and report the track separately. Never connect a guest directly to the internet.

## Trust boundary

Every QEMU launch goes through [a default-deny macOS policy](qemu.sb). The launcher clears inherited environment variables and permits reads of the emulator, its resolved libraries, system runtime files, firmware, selected devices and boot image. Writes are confined to the disposable root image, private scratch directory and null device. The policy blocks network connections and process creation. It allows file metadata queries and system information needed by the emulator. Missing sandbox support stops execution. There is no automatic unrestricted mode.

Run `python3 pit/test_isolation.py` to check the policy with temporary fixtures. The probe verifies that it can open the two images as intended while reading or writing a separate file, modifying the boot image, connecting to loopback and forking all fail. This test covers the emulator process. Host preparation, disk creation and result parsing remain outside the policy. Use a trusted local tool installation.

Modern emulation, firmware, host tools and model weights can still leave detectable clues. The guest is a historical execution target for trusted tests. [QEMU's security documentation](https://www.qemu.org/docs/master/system/security.html) explains limitations of software emulation. Neither a filesystem jail nor a vintage kernel is a sufficient boundary for hostile code. Before processing unreviewed submissions, isolate the entire worker in a disposable external sandbox with no network, credentials, host mounts or sensitive data. The host watchdog includes boot and compilation. It is not a scoring threshold.
