from yookassa import Configuration, Payment
from django.conf import settings


Configuration.account_id = settings.YOOKASSA_SHOP_ID
Configuration.api_key = settings.YOOKASSA_SECRET_KEY


def create_yookassa_payment(payment):
    """Создаёт платёж и возвращает его id и ссылку на оплату."""
    result = Payment.create({
        'amount': {'value': f'{payment.amount}.00', 'currency': 'RUB'},
        'confirmation': {'type': 'redirect'},
        'capture': True,
        'description': 'Оплата курса' if payment.paid_course else 'Оплата урока',
    })
    return result.id, result.confirmation.confirmation_url


def get_payment_status(payment_id):
    return str(Payment.find_one(payment_id).status)  # 'pending', 'succeeded', 'canceled'
