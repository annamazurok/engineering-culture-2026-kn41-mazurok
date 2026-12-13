"""Розрахунок підсумкової суми замовлення.

Кроки розрахунку:
1. Позиції: сума по рядках, знижка за кількість діє на кожну позицію окремо.
2. Знижка клієнта: за типом клієнта і порогом суми.
3. Промокод: WELCOME (частка) або SPRING (фіксована сума).
4. Доставка: залежить від регіону і суми після знижок.

Публічна функція одна: calculate_order_total. Поведінку модуля фіксують
тести в `tests/legacy/`, їх змінювати не можна.
"""

BULK_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05

MID_TOTAL = 500
HIGH_TOTAL = 1000

# Для кожного типу клієнта: (поріг, ставка), від більшого порогу до меншого.
CUSTOMER_DISCOUNTS = {
    "regular": ((HIGH_TOTAL, 0.1), (MID_TOTAL, 0.05)),
    "vip": ((HIGH_TOTAL, 0.15), (MID_TOTAL, 0.1)),
    "staff": ((HIGH_TOTAL, 0.2), (MID_TOTAL, 0.15)),
}

WELCOME_DISCOUNT_RATE = 0.05
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT_AMOUNT = 50

LARGE_ORDER_TOTAL = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY_LARGE = 100
INTERNATIONAL_DELIVERY = 150


def _order_subtotal(items):
    total = 0
    for item in items:
        if not (item["quantity"] > 0 and item["price"] > 0):
            continue
        line = item["price"] * item["quantity"]
        if item["quantity"] >= BULK_QUANTITY:
            line = line - line * BULK_DISCOUNT_RATE
        total = total + line
    return total


def _apply_customer_discount(total, customer_type):
    try:
        tiers = CUSTOMER_DISCOUNTS.get(customer_type)
    except TypeError:
        return total
    if tiers is None:
        return total
    for threshold, rate in tiers:
        if total > threshold:
            return total - total * rate
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT_RATE
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0
    is_large_order = total > LARGE_ORDER_TOTAL
    if region == "national":
        return 0 if is_large_order else NATIONAL_DELIVERY
    return INTERNATIONAL_DELIVERY_LARGE if is_large_order else INTERNATIONAL_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    total = _order_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total = total + _delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
