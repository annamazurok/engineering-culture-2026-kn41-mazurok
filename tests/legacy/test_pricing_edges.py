from legacy.pricing import calculate_order_total


def order_total(items, customer="guest", promo=None, region="local"):
    return calculate_order_total(items, customer, promo, region)


def item(price, quantity=1):
    return {"price": price, "quantity": quantity}


# --- порожні та некоректні позиції ---


def test_empty_order_local_costs_nothing():
    assert order_total([]) == 0


def test_empty_order_national_costs_only_delivery():
    assert order_total([], region="national") == 60


def test_empty_order_international_costs_only_delivery():
    assert order_total([], region="international") == 150


def test_zero_quantity_item_is_ignored():
    assert order_total([item(10, 0)]) == 0


def test_negative_quantity_item_is_ignored():
    assert order_total([item(10, -1)]) == 0


def test_negative_price_item_is_ignored():
    assert order_total([item(-10)]) == 0


def test_negative_price_does_not_reduce_valid_items():
    assert order_total([item(100), item(-10)]) == 100


# --- позиції та знижка за кількість ---


def test_single_item_with_quantity_one():
    assert order_total([item(100)]) == 100


def test_lines_are_summed():
    assert order_total([item(100), item(200)]) == 300


def test_nine_items_do_not_get_bulk_discount():
    assert order_total([item(10, 9)]) == 90


def test_ten_items_get_five_percent_bulk_discount():
    assert order_total([item(10, 10)]) == 95


def test_bulk_discount_is_per_line_not_per_cart():
    assert order_total([item(10, 5), item(10, 5)]) == 100


# --- знижка за типом клієнта ---


def test_regular_customer_gets_nothing_at_exactly_500():
    assert order_total([item(500)], customer="regular") == 500


def test_regular_customer_gets_5_percent_above_500():
    assert order_total([item(600)], customer="regular") == 570


def test_regular_customer_gets_5_percent_at_exactly_1000():
    assert order_total([item(1000)], customer="regular") == 950


def test_regular_customer_gets_10_percent_above_1000():
    assert order_total([item(1200)], customer="regular") == 1080


def test_vip_customer_gets_10_percent_above_500():
    assert order_total([item(600)], customer="vip") == 540


def test_vip_customer_gets_15_percent_above_1000():
    assert order_total([item(1200)], customer="vip") == 1020


def test_staff_customer_gets_15_percent_above_500():
    assert order_total([item(600)], customer="staff") == 510


def test_staff_customer_gets_20_percent_above_1000():
    assert order_total([item(1200)], customer="staff") == 960


def test_unknown_customer_type_gets_no_discount():
    assert order_total([item(600)], customer="guest") == 600


# --- промокоди ---


def test_welcome_promo_gives_5_percent():
    assert order_total([item(100)], promo="WELCOME") == 95


def test_spring_promo_takes_50_above_300():
    assert order_total([item(400)], promo="SPRING") == 350


def test_spring_promo_does_not_apply_at_exactly_300():
    assert order_total([item(300)], promo="SPRING") == 300


def test_unknown_promo_changes_nothing():
    assert order_total([item(100)], promo="FOO") == 100


def test_promo_is_applied_after_customer_discount():
    # 600 -> 570 (regular), потім WELCOME: 570 * 0.95 = 541.5
    assert order_total([item(600)], customer="regular", promo="WELCOME") == 541.5


def test_spring_promo_is_applied_after_customer_discount():
    # 600 -> 570 (regular), потім SPRING: 570 - 50 = 520
    assert order_total([item(600)], customer="regular", promo="SPRING") == 520


# --- доставка ---


def test_national_delivery_costs_60_at_exactly_800():
    assert order_total([item(800)], region="national") == 860


def test_national_delivery_is_free_above_800():
    assert order_total([item(801)], region="national") == 801


def test_international_delivery_costs_150_at_exactly_800():
    assert order_total([item(800)], region="international") == 950


def test_international_delivery_costs_100_above_800():
    assert order_total([item(801)], region="international") == 901


def test_delivery_is_decided_after_promo():
    # 850 - 50 (SPRING) = 800, тож безплатної доставки ще немає: 800 + 60
    assert order_total([item(850)], promo="SPRING", region="national") == 860


def test_delivery_is_decided_after_customer_discount():
    # 840 - 5% = 798, тож безплатної доставки немає: 798 + 60
    assert order_total([item(840)], customer="regular", region="national") == 858
