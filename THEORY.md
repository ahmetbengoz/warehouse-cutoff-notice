# Advance notice and extra processing time

## Decision and information

A single resource processes a frozen list of n indivisible jobs without preemption. Job i takes a positive integral time p_i. All jobs are available at time zero. An order earns its weight when all jobs in its requirement set finish. Let f(S) be the value earned by finishing S, C(S) its processing time, T the sum of all durations, and F(t) the maximum f(S) for C(S) at most t. Assume no empty requirements. Moving a job earlier could forfeit an opportunity to react during an idle interval. **We restrict the pre-signal policy to work-conserving sequences.** After a signal, idling cannot improve the earned value.

The actual deadline t is any integer from 0 to T. Exactly h ticks before it, or at zero if earlier, a reliable message reveals t. At a tie, the message precedes a new start. Before revelation, all surviving scenarios follow one permutation. After revelation they can diverge. Limit the loss to r relative to a planner with b fewer ticks, i.e. require at least G(t) = F(max(0,t-b)) - r. Equivalently a nominal deadline is extended by b ticks, and warning is measured from the extended deadline. Later deadlines beyond T need no check.

## Exact threshold

For each set S compute a bitset D(S) of deadlines t for which some superset U of S has C(U) <= t and f(U) >= G(t). Start with S's own feasible interval, then OR in the sets of all immediate supersets in descending cardinality. The recurrence follows by choosing any missing element of a strict superset.

Consider starting job j after prefix A, with S = A union {j}. For deadlines t >= C(A) the start is incompatible with the target if

* t < C(S) and f(A) < G(t), or
* t >= C(S) and t is absent from D(S).

Let L(A,j) be the largest incompatible t minus C(A), floored at zero, with an empty set giving zero. Then the minimum notice is the minimum over permutations of the largest L on that path.

**Proof.** If h < L, the message for a witnessing deadline arrives strictly after this start. The job cannot be undone. Before its end only A can score, and after its end any completed set must include S. Both cases fail by construction. Conversely take a path whose labels are at most h. For a message at zero optimize freely. Otherwise consider the last start strictly before the message. Its deadline cannot be incompatible because t-C(A)>h. If the job cannot finish, A suffices. If it can, finish it and process the additional jobs of a witnessing U in any order. When all jobs are done the claim holds automatically. This argument also covers messages received exactly at a completion. QED.

Set R(full)=0 and R(A)=min_j max(L(A,j),R(S)). Record the minimizing job for a policy. At a signal with enough time, descend via any immediate superset retaining the deadline bit until the current set itself meets the target. For unit processing, b=r=0, D encodes extension to a deadline-optimal set. Zero notice is equivalent to nested optimizers, allowing ties.

The subset zeta transform computes all f in O(m+n 2^n) for m input masks. Deadline bits take O(2^n ceil((T+1)/w)) words for word size w. For T+1 fitting a word the implementation uses O(n 2^n + m) time after reading masks, since log T is O(n) under the implemented bound. For larger T use multiword unions and scans. The method is exponential in jobs. After aggregation its state count is independent of the number of orders. The preprocessing code also counts job incidences in time proportional to the number of set bits in all input masks. The code targets n <= 20, T <= 62.

## Buffer without warning

For a fixed prefix A, let q(A) be the first t with F(t)>f(A), or T+1. While the next job runs the hardest deadline is C(S)-1. Thus the required buffer on this edge is max(0,C(S)-q(A)). A bottleneck path gives the minimum across all sequences. Replacing the label by F(C(S)-1)-f(A) gives the best worst loss with no buffer and no warning. These policies may differ.

## Neither resource can replace the other at a constant rate

All jobs below take one tick. Weights can be represented by repeated orders.

1. Take disjoint groups of m and m+1 jobs with one order requiring the first group and two requiring the second. At deadlines m and m+1 the unique optimal sets are disjoint. Any notice below m commits the first job in both cases. Notice m suffices by beginning with the second group unless told otherwise at zero. One extra tick suffices by completing the second group first, then the first group. Zero extra ticks fail without notice.
2. Take m-1 core jobs and m leaves. Order i requires the first i-1 core jobs and leaf i, with weight 2^i for i=1,...,m. At deadline k<=m the unique optimum is order k's set because its weight exceeds all preceding weights combined. One tick of notice suffices by running the core in order and branching to leaf k on warning. From m onward take leaves in descending index. This is optimal since omitting m loses more than all smaller weights, and after choosing m the remaining capacity admits the highest remaining weights. Zero notice fails for m>=2. A fixed sequence with buffer b must have completed some leaf of index in [k,k+b] by time k+b, or the target at k cannot be met. Take disjoint such intervals starting at 1, 1+(b+1), ... up to m. By m+b the sequence must also include all m-1 core jobs to earn order m. Thus ceil(m/(b+1)) <= b+1, implying b >= sqrt(m)-1. This is a worst-case construction with large order multiplicities.

These separations concern exact service guarantees. They do not compare monetary costs or establish how frequently adversarial orders occur.

## Theorem index and worked example

The exact threshold and recovery argument above is Theorem 1. Buffer without warning is Proposition 1. The two separating constructions form Theorem 2. For the initial three-job example, A releases one order and {B,C} releases two. The informed values at budgets 0 to 3 are 0,1,2,3. A first earns one but fails at two. Starting B,C,A yields 0,0,2,3. At one tick of notice a deadline of one is revealed before B starts, so A is used instead. All later cutoffs can retain the baseline. With one extra tick and no warning the same baseline attains every nominal target.

## Fixed warning and additive loss

Write R(h) for minimum peak loss when notice is fixed and buffer is zero. For edge A to S the message arrives after A and no later than C(S) exactly for integer deadlines C(A)+h < t <= C(S)+h. Restrict t to T. With t before completion, value is f(A). Otherwise it is the maximum reward of a superset of S using at most t-C(S) extra time. Compute that reward V(S,k) as the maximum of f(S) and V(S+j,k-p_j) over unused jobs fitting k. Strict supersets are available first in a reverse subset pass. Times t<=h admit full information. Take the peak loss over each edge interval (zero for empty intervals), then minimize the maximum edge loss along a full path. The intervals partition all deadlines after h, proving exactness. This is the fixed-h dual test H(0,r)<=h iff R(h)<=r. For h<=10 and durations at least four, at most two further jobs fit after a committed completion. The scalable evaluator counts residual singleton and pair requirements directly. For a pair its gain is the two singleton counts plus the count requiring exactly that pair.

## A small frontier for the informed comparator

At the cut following index j, retain one flag per order with required jobs on both sides. A flag is true if every processed requirement was selected. At each exact used budget and flag vector keep the maximum reward for orders that have ended. Selecting or skipping the next job updates flags only where required, credits orders ending here if all requirements were selected, and introduces flags for newly straddling orders. Singleton orders start and end at once. Induction on the cut proves that discarding a lower reward with the same budget and flags is safe because all future choices and added rewards coincide. Taking cumulative maxima of final values yields F. With precomputed incidences and width w, a straightforward update takes O(n T (w+1) 2^w) time and O(T 2^w) working space. The width-one implementation additionally scans order masks at each cut. The index order is solely a computational device. It imposes no processing precedence. The method is conditional on narrow overlap, not on n alone.

## Beam certificate

For a path segment store its largest edge loss. Forward search keeps the best segment for each reached set, backward search the best suffix. Future edge labels depend only on the current set, so this merge preserves a dominating representative. Sort representatives by peak loss, cumulative loss, descending completed reward and mask. At each width truncation record the smallest dropped peak. Every path either has an equally good or better surviving representative or first loses one at a cut where its final loss is at least the dropped bound. The minimum over all dropped bounds and the best complete survivor is a lower bound. The survivor is feasible. Combine lower bounds by maximum and feasible losses by minimum over forward widths 8 and 32, reverse width 32, and frequency, frequency/time and newly completed orders/time priority rules (index ties). An equal pair certifies optimality. An open interval bounds the additive error by its width. Unlike the full-information benchmark, optimality of the pre-message policy is not assumed for large instances.

## Within-cohort improvement bounds

Let Lh and Uh bracket the optimum peak loss Rh for each cohort. Replay the zero-lead feasible baseline with ten minutes of notice to obtain V. Then R10 ≤ min(U10,V) and R10 ≤ R0 because the message can be ignored. Thus max(0,L0−min(U10,V)) ≤ R0−R10 ≤ U0−L10. Apply before averaging. A positive lower bound proves benefit, a zero upper bound proves no benefit. In the reference travel scenario the sums are 71 and 158 over 105 cohorts. These are deterministic optimization bounds, not sampling intervals.

## Parallel list check

All jobs are available at zero. Assign the next list entry to the earliest free identical crew, breaking ties by crew index. With no deliberate idling the ordered prefix of jobs started strictly before max(0,t−h) determines ongoing work and residual times. Starts at the message can be replaced together. All lists sharing that prefix form one contiguous lexicographic block and constitute exactly the possible continuations within this class. For each cutoff, maximize completed orders over the block, then subtract from the maximum over all lists. Minimize each baseline's worst loss over baselines. This exhausts non-idling list policies with one revelation. It provides no guarantee for policies with strategic waiting, routing conflicts or heterogeneous crews.

## Two-crew workload recursion

For a known cutoff, use the same live-order flags as in the serial informed comparator. Store the best earned reward at each pair of loads and flags. A job may be skipped or added to either load if capacity permits. Future choices depend only on loads and flags. Set both capacities to the index-list makespan C and take the cumulative maximum by maximum load to get the full informed curve. At width one this uses O(n C²) time and O(C²) space after preprocessing.

For a message at s=max(0,t−h), jobs started before s are fixed. Credit those finishing by t as selected, and mark other committed jobs absent. Neither adds new load. Reduce each crew's capacity to the time from its next availability at or after s to t, floored at zero. Optimize the free jobs in O(n(h+1)²) time for width one. Committed jobs crossing the deadline occupy their crew but earn no credit.

Every feasible list supplies a packing. Conversely put selected jobs on their assigned crews in consecutive blocks. Whenever a crew would idle while selected work still awaits a start, transfer a waiting job to the free crew, advancing it and closing the gap it leaves. This does not delay other selected work. Repeat until selected jobs never wait during idle time, then fill remaining slots with other work. Sort starts chronologically with crew-index ties. The resulting non-idling list preserves all selected completions. Identical processing speeds, common availability of all uncommitted jobs and absence of routing interference are essential. This certifies the conditional continuation, not the initial list choice.
