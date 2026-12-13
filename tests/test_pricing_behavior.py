import pytest

from legacy.pricing import calculate_order_total  # імпорт має збігатися з tests/legacy


def total(items, customer="regular", promo=None, region="local"):
    return calculate_order_total(items, customer, promo, region)


def test_bulk_discount_is_per_line():
    assert total([{"price": 50, "quantity": 10}]) == pytest.approx(475)
    two_lines = [{"price": 50, "quantity": 5}, {"price": 50, "quantity": 5}]
    assert total(two_lines) == pytest.approx(500)


def test_promo_applied_before_delivery():
    items = [{"price": 850, "quantity": 1}]
    assert total(items, promo="SPRING", region="national") == pytest.approx(817.5)


def test_staff_mid_and_high_thresholds():
    assert total([{"price": 600, "quantity": 1}], customer="staff") == pytest.approx(510)
    assert total([{"price": 1200, "quantity": 1}], customer="staff") == pytest.approx(960)


def test_unknown_customer_has_no_discount():
    assert total([{"price": 600, "quantity": 1}], customer="guest") == pytest.approx(600)


def test_unhashable_customer_type_has_no_discount():
    assert total([{"price": 600, "quantity": 1}], customer=[]) == pytest.approx(600)


def test_nan_price_is_skipped():
    items = [{"price": 100, "quantity": 2}, {"price": float("nan"), "quantity": 3}]
    assert total(items) == pytest.approx(200)
