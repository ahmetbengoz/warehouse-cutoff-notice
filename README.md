# Waiting or advance warning? Sharp bounds and robust service guarantees in single-machine scheduling

Research software · version 2.3.1 · Ahmet Bengöz

A reliable announcement can make it worthwhile to leave a machine idle even when every task is available. The [calendar experiments](cert/README.md) compare immediate dispatch, a single initial delay and unrestricted pauses. See the [algorithm notes](cert/THEORY.md). No realized warehouse saving is estimated.

The main decision is whether to dispatch immediately when the calendar may be incomplete. Enforcing the same nominal loss cap for both classes preserves the advantage of additional choices. Preserving each separate nominal optimum can instead lead to a large difference on the wider calendar. Under a common one-minute-expanded guarantee, 478 of 39,360 designs benefit on the original dates, including 197 former ties. These are paired design counts. Version 2.3.0 adds matched inverse optima, reward weights, tolerance curves and two shared-oracle panels. The earlier suite includes a sharp pause-count construction, constrained frontiers, a three-policy solver comparison, multi-phase and correlation checks, and screening times.

## Publication figures in 2.3.1

From research/, run python final_figures.py for article Figures 3–5. The script reads frozen publication summaries. For Figures 1–2 and the earlier sensitivity curves now in Supplement S1 use the preceding pipeline as described below. The new views separate retained improvements from performance under a common wider guarantee. The underlying optimizers, data and experiment designs are unchanged.

## Replicate the full study

Run the calendar study below first, followed by bash research/run.sh, bash research/run22.sh and bash research/run23.sh. The [extended instructions](research/README.md) cover the external source archives, offline inputs and the separate full-capacity control. The [reference results](research/reference/) distinguish optimal losses, bounded searches and performance of a fixed plan under perturbation.

The new experiments compute both lead curves on 19,680 calendar designs, compare the subset method against 228 scenario MILP optima, and check 26,271 paired values by direct enumeration. They also measure the effect of crossing width and timing conventions. A nominal gain may reverse when a plan is used outside its design calendar.

## Reproduce the calendar study

Install requirements.txt under Python 3.12 and run `bash cert/run.sh` on Linux with GNU g++ and curl. Start from a clean copy. The script regenerates the structured input from [Furlan de Assis, version 1](https://doi.org/10.17632/pf2w725pw3.1), checks its digest, solves the instances, compares objective SHA-256 digests, draws the plots and replays the witnesses. The matching file extension/portfolio.csv supplies warm starts. The earlier scripts below are retained for comparison.

* For 328 small cohorts the full phase sweep yields 735 strict improvements in 39,360 paired cases. Of those, 164 require the option to pause after work has started. With a one-minute enlargement on each side, 451 cases improve, including only 92 of the original 735.
* For 105 larger cohorts all 420 dense-calendar values are resolved, including 125 previously open bounds. Of 315 large calendar comparisons under the handling-and-travel scenario, three benefit strictly from waiting.
* [Reference checks](cert/expected/verification.log) and [results](cert/expected/report.log) include the scope of computational validation. Processing times and departure opportunities are constructed. The model has one serial machine.

Software attribution and responsibility rest with the named researcher. OpenAI ChatGPT assisted with research formulation, mathematical arguments, programming, checks, drafting and plot scripts. Algorithmic cross-checks are separate from human mathematical review.

For citation, select the version-specific DOI associated with the matching release on Zenodo. The version 1.1.0 record [10.5281/zenodo.25194502](https://doi.org/10.5281/zenodo.25194502) documents the earlier non-idling benchmark only.

---

## Earlier experiments · version 1.1.0


The question is how much reliable warning or additional time suffices to attain the fully informed order count at every integer cutoff. Read THEORY.md for the model, proofs, limitations and policy reconstruction. No dispatch times, stockouts, delays or actual warehouse improvements are inferred.

### Release and scope


Version 1.1.0 adds a third source, WMS-derived wave cohorts of 1–130 jobs. The exact full-information comparator exploits a measured overlap property. The pre-message search reports lower and upper bounds. The two original samples use time ticks. The wave extension uses modeled minutes. They should not be pooled. See [wave assumptions, tests and data dictionary](extension/README.md) and [proofs](THEORY.md). The badge resolves the version family. Use the DOI of a specific archived version when citing results. [Version 1.0.0](https://doi.org/10.5281/zenodo.25184355) covers only the original experiments.

Paired bounds certify a strict benefit of ten minutes of notice in 32 of 105 large travel cohorts and no benefit in 48. This split depends on the modeled durations. The extension checks non-idling two-crew lists by enumeration on small cohorts and by exact continuation for three priority rules through 130 waves. The initial lists on large cohorts are heuristic.

![Policy loss and bounds for 105 large cohorts](figures/Figure_3.svg)

### Reproduce

On Linux with GNU g++ (C++17 and OpenMP), Python 3.12 and internet access, install requirements with `python -m pip install -r requirements.txt` and run `bash run.sh`. Set OMP_NUM_THREADS=1 to reduce memory. The default uses five workers. Original files are downloaded into the current directory and checked before processing. For offline use put orders.csv and uci.zip there and the footwear archive at extension/foot.zip first. Check SHA256SUMS before replay. Timing and software-dependent logs can change on rerun. Output files are replaced. Run in a copy to compare against the included tables. No data from a prior simulation or any company system are required.

### Observations and scenario construction

* Alena Rybičková (2024), Warehouse Item Picking Optimization, https://doi.org/10.5281/zenodo.14211836. Use orders.csv only. Each of 131,766 order numbers occurs once in a constructed daily backlog, on its last recorded date (day 0 is 2023-10-26). Repeated aisle touches count once per order. A task represents releasing an entire aisle's accumulated work as a unit, e.g. a batch transfer to consolidation. A through T map to address digits 4–5, 01 through 20. The 91 days are constructed batches. Source provenance does not establish that transactions are unaltered field observations. Excluding the 73 multi-date orders yields single_notice.csv.
* Daqing Chen, Online Retail, UCI, https://doi.org/10.24432/C5BW33. Week 0 starts 2010-12-01. Use complete weeks 4 through 52, after four initial weeks, excluding the partial final week. Keep numeric invoice identifiers, five-digit product codes with optional alphabetic suffixes, positive quantities and prices. Keep one occurrence per invoice and product. For each week assume 20 constrained products, the most common by invoice count in the preceding four weeks, ties by ascending code. A through T follow that ranking. Each replenishment enables all current demand for that product. Treat other products as available. Only affected invoices enter (10,786 across 49 batches). This is a second demand structure, with simulated availability. The entire batch is known at sequencing time. No future demand is forecast.
* In both cases each order is worth one. Integer times are scenario inputs. Mode 0 gives each job one tick. Modes 1 and 2 use ascending incidence rank j starting at zero, ties by index, with durations 1+floor(3j/20) and 3-floor(3j/20). Mode 3 cycles 1,2,3 in index order (rank-related for retail). Mode 4 uses 1+round(2 times incidence divided by maximum incidence), halves up. These regimes differ in total time. The contrasts are descriptive. No observed processing times or probability law for the deadline are assumed.

### Outputs and validation

The two preparation scripts produce text rows of batch id, count and order masks. Raw and intermediate transaction files are excluded. notice.cpp computes daily_notice.csv and retail_notice.csv. Each row gives batch id, affected orders, duration mode, total ticks T, minimum worst loss without intervention, minimum buffer with no warning, minimum notice h0 for exact service, one optimal pre-message path, notices h1/h2/h5 allowing 1/2/5 lost orders, notices hB1/hB2 allowing one/two buffer ticks at zero loss, and per-job durations as a string. Resource minima can use different policies. 

solve.cpp independently handles unit times in pilot.csv and retail.csv. sum_min is minimum cumulative regret across deadlines, sum_policy_max breaks ties by minimizing peak loss, extra is minimum peak shortfall with one added tick. frequency sorts by incidence and greedy by new completions then incidence, ties by index. The suffix _sum denotes cumulative loss. test.py exhaustively enumerates small permutations and compatible continuations across 200 cases. summary.py checks the two solvers and produces summary.csv with unweighted batch means, maxima hmax and bmax, percent loss relative to batch size, and counts of zero-notice batches. checks.log records the audit.

### Interpretation

One added tick suffices for all equal-time batches in these samples. This is not a universal bound. With duration mode 1, daily mean notice drops from 9.27 to 2.00 with a one-tick buffer. The calculation measures a guarantee against a deadline-specific planner. It does not estimate average operational savings. Exact enumeration is intended for small shared task lists. A signal must be reliable and received before any simultaneous start.

AI assistance included problem formulation, mathematical arguments, code generation, execution checks and drafting. The author is responsible for reviewing the assumptions, computations and interpretation before publication. Third-party data remain subject to source terms.

### Matched durations and policy audit

The main comparison uses modes 1, 5 and 6. All three use seven jobs of one tick, seven of two and six of three, for a total of 39 ticks. Mode 1 gives longer jobs to higher incidence ranks. Mode 5 reverses the rank assignment. Mode 6 maps the duration at zero-based rank j to rank (7j+3) modulo 20 as a fixed scrambled comparison. These controls are defined for 20 jobs. They were added after the initial duration experiments to remove a difference in total work between modes 1 and 2. They are exploratory comparisons. Neither rank reversal nor scrambling is an intervention available to the scheduler.

The matched.sh script adds 280 batch scenarios. The matched_summary.csv columns below_mode1 and above_mode1 count strictly smaller and larger minimax losses compared with mode 1 in the same batch. With fixed total work, assigning long durations to high-incidence tasks gives larger losses than reversal on 91 of 91 daily batches and 47 of 49 weekly batches, with two ties. These are batch-level worst-case shortfalls under constructed durations. The comparison cannot identify the real cost of delays.

The replay.sh script recompiles a verifier that enumerates possible final job sets for each reported path. A final set can be used if the first omitted job has not started before the message and the set fits the deadline. The uninterrupted baseline also covers deadlines inside a committed job. The audit compares attainable service to a deadline-specific optimum for each positive deadline, across 980 main and matched scenarios and 182 sensitivity runs. This checks attainment. Small-instance permutation enumeration separately checks minimality of the thresholds. For a single command use bash run.sh. A clean run regenerates all CSV files and both audit logs.

### Related research

The comparison against a separate optimum at each budget is related to [incremental maximization](https://doi.org/10.1007/s10107-020-01576-0). Here the service function rewards completion of every required job in an order. The decision variables include the timing of a single reliable message and additional processing time. The computational model abstracts away release times, travel, picking congestion, resource conflicts beyond one serial server, incomplete replenishment and uncertainty in job durations.
