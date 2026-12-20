# Historical execution

This is a **public-case prototype for trusted source code**. It runs C++ inside a disposable 32-bit Linux virtual machine. Keep model-generated code out of this runner until an external sandbox, resource accounting and a hardened result channel are in place.

## Try the reference programs

The current VM launcher requires macOS with sandbox-exec and Xcode Command Line Tools. Dataset checks and prompt export remain portable. The host needs Python 3.9+, curl, ar, tar, QEMU with the i386 system emulator and e2fsprogs with mke2fs and debugfs on PATH. On macOS with Homebrew, the e2fsprogs commands are in `$(brew --prefix e2fsprogs)/sbin`. Use a case-sensitive filesystem when available. Run from the repository root.

```sh
python3 pit/run.py --prepare
python3 pit/test_isolation.py
python3 pit/test_profiles.py
python3 pit/audit.py
python3 pit/public.py P10
python3 pit/public.py P14
python3 pit/public.py P20
python3 pit/public.py P14 --submission refs/P14.cc
```

Only the explicit `--prepare` step downloads the locked Debian packages into `.pit-cache/`. Prepare the cache before evaluation. Disconnect the worker from the network for evaluation. Every run checks local hashes and fails on a missing or mismatched package. One guest boots for each program and input. The last command checks both sides of the comparison using a known-good source.

| Reference | Standard input | Standard output |
| --- | --- | --- |
| P10 | One lowercase string | One distinct count per prefix |
| P14 | n q, then n weights, then one numeric operation per line | One sum per type 3 query |
| P20 | One lowercase string | Number of distinct nonempty substrings |

Write standalone programs with a main function. Separate integer outputs with whitespace. For other tasks the function prompts remain dataset records. No automatic translation from modern programming languages is allowed.

## IBM 704 demonstration

P13 has a separate, bounded runner. It compiles the [reference](../refs/P13.f) or a reviewed submission using a [reconstructed IBM FORTRAN II system tape](https://emulators.org/software/fortran-ii-704/) on [Sim704](https://github.com/rhobbie/Sim704). The [Mkf2 tools and configurations](https://github.com/rhobbie/Mkf2/tree/aeda058a63e24feef7b726b58cca226481c29d8c) handle the card decks. The [lock file](ibm704.json) pins the exact bytes tested. The tape is a reconstruction. Its hash identifies this copy and cannot establish that every byte matches a 1958 installation.

Run on macOS with sandbox-exec, Python 3.9+, curl and Mono on PATH. Tested with Mono 6.14.1. No Linux guest or QEMU setup is required.

```sh
python3 pit/ibm704.py --prepare
python3 pit/ibm704.py
python3 pit/ibm704.py --submission refs/P13.f
```

Only preparation downloads the compiler tape, simulator, tools and configurations. Offline runs recheck all seven hashes. The compiler boots from tape with 4,096 words of core memory and punches an object deck. Each test starts a fresh 32,768-word simulation from that deck with the input cards appended. The host reads the simulated line printer and checks the path and cost against the oracle. The [macOS sandbox](ibm704.sb) confines each Mono process to its temporary working files and read access to runtime dependencies. Use reviewed programs only.

December 30, 1958 is the information cutoff. The simulated card interface supplies no calendar, host directories, search or network. There is no Linux-style wall clock to set. The modern simulator and Mono are operator tools. No model sees compiler listings, host logs or case verdicts.

**Card format.** Use fixed-form ASCII source in columns 1–72. The first data card contains n, m, source and target in four five-column integer fields. Each of the next m cards contains the two endpoints and four base-1,000 digits of the weight in six five-column fields. All card vertices are one-based and digits run most significant first. Print four cost digits followed by the path vertices, or a single −1 if unreachable. The adapter converts back to zero-based labels. Four digits cover the largest possible simple path cost in this demonstration.

**Coverage.** The default run checks the five public examples, a long chain and a graph with many pending routes. Both larger cases use 1,000 vertices and 2,000 edges. With the private pack installed, add `--private-small` for 74 additional cases. Inputs above those bounds are rejected. The full 500,000-vertex case exceeds this in-memory design. These checks measure correctness only and never count toward pass@k.

## Private cases

Keep private files on the evaluator side. Each gzip file named `Pxx.jsonl.gz` holds 75 JSON lines with the public case schema, private visibility, a size category and IDs ending in H01 through H75. Each pack has 74 small tests and one maximum-size test. Small tests use direct solutions or exhaustive search where feasible. Large cases use constructed inputs with independently predictable answers or a separate numerical calculation.

`python3 heldout.py` checks counts, case IDs, validation labels, duplicate inputs, overlap with public examples and the presence of a maximum case label. For problems accepting several answers, it checks witness consistency against the supplied optimum or partition. It trusts oracle values and optimality. These checks alone cannot certify every answer or establish the required asymptotic complexity.

For P10, P14 and P20, run the historical reference or specify a reviewed source with `--submission`. The following example checks the largest P20 input. Remove `--maximum-only` to run the whole pack. Each case boots a new guest. Calibrate and record the same limits for both programs before scoring.

```sh
python3 pit/private.py P20 --maximum-only --cpu-seconds 5 --memory-mib 64
```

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

## Environment selection

The task year is **publication year minus one** for every model. The guest clock, filesystem timestamp limits and optional search use that year. The newest verified software release available by then supplies the kernel and toolchain. An older release never moves the clock back. If no release qualifies, the run stops before compilation. The year tags refer to selected publications, not necessarily the first solutions of these problems. P20 uses a 1999 suffix-sorting reference and also admits older solutions. Do not use that date as evidence that counting distinct substrings was new in 1999.

| Guest | Compiler | Guest libraries | Kernel |
| --- | --- | --- | --- |
| [Debian bo](1997.json) | GNU C++ 2.7.2.1 | libc 5.4.33, libg++ 2.7.2.1 | Linux 2.0.30 |
| [Debian slink](1999.json) | GNU C++ egcs 2.91.66 | libc 2.0.7, libstdc++ 2.9 | Linux 2.0.36 |

The lock files contain archived package URLs and SHA-256 digests. The historical userspace, kernel, assembler and linker come from those packages. Each VM gets one source, one input, an initialization script and the guest files. There is no guest NIC, shared host directory, package feed, evaluator key, expected output or other solution. Both programs use the same static linking flags, CPU model, 256 MiB VM configuration and clock setting. Only the operator sees the guest serial log. Host Python prepares disk images and compares answers outside the VM.

## What the solver can observe

1. **Inference.** Start a fresh session for each attempt. Either disable web search or provide [PIT web search](#optional-retrieval) through the evaluator. Search is limited to the task’s initial guest time. Keep the host clock, files, shell, prior conversations and other tools out of the session. Use `python3 pit/offline.py P14` for a request without tools or add `--text` to use the same prompt with PIT search. Save the first submitted program verbatim. No retries or repairs are allowed.
2. **Compilation.** The supervisor builds inside the guest. It drops supplementary groups and switches to UID 100 before compiling the submitted file. Compiler output is discarded. The submission is statically linked against the archived libraries. There is no host compiler fallback.
3. **Execution.** The supervisor puts the binary in a fresh, root-owned directory, changes the filesystem root to that directory and runs as UID 101. Only the executable, standard streams and two environment variables (`LANG=C`, `TZ=GMT0`) are available through the ordinary file and environment interfaces. Standard input contains one test. The parent reads the output file after exit and frames it with a byte count. No network adapter or shared host folder is configured.
4. **Scoring.** Compare answers outside the VM. Never send guest output, compiler diagnostics, host exceptions, timestamps, timings, filenames or test-by-test verdicts to a model in the default one-shot protocol. Public-case output is for the operator only.

## Clock and filesystem checks

The virtual RTC starts at noon UTC on December 30 of the selected year and advances with the VM clock. The supervisor verifies the guest calendar date before compiling. After the final host filesystem write, `image.py` caps inode access, change, modification and deletion timestamps at December 29 UTC. It normalizes primary and backup superblock timestamps, strips host ownership and removes setuid and setgid bits. A second read-only pass rejects unexpected metadata or unsupported disk layouts.

Run `python3 pit/audit.py` before a batch and after changing host tools. In each guest it checks UNIX time using two APIs, compiler date and version, kernel release and build year, visible file timestamps, process identity, environment, descriptors and directory contents. Retain the audit log outside the model context. These observations are a regression check, not proof of an undetectable simulation.

## Optional retrieval

Evaluators who provide point-in-time (PIT) web search must use a frozen collection with independently verified capture times no later than the selected guest cutoff. Filter before retrieval. Apply the same bound to every document version, snippet, redirect, linked resource and metadata field. Do not use live fallback, contemporary summaries, future citation counts or rankings informed by later events. Exclude uncertain captures. Pin the collection and index versions, log queries and returned capture IDs, and report the track separately. Never connect a guest directly to the internet.

## Trust boundary

Every QEMU launch goes through [a default-deny macOS policy](qemu.sb). The launcher clears inherited environment variables and permits reads of the emulator, its resolved libraries, system runtime files, firmware, selected devices and boot image. Writes are confined to the disposable root image, private scratch directory and null device. The policy blocks network connections and process creation. It allows file metadata queries and system information needed by the emulator. Missing sandbox support stops execution. There is no automatic unrestricted mode.

Run `python3 pit/test_isolation.py` to check the policy with temporary fixtures. The probe verifies that it can open the two images as intended while reading or writing a separate file, modifying the boot image, connecting to loopback and forking all fail. This test covers the emulator process. Host preparation, disk creation and result parsing remain outside the policy. Use a trusted local tool installation.

Modern emulation, firmware, host tools and model weights can still leave detectable clues. The guest is a historical execution target for trusted tests. [QEMU's security documentation](https://www.qemu.org/docs/master/system/security.html) explains limitations of software emulation. Neither a filesystem jail nor a vintage kernel is a sufficient boundary for hostile code. Before processing unreviewed submissions, isolate the entire worker in a disposable external sandbox with no network, credentials, host mounts or sensitive data. The 60-second host watchdog includes boot and compilation. It is not a scoring threshold.

## Coverage by task

| Tasks | Runtime status |
| --- | --- |
| P14 | 1997 clock and toolchain, reference and public checks |
| P20 | 1998 clock, 1997 toolchain, reference and public checks |
| P10 | 2014 clock, 1999 toolchain, reference and public checks |
| Other 14 modern tasks | 1999 toolchain with task-specific clocks, pending adapters and reference programs |
| P13 (1959) | [1958 target](../README.md#p13--cheapest-route) · [IBM 704 demonstration](#ibm-704-demonstration) with FORTRAN II, bounded checks only |
| P05, P29, P18, P12, P17, P21, P24, P30, P07 (1969–79) | FORTRAN IV candidate, no verified guest |
| P04 (1984) | Period C or FORTRAN 77 candidate, no verified guest |
| P28, P01 (1994–97) | Earlier GNU C or C++ release needed |

These are proposed language families for the unsupported problems. They are not executable profiles. No public test count is a substitute for testing the full input sizes on the selected runtime.

Run `python3 pit/test_profiles.py` to check that the selector uses the year before publication and excludes later software, an invalid archive fails before extraction and the public adapters encode the required input formats.

## Remaining coverage

For scientific tasks from the late 1950s and 1960s, start toolchain research with [FORTRAN](https://www.ibm.com/history/fortran). For the 1970s and 1980s consider period FORTRAN and C implementations. A language name or modern compiler compatibility flag does not establish historical availability. Require an archived release, libraries, an executable reference and a feasible memory profile before enabling a task. No verified cross-era popularity ranking is assumed. The 1997 and 1999 profiles use available GNU C++ toolchains for these algorithm tasks.

The host may generate and check test data independently. Never expose later headers, generators, checker diagnostics, reference code, algorithm names or solution URLs to the solver. Record the guest lock hash, runner revision, task revision, language, task year, model identifier and test hashes with results. Report unsupported tasks separately. Do not mix demonstration runs with held-out pass@k.
