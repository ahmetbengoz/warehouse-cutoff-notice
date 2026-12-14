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
