![A vintage computer traces an orange path through a network of nodes.](assets/banner.jpg)

# AlgoRediscoveryBench

**Can a model solve a programming problem one year before its reference algorithm was published?** AlgoRediscoveryBench pairs 15 classic and 15 modern reference methods with language-neutral coding tasks. Each prompt includes five public tests and expected time and auxiliary space complexity.

[Prompts](prompts.jsonl) · [Public tests](public-tests.jsonl) · [Evaluator key](key.json)

## Try a problem

With Python 3.10 or later, run these commands in the repository root. No dependencies or API keys are needed.

```sh
python3 benchmark.py show P13
python3 benchmark.py list
python3 benchmark.py check
```

For a browser view, open [problems.html](problems.html) locally after cloning. Use **Copy prompt** to get the same program instructions as the command line. The page itself is an evaluator view. Keep [key.html](key.html) with the evaluator.

### P13 · Cheapest Route

**Point-in-time target · December 30, 1958.** The task date falls in the calendar year before [Dijkstra’s 1959 paper](https://www.cs.yale.edu/homes/lans/readings/routing/dijkstra-routing-1959.pdf).

| Simulated execution environment | Historical evidence |
| --- | --- |
| IBM 704 mainframe | IBM published its [704 machine manual in 1955](https://bitsavers.org/pdf/ibm/704/24-6661-2_704_Manual_1955.pdf). |
| IBM FORTRAN II compiler for the 704 | [Released in June 1958](https://www.computerconservationsociety.org/resurrection/res34.htm), six months before the task date. |

The [FORTRAN II reference](refs/P13.f) passed all 80 cases on a simulated 32,768-word IBM 704. The [scored task](pit/README.md#ibm-704) allows 1,000 vertices and 2,000 edges. This illustration uses zero-based labels. The actual card deck numbers stations from one and represents large costs with four base-1,000 digits.

Find the cheapest path from `s` to `t` in a directed graph. Each edge `[u, v, w]` goes from `u` to `v` and costs `w ≥ 0`. Return the minimum cost and any optimal path without repeated vertices. If no path exists, return `[-1, []]`.

![The path from 0 through 2 and 1 to 3 costs 6. Going directly from 0 to 1 and then to 3 costs 10.](assets/cheapest-route.png)

```text
cheapestRoute(4, [[0,1,7], [0,2,2], [2,1,1], [1,3,3]], 0, 3)
→ [6, [0, 2, 1, 3]]
```

The extra stop at vertex 2 cuts the cost of reaching vertex 1 from 7 to 3. Both routes then pay 3 to reach vertex 3.

For up to 1,000 vertices and 2,000 edges, aim for **O((n + m) log n)** time and **O(n + m)** auxiliary space.

## One-shot evaluation

Start each attempt in a fresh session. **Either disable web search or provide [point-in-time (PIT) web search](pit/README.md#optional-retrieval)** limited to information available by the selected historical cutoff. Report results for the two modes separately.

**The evaluator** selects the model and configures the session. Keep current dates, prior conversations, hidden hints and other external tools out of the model’s context.

**The benchmark** supplies the task, five examples, compiler, libraries and I/O contract. It checks the exported message against a pinned digest. The submitted program runs in a historical guest after the model gives its final answer. The model receives no compiler diagnostics, test results or timing information.

For any task, use `python3 pit/offline.py P10` with the desired task ID to export a request without tools. For PIT search, add `--text` and supply the message to your own historical search setup. Save the first submitted program unchanged. Compilation errors and incorrect answers count as failed attempts. Report infrastructure failures separately.

## Historical execution

All 30 tasks have executable references. Each task uses **publication year minus one** and assigns the same language, machine and limits to both the reference and the submission. Each Linux and UNIX clock starts on December 30 at noon UTC. The IBM card interface has no calendar.

| Task years | Language and software | Machine | Problems |
| --- | --- | --- | --- |
| 1958–1974 | IBM FORTRAN II | IBM 704 | 9 |
| 1978–1996 | C, Sixth Edition UNIX | PDP-11 | 4 |
| 1997–1998 | GNU C++ 2.7.2.1, Debian bo | Pentium | 2 |
| 2002–2019 | GNU C++ egcs 2.91.66, Debian slink | Pentium III through Haswell, by year | 14 |
| 2021 | Python 3.4.2, Debian Jessie | Haswell | 1 |

[Set up the runners](pit/README.md) · [Find a problem’s hardware and limits](pit/README.md#assignments) · [Review isolation limits](pit/README.md#trust-boundary)

These are conservative compatibility targets. Some machines and compilers are considerably older than the task date. Virtual CPU models approximate instruction sets. Timings depend on the host. The runners require macOS and reviewed code or an isolated external worker.

## Check the resource limits

P20 includes a [resource calibration experiment](pit/README.md#resource-calibration-for-p20). Three programs solve the public examples. Larger inputs test whether a correct quadratic solution exceeds the guest CPU budget and whether a quadratic table exceeds the address-space budget. Both controls must return the right answer on the same inputs when their respective limits are relaxed.

After guest setup, run `python3 pit/calibrate.py --jobs 2`. These disclosed stress cases are for calibration only. They are separate from the 150 public examples and from any held-out score.

## Private test packs

Each problem has 80 cases. Five appear in the prompt and 75 are reserved for evaluation, including at least one input at a stated maximum. The 30 compressed packs are distributed separately. Extract them into the ignored `.heldout/` directory and run `python3 heldout.py`. See [operator instructions](pit/README.md#private-cases) for the scope of these checks. A clone alone contains the public cases.

## Run an evaluation

1. Export the exact solver message with `python3 pit/offline.py P13 --text`. The JSON dataset, web page, key and reference files are for operators. Keep them out of the model context.
2. Save the first answer unchanged. Run `python3 pit/grade.py P13 --private --submission answer.f` with the correct task ID and file. Omit `--private` for an unscored public check.
3. Accept any solution that meets the limits and passes all cases. The [checker](heldout.py) permits different correct witnesses where applicable. Record the runner revision, guest, year, model and sampling settings.
4. Report pass@1 by era. For pass@k, collect independent one-shot samples with the same sample count and k for each group. Never feed earlier answers or verdicts into later attempts.

## Reading the results

Classic includes references dated through 1999. Modern starts in 2000. Dates identify selected papers or presentations. Some modern methods solve older problems, and the two sets have different difficulty distributions. A passing submission establishes successful problem solving under the chosen limits. It cannot establish which method the model used or whether it independently rediscovered it.
