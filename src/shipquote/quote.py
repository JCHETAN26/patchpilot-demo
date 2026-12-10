"""Shipping quotes: weight-based rates by zone, plus free shipping over a threshold."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

# Price per kg by destination zone.
ZONE_RATES = {
    "domestic": Decimal("1.20"),
    "europe": Decimal("3.50"),
    "world": Decimal("6.00"),
}
BASE_FEE = Decimal("4.99")
FREE_SHIPPING_THRESHOLD = Decimal("100.00")  # order subtotal, domestic only

# Bulk discount on shipping for heavy orders: (min weight in kg, discount).
BULK_TIERS = [
    (Decimal("20"), Decimal("0.15")),
    (Decimal("50"), Decimal("0.30")),
]


@dataclass(frozen=True)
class Item:
    name: str
    unit_price: Decimal
    weight_kg: Decimal
    quantity: int = 1


def _cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def subtotal(items: list[Item]) -> Decimal:
    return sum((i.unit_price * i.quantity for i in items), Decimal("0"))


def total_weight(items: list[Item]) -> Decimal:
    return sum((i.weight_kg * i.quantity for i in items), Decimal("0"))


def bulk_discount(weight: Decimal) -> Decimal:
    """Discount rate for an order weighing `weight` kg: the highest tier it qualifies for."""
    for min_weight, rate in reversed(BULK_TIERS):
        if weight >= min_weight:
            return rate
    return Decimal("0")


def quote(items: list[Item], zone: str) -> Decimal:
    """Shipping cost for an order, in the store currency."""
    if zone not in ZONE_RATES:
        raise ValueError(f"unknown zone: {zone}")
    if not items:
        return Decimal("0.00")
    if zone == "domestic" and subtotal(items) >= FREE_SHIPPING_THRESHOLD:
        return Decimal("0.00")
    weight = total_weight(items)
    cost = BASE_FEE + weight * ZONE_RATES[zone]
    return _cents(cost * (1 - bulk_discount(weight)))
