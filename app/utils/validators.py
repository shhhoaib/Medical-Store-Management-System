import re
from typing import Tuple


EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
PHONE_REGEX = re.compile(r"^\d{10,15}$")
USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_]{3,50}$")
DATE_REGEX = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")
BARCODE_REGEX = re.compile(r"^\d{12}$")

HTML_TAG_RE = re.compile(r"<[^>]*>")


def validate_email(email: str) -> bool:
    if not isinstance(email, str):
        return False
    return bool(EMAIL_REGEX.match(email.strip()))


def validate_phone(phone: str) -> bool:
    if not isinstance(phone, str):
        return False
    cleaned = re.sub(r"[\s\-\(\)\+]", "", phone)
    return bool(PHONE_REGEX.match(cleaned))


def validate_username(username: str) -> bool:
    if not isinstance(username, str):
        return False
    return bool(USERNAME_REGEX.match(username.strip()))


def validate_password(password: str) -> Tuple[bool, str]:
    if not isinstance(password, str):
        return False, "Password must be a string."
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-\\[\]`~;'+=/]", password):
        return False, "Password must contain at least one special character."
    return True, ""


def validate_price(price: float) -> bool:
    try:
        val = float(price)
        return val >= 0
    except (TypeError, ValueError):
        return False


def validate_quantity(qty: int) -> bool:
    try:
        val = int(qty)
        return val >= 0
    except (TypeError, ValueError):
        return False


def validate_date(date_str: str) -> bool:
    if not isinstance(date_str, str):
        return False
    return bool(DATE_REGEX.match(date_str.strip()))


def sanitize_input(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = HTML_TAG_RE.sub("", text)
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    text = text.replace('"', "&quot;")
    text = text.replace("'", "&#x27;")
    text = text.replace("/", "&#x2F;")
    return text


def is_valid_barcode(barcode: str) -> bool:
    if not isinstance(barcode, str):
        return False
    return bool(BARCODE_REGEX.match(barcode.strip()))
