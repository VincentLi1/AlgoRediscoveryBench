# AlgoRediscoveryBench

**Can a model with a 1999 knowledge cutoff solve programming problems associated with later algorithms?** AlgoRediscoveryBench pairs 15 classic and 15 modern reference methods with language-neutral coding tasks. Each prompt includes three public tests and expected time and auxiliary space complexity.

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

## Run an evaluation

1. Send only the `prompt` field from [prompts.jsonl](prompts.jsonl). Keep language, sampling settings and generation budget fixed across tasks.
2. Use the three examples for feedback. The `arguments` array holds positional arguments in order. Read `public_tests` for all three cases. Top-level `arguments` and `output` mirror the first example.
3. Score independent attempts on separate tests with fixed time and memory limits. Accept any valid approach. For tasks with multiple valid outputs, check the requested property. The `validation` field in [public-tests.jsonl](public-tests.jsonl) names the rule.
4. Report pass@k by era, with the same sample count and k for each group. Keep runs with public-test feedback separate from one-shot runs.

**Current scope.** This repository contains the problems, public examples, reference metadata and a dataset consistency check. It does not execute submissions. The evaluator key links to pinned [Library Checker](https://github.com/yosupo06/library-checker-problems) files. Local grading still requires function adapters, isolated execution and calibrated resource limits. Public examples should be excluded from held-out scoring.

## Reading the results

Classic includes references dated through 1999. Modern starts in 2000. Dates identify selected papers or presentations. Some modern methods solve older problems, and the two sets have different difficulty distributions. A passing submission establishes successful problem solving under the chosen limits. It cannot establish which method the model used or whether it independently rediscovered it.

The motivating model is [General Reasoning’s Relic-Y2K](https://www.gr.inc/releases/relic). The prompts work with other models as well.
