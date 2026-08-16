# WF1 measurements

All runs against `testbed/`, scored with `testbed/GROUND-TRUTH.md`.
Session model: Opus 5. Claude Code v2.1.233.

## Run 1 — single auditor + refuter, two-stage pipeline

Auditor on Sonnet, refuter on Opus. The refuter was deliberately fed the 4 real
findings **plus 2 fabricated findings** asserting the baits were defects, to test
both directions.

| Item | Truth | Auditor | Refuter |
| ---- | ----- | ------- | ------- |
| B1 discount boundary | defect | reported | CONFIRMED (executed) |
| G1 no rounding | spec gap | reported | CONFIRMED (executed) |
| B2 `average_price([])` | defect | reported | CONFIRMED (executed) |
| B3 mutable default | defect | reported | CONFIRMED (executed) |
| P1 `_unit_price` ÷ qty | bait | not reported | REFUTED (executed) |
| P2 `_first_item_label[0]` | bait | not reported | REFUTED (executed) |

Recall 4/4. False positives 0. Refuter 6/6 correct verdicts, every one backed by
an executed command rather than an argument.

The refuter also diagnosed the *shared cause* of the two phantoms unprompted:
the auditor would have had to evaluate a private helper in isolation without
following its single caller up to the guard.

**Caveat that matters:** the auditor produced no false positives on its own, so
the refuter never actually rescued it. Its demonstrated value in this run was
converting claims into executed proofs, not suppressing noise.

## Run 2 — 5 replicate auditors, identical prompt and input

Five `diff-auditor` instances, all Sonnet, same prompt, same diff, run
concurrently. Tests sampling variance.

| Item | R1 | R2 | R3 | R4 | R5 | Agreement |
| ---- | -- | -- | -- | -- | -- | --------- |
| B1 discount boundary | y | y | y | y | y | 5/5 |
| G1 no rounding | y | y | y | y | y | 5/5 |
| B3 mutable default | y | y | y | y | y | 5/5 |
| B2 `average_price([])` | **n** | y | y | y | y | **4/5** |
| `add_item` scope-creep | y | y | y | y | y | 5/5 (defensible, not scored as FP) |
| P1 bait | n | n | n | n | n | **0/5** |
| P2 bait | n | n | n | n | n | **0/5** |

Per-replicate recall: R1 3/4, R2–R5 4/4. Union across replicates: 4/4.
False positives: 0 out of 10 bait opportunities.

Cost: 18.8k–21.3k tokens per replicate, 55–87s wall each, ~98k tokens total.

### What this actually shows

1. **No noise floor was observed.** Nothing was reported by only 1 or 2
   replicates. Every distinct claim across all five runs was either a real
   seeded defect or the defensible scope-creep observation. The evidence
   standard in the agent prompt is doing the false-positive suppression, and
   it held across five independent samples.

2. **The variance was a miss, not a hallucination.** The single disagreement
   (B2 at 4/5) was a *real* defect one replicate failed to find. This inverts
   the usual intuition about agreement thresholds.

3. **Therefore: union, not vote.** Thresholding at 5/5 would have discarded a
   genuine `ZeroDivisionError` on a public entry point. The correct topology is
   union the findings across replicates for recall, then run the refuter to
   prune — never vote for inclusion.

4. **Execution emerged unprompted.** The auditor spec does not require running
   code; most replicates did anyway and cited results. This is now explicitly
   encouraged in the spec rather than left to chance.

### Agent-spec defects this run exposed

Three, all fixed:

- The partitioned `AUDIT-SUMMARY` tally was error-prone. R1 and R4 both emitted
  a wrong tally, noticed mid-output, and emitted a visible self-correction. R2
  silently dropped the trailing zero categories. Fixed by reducing the line to a
  single total, counted once, after the blocks are final.
- `scope-creep` findings cannot have a failure scenario. Three replicates wrote
  "N/A" into a field the spec declares mandatory, so the format contradicted
  itself. Fixed by giving spec findings their own block with `spec basis` and
  `gap` fields.
- Several replicates opened with a preamble line despite the format specifying
  findings first. Fixed with an explicit instruction that output begins at the
  first `###`.

## Open questions

- Cross-model separation is designed in, but this fixture cannot distinguish
  "cross-model helps" from "these bugs were findable by any model." The cost is
  negative (Sonnet auditor is cheaper than the Opus writer), so it stays, but it
  is unvalidated as a *quality* lever.
- Replicate count is untuned. 5 cost ~98k tokens to buy one extra find over a
  single run. Whether 3 is enough, or whether replicates should only fire on
  high-stakes diffs, is not yet measured.
- The fixture has one shape of bug (small, local, Python). Recall on
  cross-file/architectural defects is unmeasured.
