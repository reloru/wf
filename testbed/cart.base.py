"""Shopping cart pricing."""

from validators import validate_cart


def subtotal(items):
    return sum(item["price"] * item["qty"] for item in items)


def total(items):
    validate_cart(items)
    return subtotal(items)
