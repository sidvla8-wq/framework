# import stripe
# from django.conf import settings
#
# stripe.api_key = settings.STRIPE_API_KEY
#
#
# def create_stripe_product(payment):
#     """Создаёт продукт в Stripe. Название — имя оплаченного курса или урока."""
#     name = payment.paid_course.name if payment.paid_course else payment.paid_lesson.name
#     product = stripe.Product.create(name=name)
#     return product.id
#
#
# def create_stripe_price(payment, product_id):
#     """Создаёт цену. Важно: unit_amount передаётся в копейках, поэтому умножаем на 100."""
#     price = stripe.Price.create(
#         currency='rub',
#         unit_amount=payment.amount * 100,
#         product=product_id,
#     )
#     return price.id
#
#
# def create_stripe_checkout_session(payment, price_id):
#     """Создаёт сессию оплаты, возвращает её id и ссылку на оплату."""
#     session = stripe.checkout.Session.create(
#         success_url='http://127.0.0.1:8000/',
#         cancel_url='http://127.0.0.1:8000/',
#         line_items=[{'price': price_id, 'quantity': 1}],
#         mode='payment',
#     )
#     return session.id, session.url
#
#
# def retrieve_stripe_session(session_id):
#     """Дополнительная функция: статус сессии по её id (для доп. задания)."""
#     session = stripe.checkout.Session.retrieve(session_id)
#     return session.payment_status  # 'paid' или 'unpaid'
#
# def get_payment_link(payment):
#     """Единая точка входа: если ключ Stripe есть — работает настоящая интеграция,
#     если нет — возвращает тестовые данные, чтобы проект был проверяемым."""
#     if not settings.STRIPE_API_KEY:
#         payment.status = 'test_mode'
#         return f'test-session-{payment.pk}', f'http://127.0.0.1:8000/fake-pay/{payment.pk}/'
#     product_id = create_stripe_product(payment)
#     price_id = create_stripe_price(payment, product_id)
#     return create_stripe_checkout_session(payment, price_id)

import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_API_KEY


def create_stripe_product(course):
    """Создаёт продукт в Stripe и возвращает его id."""
    product = stripe.Product.create(name=course.title)
    return product.id


def create_stripe_price(amount, product_id):
    """Создаёт цену в Stripe для продукта. Сумма приходит в копейках."""
    price = stripe.Price.create(
        currency='rub',
        unit_amount=amount,
        product=product_id,
    )
    return price.id


def create_checkout_session(payment):
    """Создаёт сессию оплаты и возвращает ссылку на оплату."""
    session = stripe.checkout.Session.create(
        line_items=[{'price': payment.stripe_price_id, 'quantity': 1}],
        mode='payment',
        success_url='http://localhost:8000/api/payments/success/',
        cancel_url='http://localhost:8000/api/payments/cancel/',
    )
    return session


def retrieve_checkout_session(session_id: str):
    """Получает Checkout Session из Stripe по её id (для проверки статуса оплаты)."""
    import stripe
    return stripe.checkout.Session.retrieve(session_id)
