# import requests
# from django.conf import settings
#
#
# def send_telegram_message(chat_id, message):
#     params = {'chat_id': chat_id, 'text': message}
#     return requests.get(settings.TELEGRAM_BOT_URL + 'sendMessage', params=params).json()
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

# True — писать сообщения в лог (демо без доступа к Telegram),
# False — слать реально через API (работает там, где api.telegram.org доступен)
USE_FAKE_SENDER = True

PROXIES = {'https': 'http://127.0.0.1:ПОРТ'}  # не сделал локальный раочий сервер


def send_telegram_message(chat_id, message):
    if USE_FAKE_SENDER:
        logger.info('[FAKE TELEGRAM] chat_id=%s: %s', chat_id, message)
        return {'ok': True, 'fake': True}
    params = {'chat_id': chat_id, 'text': message}
    resp = requests.get(settings.TELEGRAM_BOT_URL + 'sendMessage',
                        params=params, proxies=PROXIES, timeout=10)
    return resp.json()
