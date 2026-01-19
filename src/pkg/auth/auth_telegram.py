import hmac
import hashlib
import base64
from urllib.parse import parse_qsl

# class AuthTelegram:
#     @staticmethod
def verify_telegram_init_data(init_data: str, bot_token: str) -> dict:
    """
    Проверка подписи Telegram Web App
    """
    parsed_data = dict(parse_qsl(init_data, strict_parsing=True))

    received_hash = parsed_data.pop("hash", None)
    if not received_hash:
        raise ValueError("Hash not found")

    data_check_string = "\n".join(
        f"{k}={v}" for k, v in sorted(parsed_data.items())
    )

    secret_key = hmac.new(
        key=b"WebAppData",
        msg=bot_token.encode(),
        digestmod=hashlib.sha256,
    ).digest()

    calculated_hash = hmac.new(
        secret_key,
        data_check_string.encode(),
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise ValueError("Invalid Telegram hash")

    return parsed_data