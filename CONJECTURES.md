# Conjectures

## C-001: small-prime-power divisibility predicts height autocorrelation

- **Statement:** For long intervals, most of the variation in
  `P(height(n+a) = height(n))` across anchors `a` can be predicted from the set
  of small prime powers dividing `a`, especially prime squares. This is not a
  claim of strict monotonicity and does not claim that those divisors explain
  all deeper-height behavior.
- **Status:** experimentally supported, not proved as a quantitative statement.
- **Evidence:** Across one million `n` values, preservation rises from 41.129%
  for `a=1` to 67.899% for `a=4`, 71.946% for `a=100`, and 80.581% for
  `a=2520`. The exact identity `p^k|n iff p^k|(n+a)` when `p^k|a` supplies a
  mechanism.
- **Tested range:** `1 <= n <= 1,000,000`; anchors
  `1,2,3,4,5,6,10,12,60,100,420,1000,2520,99991,500000,1000000`.
- **Smallest examples:** Anchor 4 already shows the main effect because it
  preserves divisibility by 4.
- **Counterexample search/refinement:** Anchors 12, 60, and 420 do not improve
  materially on anchor 4 despite having more distinct prime factors. This
  falsifies the cruder idea that the number of prime factors of the anchor is
  what matters, and refines the conjecture toward prime-power divisors.
- **Falsified?** No. The discarded crude prime-factor-count version is
  falsified as noted above and retained here as part of the record.

## C-002: useful successor prediction requires arithmetic context beyond shape

- **Statement:** A short history of shapes plus small-prime congruence/valuation
  information will predict the next unlabeled shape substantially better than
  the current shape alone.
- **Status:** proposed; not yet tested.
- **Evidence:** Current shape alone gives 23.9916% modal accuracy compared with
  a 20.9867% unconditional modal baseline. Individual common source shapes have
  dozens of possible successors, but recurring length-three and length-four
  motifs are nonuniform. Divisibility constraints must determine much of the
  missing information.
- **Tested range:** The weak shape-only baseline and motif frequencies use all
  `n -> n+1` through one million. The proposed enriched predictor has not been
  run.
- **Smallest known examples:** `14 -> 15` preserves squarefree-semiprime shape;
  `15 -> 16` does not. Shape alone does not distinguish the relevant next-step
  arithmetic.
- **Attempted counterexample search:** None yet; this needs an explicit held-out
  prediction experiment to avoid fitting a descriptive story to the same data.
- **Falsified?** No.
