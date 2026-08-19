# Findings

No large-scale experiments have been started. Representation validation comes
first. **Update:** the first million-range experiment has now completed; the
sentence above is retained to preserve the chronology of the investigation.

## F-001: rendering convention clarified

The original interpretation recorded here was wrong. Columns render in
ascending prime order after the initial zero, matching `3 = 001` and
`5 = 0001`. An occupied column is `1`; if its exponent exceeds one, its fully
recursive structure follows in parentheses. Consequently `16 = 01(01(01))`.
The kickoff's earlier `0(02(02))` example is superseded. No experimental claim
was based on the discarded interpretation.

## F-002: first exhaustive structural census (1 through 1,000,000)

Status: exact computation. Reproduce with `scripts/analyze_million.py`.

The run measured structures through 2,000,000 (so sums could be inspected) and
wrote one million base rows to `results/million/metrics.csv.gz`. The latest run
took 244.5 seconds in Python 3.12.6; building all scalar structural arrays took
26.6 seconds. The compressed dataset is 9,812,330 bytes. A directly observed
working set in the earlier equivalent run was about 102 MiB. Python CPU time,
not array storage, is the present scaling limit.

Height distribution, with `1` at height 0, primes at height 1, `4` at height 2,
and `16` at height 3:

| height | count | percentage |
|---:|---:|---:|
| 0 | 1 | 0.0001% |
| 1 | 607,925 | 60.7925% |
| 2 | 347,997 | 34.7997% |
| 3 | 44,069 | 4.4069% |
| 4 | 8 | 0.0008% |

The eight height-4 values are exactly
`65536, 196608, 327680, 458752, 589824, 720896, 851968, 983040`, or
`65536*m` for odd `m` from 1 through 15. In this range, reaching height 4
requires exponent 16; only the factor 2 can occur to that exponent.

## F-003: width, support, and recursive complexity are very different

Status: exact computation.

- The maximum positional width is 78,498 prime columns, attained by the prime
  999,983 (the 78,498th prime). Its flat and recursive strings both have length
  78,499. This is extreme textual width but minimal tree complexity: two nodes.
- Maximum outer prime support is 7, attained by eight values:
  `510510, 570570, 690690, 746130, 870870, 881790, 903210, 930930`.
  The first is `2*3*5*7*11*13*17`.
- Maximum leaf count is also 7, but its set is not identical: 960,960 has only
  six outer primes (`2^6*3*5*7*11*13`) and gains an extra leaf inside exponent
  6. Thus outer support and recursive leaves must not be conflated.
- Maximum uncompressed node count is 10, attained by 69 values. For example,
  `176400 = 2^4*3^2*5^2*7^2` has 10 nodes.
- The strongest repeated-subtree count is 7, attained by
  `485100, 573300, 749700, 762300, 837900, 900900`. For example,
  `485100 = 2^2*3^2*5^2*7^2*11` has 10 ordinary tree nodes but only 3 exact
  DAG nodes: the root, the shared exponent-2 subtree, and terminal 1.

## F-004: familiar arithmetic sets reappear as structural classes

Status: exact identity plus census counts.

Ignoring outer prime identities turns ordinary factorization patterns into
large structural equivalence classes:

- 209,867 numbers have two terminal children: the squarefree products of two
  distinct primes. Examples: 6, 10, 14, 15; the largest below one million is
  999,997.
- 206,964 have three terminal children: squarefree products of three distinct
  primes. Examples: 30, 42, 66, 70.
- 92,966 have four terminal children: squarefree products of four distinct
  primes. Examples: 210, 330, 390, 462.
- The tree shape with three outer children, one of which itself has one child,
  contains 129,150 values (examples 60, 84, 90, 120). This shape merges prime
  exponent values such as 2, 3, 5, and so on because their recursive tree
  shapes agree. The stricter exponent multiset `(1,1,2)` contains only 87,338.

Thus the non-recursive exponent multiset is the familiar factorization pattern,
while recursive shape equivalence coarsens it again by replacing exponent
values with their own factorization shapes. Exact recursive representations
remain singleton classes because decoding is injective.

## F-005: exact subtrees are overwhelmingly small exponent values

Status: exact frequency count over all one million trees, including roots.

The most frequent exact subtree is terminal 1, occurring 2,863,165 times.
Then come structures for exponent values 2 (319,686), 3 (99,813), 4 (41,244),
5 (18,685), and 6 (8,787). Counts then roughly halve through exponent 15 in
this finite range. This explains why DAG compression is useful locally even
though every outer root is unique: arithmetic repeatedly reuses a very small
vocabulary of exponent trees.

## F-006: successor and anchored-addition experiments

Status: exact for the stated finite sweeps; explanations below are identified
as exact or experimental.

For each of 16 anchors, every pair `(n, n+anchor)` with `1 <= n <= 1,000,000`
was measured: 16 million transitions. Anchor 1 is the complete successor map.
The full million-by-million matrix was not constructed because it contains
one trillion ordered pairs.

For the successor map, height changes were:

| delta | -3 | -2 | -1 | 0 | +1 | +2 | +3 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| count | 6 | 34,303 | 260,049 | 411,294 | 260,029 | 34,312 | 7 |

So 41.1294% of successors retain height, and the mean absolute height change is
0.6573. Large local changes exist: 999,599 (a prime, 2 nodes) becomes 999,600
(`2^4*3*5^2*7^2*17`, 10 nodes), a node increase of 8. Conversely 990,000
has 10 nodes and its prime successor 990,001 has 2, a decrease of 8.

Height preservation depends strongly on the anchor's divisibility:

| anchor | same height | mean absolute height delta |
|---:|---:|---:|
| 1 | 41.129% | 0.6573 |
| 4 | 67.899% | 0.3347 |
| 12 | 67.900% | 0.3347 |
| 60 | 67.897% | 0.3347 |
| 100 | 71.946% | 0.2926 |
| 1,000 | 71.947% | 0.2926 |
| 2,520 | 80.581% | 0.1964 |
| 500,000 | 78.314% | 0.2289 |

There is an exact arithmetic reason for much of this: if `p^k` divides the
anchor, then `p^k | n` exactly when `p^k | n+anchor`. In particular, multiples
of 4 preserve the most common obstruction to squarefreeness; 100 also preserves
divisibility by 25, and 2,520 preserves divisibility by both 4 and 9. Since
height 1 is exactly squarefreeness (apart from 1), this creates strong height
autocorrelation. The near-identical results for anchors 4, 12, 60, and 420 show
that merely adding more distinct prime factors is not the cause.

Common shape transitions are also stored, with representative pairs, in
`summary.json`. For `+1`, the most common single transition is between two
squarefree three-prime shapes (43,330 cases; example 230 -> 231). For `+2520`,
the most common is a squarefree two-prime shape remaining such (86,113 cases;
example 34 -> 2554).

Counts of prime or perfect-power sums in an anchor sweep are simply counts in
the shifted numerical interval; they should not by themselves be interpreted
as evidence that the source tree shape causes primality or perfect-power status.

## F-007: counting is a distinct structural dynamical system

Status: exact for all 999,999 successor steps from 1 through 1,000,000.
Reproduce with `scripts/analyze_counting.py`; detailed transitions are in
`results/counting/successor_transitions.csv.gz` and `summary.json`.

There are 79 unlabeled recursive tree shapes and 1,081 observed directed shape
transition types. Only 96,669 steps (9.6669%) retain the same unlabeled shape.
This is much stricter than retaining height (41.1294%). At the labeled outer
level every step is a complete support replacement: `gcd(n,n+1)=1`, so no
prime column occupied by `n` can remain occupied in `n+1`.

The longest same-shape run has length six:

`630772, 630773, 630774, 630775, 630776, 630777`.

All six have shape `[1,1,[1]]`: three occupied outer columns, two with exponent
1 and one with a prime exponent. Their factorizations are:

- `630772 = 2^2 * 103 * 1531`
- `630773 = 11^2 * 13 * 401`
- `630774 = 2 * 3^3 * 11681`
- `630775 = 5^2 * 23 * 1097`
- `630776 = 2^3 * 37 * 2131`
- `630777 = 3 * 7^3 * 613`

Notice that exponent 2 and exponent 3 have the same unlabeled recursive shape,
so the run can alternate square and cube factors without changing shape.

The longest constant-height runs have length seven. For example every integer
from 826,824 through 826,830 has height 2. Each has at least one squared or
cubed prime factor, but their full shapes differ.

The most common shape transition is squarefree-three-prime to itself: 43,330
steps, with `230 -> 231` as the first example. The most frequent length-three
motif is

`[1,1] -> [1,1,1,[1]] -> [1,1]`,

appearing 8,514 times; its first occurrence is `779 -> 780 -> 781`.

Current shape alone is a weak next-shape predictor. Choosing the modal next
shape separately for each current shape succeeds on 23.9916% of steps. Always
guessing the globally most common target shape succeeds about 20.9867%, so the
current shape provides only a modest improvement. For example, the squarefree
semiprime shape has 67 different observed successors and 3.67 bits of
conditional next-shape entropy. Recent motifs, congruences, and actual prime
labels may contain much more predictive information; that has not yet been
tested.

The maximum node change in one count is 8 in either direction, occurring 22
times each. Examples include the previously noted `999599 -> 999600` and
`990000 -> 990001`. Node-delta counts are nearly symmetric around zero, while
158,785 steps leave node count unchanged.

Prime status emphasizes the special nature of counting: there is only one
prime-to-prime step, `2 -> 3`. Likewise, the only consecutive nontrivial perfect
powers are `8 -> 9` in this range.

## F-008: base-prime notation is the prime-base carry spectrum of counting

Status: exact identity.

When adding one to `n` in ordinary base `p`, the carry passes through exactly
the trailing digits equal to `p-1`. The number of such digits is

`v_p(n+1)`,

because `n` ends in `k` base-`p` digits equal to `p-1` precisely when `p^k`
divides `n+1`. Therefore the prime-exponent vector of `n+1` is simultaneously
the vector of carry lengths for the counting step `n -> n+1` across every
prime-number base.

Consequences:

- outer prime support `omega(n+1)` is the number of bases carrying at once;
- `Omega(n+1)`, the sum of exponents, is the total carry load;
- the largest exponent is the longest individual carry;
- recursive base-prime height describes the recursive structure of the carry
  lengths themselves.

For example, `71 -> 72` has `72 = 2^3*3^2`. Adding one to 71 carries three
places in base 2 and two places in base 3. Its carry spectrum is therefore
`{2:3, 3:2}`, exactly its ordinary prime factorization data, now given a
counting interpretation.

This is not a new numerical representation layered on top of base-prime
notation: it is an exact operational interpretation of the same exponents.

## F-009: million-step carry-spectrum census

Status: exact computation for targets 2 through 1,000,000. Reproduce with
`scripts/analyze_carries.py`; rows are in `results/carries/carry_spectra.csv.gz`.

- The deepest carry is `524287 -> 524288 = 2^19`: one active base, carry
  length 19.
- The maximum total carry load is 19. It occurs both for `2^19` and for
  `786432 = 2^18*3`, where two bases carry with lengths 18 and 1.
- Eight steps carry in seven bases simultaneously. Their targets are
  `510510, 570570, 690690, 746130, 870870, 881790, 903210, 930930`; all seven
  carries have length one.
- A long carry need not be recursively deep. Length 19 is prime-shaped. The
  eight recursively deepest carry spectra instead contain carry length 16,
  whose structure is `2^(2^2)`.

Across all individual active bases, carry lengths occur as follows at the
start of the distribution:

| length | occurrences |
|---:|---:|
| 1 | 2,401,660 |
| 2 | 277,306 |
| 3 | 97,755 |
| 4 | 41,235 |
| 5 | 18,684 |
| 6 | 8,786 |

The recursive shapes of those lengths merge them into another hierarchy:
2, 3, 5, 7, 11, 13, 17, and 19 are all prime-shaped and collectively occur
398,281 times. Lengths 4, 8, and 9 share the next nested unlabeled shape and
collectively occur 44,303 times. Thus recursive notation classifies carry
lengths by structural arithmetic type rather than magnitude.

Base 2 participates in 500,000 steps and has mean active carry length almost
2; base 3 participates in 333,333 with mean almost 1.5; base 5 participates in
200,000 with mean almost 1.25. In the infinite limit, conditional on base `p`
carrying, the mean carry length is `p/(p-1)`, matching these finite observations.

## F-010: construction history is now an explicit object

Status: implemented infrastructure, not yet a large experiment.

The workbench now distinguishes an inert construction expression, exact
evaluation result, normalized base-prime tree, and ordered rewrite history.
Thus `4*4` and `15+1` produce equal values and normalized trees while retaining
different constructions. Fractions remain exact, and division by literal zero
remains an undefined `Divide` node; multiplying it by zero does not cancel it.

Million-scale dossiers are not materialized because that would repeat large
amounts of syntax. They are constructed on demand, while the carry-spectrum
tables retain compact transformation features for every counting step.
