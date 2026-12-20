![A vintage computer traces an orange path through a network of nodes.](assets/banner.jpg)

# AlgoRediscoveryBench

**Can a model solve a programming problem one year before its reference algorithm was published?** AlgoRediscoveryBench pairs 15 classic and 15 modern reference methods with coding tasks. Each solver prompt specifies a language and five public tests. Expected time and auxiliary space are [shown by default](#complexity-hints).

[Run 80 cases](#run-80-cases) · [Score a model](#score-a-model) · [All 30 environments](#historical-execution) · [Task data](prompts.jsonl) · [Public tests](public-tests.jsonl) · [Evaluator key](key.json)

## Try a problem

With Python 3.10 or later, run these commands in the repository root. No dependencies or API keys are needed.

```sh
python3 benchmark.py show P13
python3 benchmark.py list
python3 benchmark.py check
```

For a browser view, open [problems.html](problems.html) locally after cloning. Use **Copy prompt** to get the same program instructions as the command line. The page itself is an evaluator view. Keep [key.html](key.html) with the evaluator.

## Complexity hints

Leave **Show expected time and auxiliary space** checked in [the problem browser](problems.html) to include the targets. Uncheck it to hide them on the page and in **Copy prompt**. On the command line, use the same flag when exporting and recording an attempt.

```sh
python3 benchmark.py show P13 --hide-complexity
python3 pit/offline.py P13 --text --hide-complexity
```

This removes the target running time and storage requirements, including hints written in prose. The examples, input bounds, historical machine capacity and grading limits stay the same. Input sizes can still suggest which approaches are practical.

## Run 80 cases

A fresh clone can run the **local track** without private files. On macOS with Xcode Command Line Tools, Python 3.10+, Homebrew and `sandbox-exec`, try the IBM 704 example below. Only the first two commands need network access.

```sh
brew install mono
python3 pit/ibm704.py --prepare
python3 local_cases.py P13 --seed 1
python3 pit/grade.py P13 --local 1
```

Expect `P13 80 local-1 ACCEPTED` followed by the peak instruction count. This runs the bundled reference. Add `--submission answer.f` to check your own reviewed program. The [setup guide](pit/README.md#setup) covers the other machines. Use an [isolated worker](pit/README.md#trust-boundary) for untrusted code.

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

All 30 reference programs passed their 80 cases each, for **2,400 successful checks**. Each submission runs with the same language, machine and limits as its reference.

**Task year = publication year − 1.** Click a problem for its reference code or a year for the selected publication or supporting citation. The publication year can refer to a textbook, preprint or later improvement. The last two columns date the compiler or interpreter version and the hardware family. Both must be available by the task year.

| Problem | Published | Task year | Language and release | Hardware and introduction |
| --- | ---: | ---: | --- | --- |
| [P13 · Cheapest Route](refs/P13.f) | [1959](https://www.cs.yale.edu/homes/lans/readings/routing/dijkstra-routing-1959.pdf) | 1958 | FORTRAN II (1958) | IBM 704 (1954) |
| [P05 · Shortest Recurrence](refs/P05.f) | [1969](https://www.isiweb.ee.ethz.ch/archive/massey_pub/pdf/BI411.pdf) | 1968 | FORTRAN II (1958) | IBM 704 (1954) |
| [P29 · Multiply Two Polynomials](refs/P29.f) | [1971](https://doi.org/10.2307/2004932) | 1970 | FORTRAN II (1958) | IBM 704 (1954) |
| [P18 · Mutual Reachability](refs/P18.f) | [1972](https://epubs.siam.org/doi/abs/10.1137/0201010) | 1971 | FORTRAN II (1958) | IBM 704 (1954) |
| [P12 · Pair the Teams](refs/P12.f) | [1973](https://epubs.siam.org/doi/10.1137/0202019) | 1972 | FORTRAN II (1958) | IBM 704 (1954) |
| [P17 · Closest Locations](refs/P17.f) | [1975](https://euro.ecom.cmu.edu/people/faculty/mshamos/1975ClosestPoint.pdf) | 1974 | FORTRAN II (1958) | IBM 704 (1954) |
| [P21 · Growing Network](refs/P21.f) | [1975](https://collaborate.princeton.edu/en/publications/efficiency-of-a-good-but-not-linear-set-union-algorithm/) | 1974 | FORTRAN II (1958) | IBM 704 (1954) |
| [P24 · Longest Climb](refs/P24.f) | [1975](https://www.sciencedirect.com/science/article/pii/0012365X7590103X) | 1974 | FORTRAN II (1958) | IBM 704 (1954) |
| [P30 · Mirrors at Every Center](refs/P30.f) | [1975](https://cir.nii.ac.jp/crid/1360855569592894976) | 1974 | FORTRAN II (1958) | IBM 704 (1954) |
| [P07 · Two Choices per Clause](refs/P07.c) | [1979](https://www.sciencedirect.com/science/article/abs/pii/0020019079900024) | 1978 | C · UNIX V6 cc (1975) | PDP-11 (1970) |
| [P04 · Deepest Shared Ancestor](refs/P04.c) | [1984](https://epubs.siam.org/doi/10.1137/0213024) | 1983 | C · UNIX V6 cc (1975) | PDP-11 (1970) |
| [P28 · Live Interval Totals](refs/P28.c) | [1994](https://onlinelibrary.wiley.com/doi/10.1002/spe.4380240306) | 1993 | C · UNIX V6 cc (1975) | PDP-11 (1970) |
| [P01 · Prefix Matches](refs/P01.c) | [1997](https://www.cambridge.org/core/books/algorithms-on-strings-trees-and-sequences/F0B095049C7E6EF5356F0A26686C20D3) | 1996 | C · UNIX V6 cc (1975) | PDP-11 (1970) |
| [P14 · Changing Components](refs/P14.cc) | [1998](https://researchprofiles.ku.dk/en/publications/poly-logarithmic-deterministic-fully-dynamic-algorithms-for-conne/) | 1997 | C++ · GCC 2.7.2.1 (1996) | Pentium (1993) |
| [P20 · Count Distinct Substrings](refs/P20.cc) | [1999](https://avadeaux.net/larsson.dogma.net/ssrev-tr.pdf) | 1998 | C++ · GCC 2.7.2.1 (1996) | Pentium (1993) |
| [P03 · Moving Branches](refs/P03.cc) | [2003](https://arxiv.org/abs/cs/0310065) | 2002 | C++ · egcs 2.91.66 (1999) | Pentium III (1999) |
| [P25 · Split Every Set](refs/P25.cc) | [2006](https://arxiv.org/abs/cs/0611101) | 2005 | C++ · egcs 2.91.66 (1999) | Pentium III (1999) |
| [P15 · Shared Letters in Order](refs/P15.cc) | [2007](https://arxiv.org/abs/0707.3619) | 2006 | C++ · egcs 2.91.66 (1999) | Pentium III (1999) |
| [P16 · Flexible Matches](refs/P16.cc) | [2007](https://www.sciencedirect.com/science/article/pii/S002001900600250X) | 2006 | C++ · egcs 2.91.66 (1999) | Pentium III (1999) |
| [P23 · Order the Endings](refs/P23.cc) | [2009](https://cin.ufpe.br/~paguso/courses/if767/bib/Nong_2009.pdf) | 2008 | C++ · egcs 2.91.66 (1999) | Core 2 Duo (2006) |
| [P26 · Rank Inside a Window](refs/P26.cc) | [2009](https://arxiv.org/abs/0903.4726) | 2008 | C++ · egcs 2.91.66 (1999) | Core 2 Duo (2006) |
| [P19 · Longest Climb in a Window](refs/P19.cc) | [2010](https://arxiv.org/abs/2404.04795) | 2009 | C++ · egcs 2.91.66 (1999) | Core 2 Duo (2006) |
| [P06 · Most Frequent in a Window](refs/P06.cc) | [2011](https://arxiv.org/abs/1101.4068) | 2010 | C++ · egcs 2.91.66 (1999) | Core 2 Duo (2006) |
| [P08 · No Square Divisors](refs/P08.cc) | [2011](https://arxiv.org/abs/1107.4890) | 2010 | C++ · egcs 2.91.66 (1999) | Core 2 Duo (2006) |
| [P27 · Maximal Repetitions](refs/P27.cc) | [2014](https://arxiv.org/abs/1406.0263) | 2013 | C++ · egcs 2.91.66 (1999) | Sandy Bridge (2011) |
| [P10 · New Palindromes](refs/P10.cc) | [2015](https://arxiv.org/abs/1506.04862) | 2014 | C++ · egcs 2.91.66 (1999) | Sandy Bridge (2011) |
| [P22 · Clamps and Totals](refs/P22.cc) | [2016](https://rusunoi.github.io/books/National-Team-Thesis/2016.pdf#page=113) | 2015 | C++ · egcs 2.91.66 (1999) | Sandy Bridge (2011) |
| [P02 · Count Every Target](refs/P02.cc) | [2018](https://arxiv.org/abs/1807.11597) | 2017 | C++ · egcs 2.91.66 (1999) | Haswell (2013) |
| [P11 · Distant Term](refs/P11.cc) | [2020](https://arxiv.org/abs/2008.08822) | 2019 | C++ · egcs 2.91.66 (1999) | Haswell (2013) |
| [P09 · Mirrors at Both Ends](refs/P09.py) | [2022](https://arxiv.org/abs/2210.02292) | 2021 | Python 3.4.2 (2014) | Haswell (2013) |

The UNIX and Linux clocks start on December 30 of the task year at noon UTC. The IBM 704 reads cards and has no calendar. Hardware dates refer to the original families. The simulators run on modern hosts, and their speed depends on the host. These dates document historical availability. They cannot establish that emulation is undetectable.

<details>
<summary>Sources for release years and guest software</summary>

**Compilers and interpreters**

- The [IBM 704](https://columbia.edu/cu/computinghistory/704.html) dates to 1954. Its [machine manual](https://bitsavers.org/pdf/ibm/704/24-6661-2_704_Manual_1955.pdf) appeared in 1955. [FORTRAN II](https://www.computerconservationsociety.org/resurrection/res34.htm) followed in 1958.
- The [PDP-11 family](https://www.computerhistory.org/revolution/minicomputers/11/366/1946) began in 1970. The C compiler comes from [Sixth Edition UNIX](https://www.tuhs.org/cgi-bin/utree.pl?file=V6), released in 1975.
- The [GCC release history](https://gcc.gnu.org/releases.html) dates 2.7.2.1 to 1996 and egcs 1.1.2 to 1999. The latter [reports version 2.91.66](https://gcc.gnu.org/pipermail/gcc-bugs/1999-March/013669.html). The runners use [Debian bo](pit/1997.json) from 1997 and [Debian slink](pit/1999.json) from 1999, respectively. See the [Debian release history](https://www.debian.org/doc/manuals/project-history/releases.en.html).
- [Python 3.4.2](https://www.python.org/downloads/release/python-342/) appeared in 2014. P09 uses [archived packages](pit/python34.json) from [Debian Jessie](https://www.debian.org/releases/jessie/), first released in 2015.

**Intel processor families**

Intel documents the [Pentium](https://www.intel.com/pressroom/kits/quickrefyr.htm) (1993), [Pentium III](https://www.intel.com/pressroom/archive/releases/1999/dp022699.htm) (1999) and [Core 2 Duo](https://www.intel.com/pressroom/archive/releases/2006/20060727comp.htm) (2006). The [Core i7-2600](https://www.intel.com/content/www/us/en/products/sku/52213/intel-core-i72600-processor-8m-cache-up-to-3-80-ghz/specifications.html) and [Core i7-4770](https://www.intel.com/content/www/us/en/products/sku/75122/intel-core-i74770-processor-8m-cache-up-to-3-90-ghz/specifications.html) document Sandy Bridge (2011) and Haswell (2013). The runner selects the corresponding [QEMU CPU family](https://www.qemu.org/docs/master/system/qemu-cpu-models.html).

</details>

[Set up the macOS runners](pit/README.md) · [Memory and time limits](pit/README.md#assignments) · [Isolation and safe execution](pit/README.md#trust-boundary)

## Check the resource limits

P20 includes a [resource calibration experiment](pit/README.md#resource-calibration-for-p20). Three programs solve the public examples. Larger inputs test whether a correct quadratic solution exceeds the guest CPU budget and whether a quadratic table exceeds the address-space budget. Both controls must return the right answer on the same inputs when their respective limits are relaxed.

After guest setup, run `python3 pit/calibrate.py --jobs 2`. These disclosed stress cases are for calibration only. They are separate from the 150 public examples and from any held-out score.

## Test sets

Every full grade requires all five examples and 75 additional cases. Keep all test generators, files and verdicts outside the solver session.

| Track | How to run P13 | What it measures |
| --- | --- | --- |
| Public | `python3 pit/grade.py P13` | Five examples for a quick check. Excluded from scoring on their own. |
| Local | `python3 pit/grade.py P13 --local 1` | Five examples plus 74 small cases and one large stress case from the open generator. |
| Private | `python3 pit/grade.py P13 --private` | Five examples plus 75 reserved cases, including a maximum input. Requires the separate evaluator pack. |

Run `python3 local_cases.py --seed 1` to generate all 30 local packs. The same seed on the same Python version reproduces the inputs. Some stress cases are fixed by design. The open generator is visible to anyone, so report the seed and keep local results separate from private scores. The private files remain outside this repository. See [pack verification](pit/README.md#private-cases).

## Score a model

1. Export the solver message with `python3 pit/offline.py P13 --text`. Use a fresh session per attempt and save the first response unchanged as `answer.f`. Keep the dataset, key, test generator and repository out of the session.
2. Grade that file with the assigned runner. The following example assumes the local P13 pack above. Replace `my-model` with an identifier for your model, search mode and sampling configuration.

```sh
python3 pit/grade.py P13 --local 1 --submission answer.f --model my-model --sample 1 --results .results/run1
python3 score.py .results/run1 --k 1 --partial
```

If you hid the targets, add `--hide-complexity` to the grading command and use a separate results directory. The grader records the setting you supply. The scorer reports `complexity_shown` and rejects mixed settings. Records from before this option count as shown.

3. Repeat independently for every task with the same number of attempts, numbered from 1. Use a new results directory for each configuration. Run `python3 score.py .results/run1 --k 1` for the full benchmark. For pass@5, collect at least five attempts per task and use `--k 5`.

The report includes coverage, the overall score, both eras and individual tasks. Scores are fractions between 0 and 1. With *c* passing attempts out of *n*, pass@k is the probability that at least one of *k* attempts sampled without replacement passes. Each task has equal weight. A partial report covers only the recorded tasks. [Verdicts and troubleshooting](pit/README.md#verdicts-and-troubleshooting) explain failed attempts and interrupted runs.

## Reading the results

Classic includes references dated through 1999. Modern starts in 2000. Dates identify selected papers or presentations. Some modern methods solve older problems, and the two sets have different difficulty distributions. A passing submission establishes successful problem solving under the chosen limits. It cannot establish which method the model used or whether it independently rediscovered it.
