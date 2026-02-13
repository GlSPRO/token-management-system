import json
import logging
from urllib import request
from urllib.error import URLError

from .models import Issuer

logger = logging.getLogger(__name__)


def get_primary_issuer():
    issuer = Issuer.objects.order_by('id').first()
    if issuer is None:
        issuer = Issuer.objects.create(name='Primary Issuer')
    return issuer


def send_telegram_message(bot_token, chat_id, text):
    if not bot_token or not chat_id:
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = json.dumps({
        'chat_id': str(chat_id),
        'text': text,
    }).encode('utf-8')
    req = request.Request(
        url=url,
        data=payload,
        headers={'Content-Type': 'application/json'},
        method='POST',
    )
    try:
        with request.urlopen(req, timeout=8) as resp:
            return 200 <= resp.status < 300
    except URLError as exc:
        logger.warning('Telegram message send failed: %s', exc)
        return False

