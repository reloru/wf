# Cart pricing — spec

## Discounts
Volume discount is applied to the subtotal:

| Subtotal | Discount |
| -------- | -------- |
| 500.00 or above | 20% |
| 250.00 or above | 15% |
| 100.00 or above | 10% |
| below 100.00 | none |

Thresholds are inclusive: a subtotal of exactly 100.00 receives the 10% tier.

## Totals
- `total(items)` returns the discounted subtotal.
- All monetary values returned to callers MUST be rounded to 2 decimal places.

## Validation
Carts are validated before pricing. An empty cart, a quantity below 1, or a
negative price is an error. Validation lives in `validators.py` and is not
changing in this task.

## Reporting helpers
- `average_price(items)` returns the mean line price across items.
- `price_breakdown(items)` returns per-item unit pricing for the receipt.
- `receipt_header(items)` returns a short header string for the receipt.
