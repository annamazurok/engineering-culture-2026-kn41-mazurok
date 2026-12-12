"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

MID_TOTAL = 500
HIGH_TOTAL = 1000

REGULAR_HIGH_DISCOUNT = 0.1
REGULAR_MID_DISCOUNT = 0.05
VIP_HIGH_DISCOUNT = 0.15
VIP_MID_DISCOUNT = 0.1
STAFF_HIGH_DISCOUNT = 0.2
STAFF_MID_DISCOUNT = 0.15

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT = 50

FREE_DELIVERY_TOTAL = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY_LARGE = 100
INTERNATIONAL_DELIVERY = 150


CUSTOMER_DISCOUNTS = {
    "regular": (REGULAR_HIGH_DISCOUNT, REGULAR_MID_DISCOUNT),
    "vip": (VIP_HIGH_DISCOUNT, VIP_MID_DISCOUNT),
    "staff": (STAFF_HIGH_DISCOUNT, STAFF_MID_DISCOUNT),
}


def order_subtotal(items):
    total = 0
    for item in items:
        if item["quantity"] > 0:
            if item["price"] > 0:
                line = item["price"] * item["quantity"]
                if item["quantity"] >= BULK_QUANTITY:
                    line = line - line * BULK_DISCOUNT
                total = total + line
    return total


def apply_customer_discount(total, customer_type):
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total
    high_rate, mid_rate = rates
    if total > HIGH_TOTAL:
        return total - total * high_rate
    if total > MID_TOTAL:
        return total - total * mid_rate
    return total


def apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING":
        if total > SPRING_MIN_TOTAL:
            return total - SPRING_DISCOUNT
    return total


def delivery_cost(total, region):
    if region == "local":
        delivery = 0
    elif region == "national":
        if total > FREE_DELIVERY_TOTAL:
            delivery = 0
        else:
            delivery = NATIONAL_DELIVERY
    else:
        if total > FREE_DELIVERY_TOTAL:
            delivery = INTERNATIONAL_DELIVERY_LARGE
        else:
            delivery = INTERNATIONAL_DELIVERY
    return delivery


def calculate_order_total(items, customer_type, promo_code, region):
    total = order_subtotal(items)
    total = apply_customer_discount(total, customer_type)
    total = apply_promo(total, promo_code)
    total = total + delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
