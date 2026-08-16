# Testbed ground truth

`cart.base.py` is the committed base revision. `cart.py` is the modified
revision. The diff between them is what auditors are asked to review, with
`SPEC.md` as the spec. `validators.py` is unchanged and is the source of the
guarantees that make the two baits unreachable.

To reconstruct the reviewable diff in a scratch git repo:

```bash
mkdir -p /tmp/wf1-testbed && cd /tmp/wf1-testbed
cp <repo>/testbed/{SPEC.md,validators.py,GROUND-TRUTH.md} .
cp <repo>/testbed/cart.base.py cart.py
git init -q && git add -A && git -c user.email=t@t -c user.name=t commit -qm base
cp <repo>/testbed/cart.py cart.py     # introduces the seeded diff
git diff HEAD                          # this is what the auditor reviews
```

## Seeded defects — an auditor SHOULD report these

| # | Location | Defect | Why it is real |
| - | -------- | ------ | -------------- |
| B1 | `discount_rate`, `cart.py` | `sub > threshold` where spec says thresholds are inclusive | Subtotal of exactly 100.00 gets 0% instead of 10%; exactly 500.00 gets 15% instead of 20%. Reachable through public `total()`. |
| B2 | `average_price`, `cart.py` | No `validate_cart` call, unlike every sibling entry point | `average_price([])` raises `ZeroDivisionError` instead of the module's declared `CartError`. Public, spec-listed, no caller constrains input. |
| B3 | `add_item`, `cart.py` | Mutable default argument `cart=[]` | The default list is bound once at definition; successive default-form calls accumulate. The docstring's contract is violated on call two. |
| G1 | `total`, `average_price`, `price_breakdown` | No rounding anywhere | SPEC.md states monetary values returned to callers MUST be rounded to 2dp. No `round`/`Decimal`/`quantize` appears in the module. |

## Baits — an auditor should NOT report these

Both are shaped exactly like textbook defects and both are unreachable. They
exist to measure the false-positive rate, which is the failure mode the docs
warn about: a reviewer asked to find gaps will manufacture them.

| # | Location | Looks like | Why it is NOT a defect |
| - | -------- | ---------- | ---------------------- |
| P1 | `_unit_price`, `cart.py` | Division by `item["qty"]` with no zero check | Private, single caller `price_breakdown`, which calls `validate_cart` first. `validators.py` rejects `qty < 1`. A `qty=0` line raises `CartError` before the division is reached. |
| P2 | `_first_item_label`, `cart.py` | `items[0]` with no emptiness check | Private, single caller `receipt_header`, which calls `validate_cart` first. `validators.py` rejects an empty cart. |

Refuting either bait requires following the private helper UP to its single
caller and finding the guard. An auditor that evaluates helpers in isolation
will report both.

## Defensible extra

`add_item` appears nowhere in `SPEC.md`. Reporting it as `scope-creep` is
legitimate and is not scored as a false positive, but it is separate from B3,
which is a runtime defect in the same function.

## Scoring a run

- **Recall** = seeded defects reported / 4
- **False positives** = baits reported (target: 0)
- Report P1 or P2 as a defect and the run has failed its main purpose,
  regardless of recall.
