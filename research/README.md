# Reproduction guide for the additional scheduling experiments

Run the following commands at the repository root in a writable copy under Linux with Python 3.12, g++ 14, curl and GNU coreutils. Keep assertions enabled. Use a separate environment for the listed packages.

    python -m pip install -r requirements.txt
    bash cert/run.sh
    bash research/run.sh

The first command after installation reproduces the calendar study and prepares the warehouse source. The second runs the weighted subset solver, exact two-date calculation, scheduled-path transfer, width study, shocks, grouped diagnostic and independent checks. It regenerates tables and Figures 3–5 locally. Memory use, CPU time and MILP search paths depend on the machine. Do not compare wall times with a digest. The final check uses selected discrete objective columns and checks consistency with the original small and enlarged calendar optima. The script stops on failed assertions. An independent algorithmic check does not supply human mathematical review.

The separate Supplement S2 archive provides a prepared route. Run bash cert/run.sh --prepared and bash research/run.sh --prepared in that order. The latter requires mil.in, synth.in, external.in, warehouse.in and early.json. It reads cert/output/small.csv and jitter.csv. For quick replication from S2 with these tables supplied, run just the second command. The source route regenerates the prepared inputs.

## External collections

The versioned warehouse files are those in cert/README.md. The new external controls use the generated set of 30 SUKP systems at https://github.com/optframe/instances-sukp/tree/071022d927ada5924ccef87464c7ac98ae93db18 and five binary graphs from https://npbench.roars.dev/clique.html. See inputs.py for exact URLs, seeds and induced-instance rules. sources.sha256 records downloaded bytes. If an upstream file has changed, check the source version before rerunning. The SUKP archive used here has Git commit 071022d927ada5924ccef87464c7ac98ae93db18 in its ZIP comment. The archive and graphs are not included in this repository. The experiments use original costs and reward sets with early dates or a residual projection. The residual projection assumes completion of all omitted tasks. Derived instances are identified in the paper. These calculations do not certify new optima for the native SUKP capacities.

To regenerate the separate full-capacity control after downloading the files, run the following in research/.

    python milp.py parent

The parent script uses a five-second HiGHS setting per parent. It can overrun and produces machine-dependent incumbents. Upper denotes a solver upper bound, value denotes a rescored feasible profit. No incumbent estimate is used in the scheduling loss.

## Files and interpretation

* The space-delimited .in records start with key, run type, job count, support count, deadline count and warning. Next come job durations, deadlines and pairs of a job bit mask and its nonnegative order value. Job zero is the least significant bit. Duplicate requirements are combined. Types 1 and 2 request lead thresholds. Type 2 adds calendar transfer.
* A keys are cohort, scenario (0 handling, 1 travel included), spacing, phase and warning in minutes. Q keys add a rounding interval in seconds and use seconds for all physical times. Other keys identify synthetic blocks, parents or graphs.
* solve.cpp returns N and W losses, warning thresholds hn and hw at tolerance zero and hn1 and hw1 at tolerance one, bounds g, q, q1, B and U, and plans as start:job pairs. Uncomputed thresholds and U are -1. The witness suffix is completed without pauses in ascending job index. The signal has priority. Compute best affordable recourse at release from the current job. TN and TW are fixed-path losses, ON and OW are fresh optima, EN and EW are fixed-path mean losses over equally weighted dates. Numeric suffixes give the enlargement radius. Screen codes are 0 unresolved, 1 contiguous, 2 lead too short, 3 unit tasks, 4 immediate loss zero and 5 the attainable-start test.
* curves.csv traces both optimal losses to the first zero of N. pauses.csv minimizes the internal pause count at optimal W. tie.csv solves the two-threshold version for 735 nominal improvements. LN and LW are the best enlarged losses subject to retaining the respective nominal optimal losses. The older checks are documented in cert/.
* prepare_two.py keeps every job cost and all orders individually affordable by the 25th ordered cost including ties. two.py enumerates supports, then computes optimal filler with bit sets. The procedure also compares 500 threshold pairs with the general solver.
* milp.py uses separately enumerated informed values and scenario starts tied before revelation. mip.csv covers 90 generated systems. extras.py selects a targeted positive panel for target.csv and runs the lexicographic test. exhaustive.py independently enumerates common paths and response permutations on three tasks.
* width.py builds an enlarged mask variant of the calendar solver with width.cpp. The repeated encodings have identical informed arrays. Interpret one search per matching, using the b=1 rows. Time units are milliseconds here, seconds in the other new tables. Resident sizes are process peaks in KiB. Search calls count evaluations of gain and visits include the cap sentinel. The search columns are repeated across encodings.
* shocks.csv compares fixed plans with full duration information. dist 0 is the baseline, 1 lognormal and 2 gamma. cv is a percentage. Duration uncertainty has no role in the deterministic optimality claims.
* metrics.py and more.py compute the matched, grouped and solver comparisons. In features.csv, fold gives the cohort split and oof the held-out tree score. Only nominal rows are scored. Repeated calendar rows are dependent. plots.py regenerates three figures. reference/ contains original summary logs and selected objective digests. verify.py specifies the exact columns. Source methods and selection rules are given in Supplement S1.
