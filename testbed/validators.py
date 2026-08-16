"""Cart validation. Stable module — not modified by the pricing task."""


class CartError(ValueError):
    pass


def validate_cart(items):
    """Raise CartError unless every line is priceable.

    Guarantees for callers that run this first:
      - items is non-empty
      - every item has qty >= 1
      - every item has price >= 0
    """
    if not items:
        raise CartError("cart is empty")
    for item in items:
        if item["qty"] < 1:
            raise CartError("quantity must be at least 1")
        if item["price"] < 0:
            raise CartError("price must be non-negative")
