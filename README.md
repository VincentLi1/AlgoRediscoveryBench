# AlgoRediscoveryBench

**Can a model with a 1999 knowledge cutoff solve programming problems associated with later algorithms?** AlgoRediscoveryBench pairs 15 classic and 15 modern reference methods with language-neutral coding tasks. Each prompt includes five public tests and expected time and auxiliary space complexity.

[Prompts](prompts.jsonl) · [Public tests](public-tests.jsonl) · [Evaluator key](key.json)

## Try a problem

With Python 3.9 or later, run these commands in the repository root. No dependencies or API keys are needed.

```sh
python3 benchmark.py show P10
python3 benchmark.py list
python3 benchmark.py check
```

For a browser view, open [problems.html](problems.html) locally after cloning. Use **Copy prompt** to send one task to a model. Keep [key.html](key.html) with the evaluator.

### P10 · New Palindromes

After each character arrives, count the distinct nonempty palindromic substrings seen so far. The target is linear time and linear auxiliary space for up to one million lowercase letters.

| Input string | Output |
| --- | --- |
| `abcaa` | `[1,2,3,3,4]` |
| `aaaa` | `[1,2,3,4]` |
| `abcaabc` | `[1,2,3,3,4,4,4]` |
| `z` | `[1]` |
| `abba` | `[1,2,3,4]` |

## One-shot evaluation

Use a fresh, tool-free inference session for each attempt. Disable live web search, date injection, browsing, memory, connectors and provider-side retrieval. Keep the model separate from the operator's host. Submit the answer once, with no access to guest logs, outputs or timing. The benchmark runs the submitted code in a historical guest. It does not run the model itself.

For the three tasks with working public adapters, export a request template with `python3 pit/offline.py P10`. It requests one completion with the assigned compiler, flags, libraries and I/O format. Tool selection is disabled. Save the first response unchanged before running any tests. Compilation errors and incorrect answers count as failed attempts. Exclude infrastructure failures and report them separately. Use `--text` to export only the message body.

**The benchmark** supplies the reviewed task, five examples, fixed compiler and libraries, guest clock, filesystem and I/O contract. It checks the exported message against a pinned digest. Compilation and testing happen after submission. No results flow back to the model.

**The evaluator** chooses a model appropriate to the cutoff, starts each attempt with clean context, and keeps later information, hidden hints and tools out of the inference session. The benchmark trusts the evaluator to configure that session fairly.

Report any evaluator-supplied historical search separately under the [optional retrieval protocol](pit/README.md#optional-retrieval). The default benchmark provides no search service.

## Historical execution

The submission and its reference must compile and run in separate, clean copies of the **same historical environment**. The Python CLI is an operator tool. It never interprets a submission. The default ceiling is the earlier of the model cutoff and the end of the year before the dated method. No compatible guest means no score.

[Environment details and commands](pit/README.md) · [1997 package lock](pit/1997.json) · [1999 package lock](pit/1999.json)

| ID | Replacement task | Dated reference | Public cases |
| --- | --- | --- | --- |
| P14 | Changing Components | [Dynamic connectivity, 1998](https://researchprofiles.ku.dk/en/publications/poly-logarithmic-deterministic-fully-dynamic-algorithms-for-conne/) | 5 |
| P20 | Count Distinct Substrings | [Faster Suffix Sorting, 1999](https://avadeaux.net/larsson.dogma.net/ssrev-tr.pdf) | 5 |

These IDs replaced two pre-FORTRAN problems. Keep the dataset commit with results to distinguish versions. The earliest remaining reference is 1959.

## Check the resource limits

P20 includes a [resource calibration experiment](pit/README.md#resource-calibration-for-p20). Three programs solve the public examples. Larger inputs test whether a correct quadratic solution exceeds the guest CPU budget and whether a quadratic table exceeds the address-space budget. Both controls must return the right answer on the same inputs when their respective limits are relaxed.

After guest setup, run `python3 pit/calibrate.py --jobs 2`. These disclosed stress cases are for calibration only. They are separate from the 150 public examples and from any held-out score.

## Private test packs

Each problem has 80 cases. Five appear in the prompt and 75 are reserved for evaluation, including at least one input at a stated maximum. The 30 compressed packs are distributed separately. Extract them into the ignored `.heldout/` directory and run `python3 heldout.py`. See [operator instructions](pit/README.md#private-cases) for the scope of these checks. A clone alone contains the public cases.

## Run an evaluation

1. Send the `prompt` field from [prompts.jsonl](prompts.jsonl) and the assigned language and input contract. Keep sampling settings and generation budget fixed. Record the compiler, library versions, architecture and model cutoff.
2. Include the five public examples in the initial prompt. The `arguments` array holds positional arguments in order. Read `public_tests` for all five cases. Top-level `arguments` and `output` mirror the first example.
3. Score independent attempts on separate tests with fixed time and memory limits. Accept any valid approach. For tasks with multiple valid outputs, check the requested property. The `validation` field in [public-tests.jsonl](public-tests.jsonl) names the rule.
4. Report pass@1 by era. For pass@k, collect independent one-shot samples in fresh sessions with the same sample count and k for each group. Never feed earlier answers or verdicts into later attempts.

**Current scope.** This repository contains the problems, public examples, reference metadata and a dataset consistency check. The experimental guest runner supports standalone programs and three public-case adapters. It requires the macOS host sandbox and reviewed code. See the [isolation limits](pit/README.md#trust-boundary) before running submissions. The evaluator key links to pinned [Library Checker](https://github.com/yosupo06/library-checker-problems) files. Full grading still needs the remaining adapters, historical references, isolation for untrusted code and calibrated resource limits. Public examples should be excluded from held-out scoring.

## Reading the results

Classic includes references dated through 1999. Modern starts in 2000. Dates identify selected papers or presentations. Some modern methods solve older problems, and the two sets have different difficulty distributions. A passing submission establishes successful problem solving under the chosen limits. It cannot establish which method the model used or whether it independently rediscovered it.
