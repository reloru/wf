"""Shopping cart pricing."""

from validators import validate_cart

DISCOUNT_TIERS = ((500.0, 0.20), (250.0, 0.15), (100.0, 0.10))


def subtotal(items):
    return sum(item["price"] * item["qty"] for item in items)


def discount_rate(sub):
    """Return the volume discount rate for a subtotal."""
    for threshold, rate in DISCOUNT_TIERS:
        if sub > threshold:
            return rate
    return 0.0


def total(items):
    validate_cart(items)
    sub = subtotal(items)
    return sub * (1 - discount_rate(sub))


def average_price(items):
    """Mean line price across the cart."""
    return subtotal(items) / len(items)


def add_item(item, cart=[]):
    """Append an item and return the cart."""
    cart.append(item)
    return cart


def _unit_price(item):
    return item["price"] / item["qty"]


def price_breakdown(items):
    """Per-item unit pricing for the receipt."""
    validate_cart(items)
    return {item["name"]: _unit_price(item) for item in items}


def _first_item_label(items):
    return items[0]["name"].upper()


def receipt_header(items):
    validate_cart(items)
    return f"Order: {_first_item_label(items)}"
