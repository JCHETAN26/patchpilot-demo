from decimal import Decimal as D

import pytest

from shipquote import Item, quote

BOOK = Item("book", D("12.50"), D("0.8"))
LAMP = Item("lamp", D("45.00"), D("2.5"))


def test_empty_order_is_free():
    assert quote([], "domestic") == D("0.00")


def test_domestic_weight_rate():
    assert quote([BOOK], "domestic") == D("5.95")          # 4.99 + 0.8 * 1.20 = 5.95


def test_europe_uses_zone_rate():
    assert quote([LAMP], "europe") == D("13.74")           # 4.99 + 2.5 * 3.50


def test_free_domestic_shipping_over_threshold():
    assert quote([LAMP, LAMP, BOOK], "domestic") == D("0.00")


def test_free_shipping_is_domestic_only():
    assert quote([LAMP, LAMP, BOOK], "world") == D("39.79")  # 4.99 + 5.8 * 6.00


def test_unknown_zone():
    with pytest.raises(ValueError):
        quote([BOOK], "mars")


SOFA = Item("sofa", D("40.00"), D("30"))


def test_no_bulk_discount_under_20kg():
    assert quote([LAMP], "world") == D("19.99")             # 4.99 + 2.5 * 6.00


def test_bulk_discount_over_20kg():
    assert quote([SOFA], "europe") == D("93.49")            # (4.99 + 30 * 3.50) * 0.85


def test_bigger_bulk_discount_over_50kg():
    assert quote([SOFA, SOFA], "europe") == D("150.49")     # (4.99 + 60 * 3.50) * 0.70
