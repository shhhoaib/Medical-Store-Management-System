import math
import random
from datetime import date, datetime, timedelta
from typing import Optional, Tuple


def format_currency(amount: float) -> str:
    try:
        val = float(amount)
        if val < 0:
            return f"-Rs. {abs(val):,.2f}"
        return f"Rs. {val:,.2f}"
    except (TypeError, ValueError):
        return "Rs. 0.00"


def format_date(date_obj: date, fmt: str = "%Y-%m-%d") -> str:
    if date_obj is None:
        return ""
    try:
        return date_obj.strftime(fmt)
    except (AttributeError, ValueError):
        return ""


def generate_invoice_number() -> str:
    now = datetime.now()
    date_part = now.strftime("%Y%m%d")
    serial = random.randint(1000, 9999)
    return f"INV-{date_part}-{serial}"


def generate_po_number() -> str:
    now = datetime.now()
    date_part = now.strftime("%Y%m%d")
    serial = random.randint(1000, 9999)
    return f"PO-{date_part}-{serial}"


def generate_barcode() -> str:
    digits = [random.randint(0, 9) for _ in range(12)]
    return "".join(str(d) for d in digits)


def calculate_age(birth_date: date) -> int:
    if birth_date is None:
        return 0
    today = date.today()
    try:
        birthday_passed = (today.month, today.day) >= (birth_date.month, birth_date.day)
        return today.year - birth_date.year - (0 if birthday_passed else 1)
    except (AttributeError, ValueError):
        return 0


def truncate_text(text: str, max_length: int = 50) -> str:
    if not isinstance(text, str):
        return ""
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def get_date_range(range_type: str) -> Tuple[date, date]:
    today = date.today()
    range_type = range_type.lower().strip()

    if range_type == "today":
        return today, today

    if range_type == "this_week":
        start = today - timedelta(days=today.weekday())
        return start, today

    if range_type == "this_month":
        start = today.replace(day=1)
        return start, today

    if range_type == "this_year":
        start = today.replace(month=1, day=1)
        return start, today

    return today, today


def parse_int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def parse_float(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return (0, 0, 0)
    try:
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return (r, g, b)
    except ValueError:
        return (0, 0, 0)


def extract_colors_from_image(image_path: str, num_colors: int = 3) -> list:
    try:
        from PIL import Image
        img = Image.open(image_path).convert("RGB")
        img = img.resize((100, 100))
        pixels = list(img.getdata())
        from collections import Counter
        color_counts = Counter(pixels)
        most_common = color_counts.most_common(num_colors + 5)
        def is_grayish(r, g, b):
            max_c = max(r, g, b)
            min_c = min(r, g, b)
            return (max_c - min_c) < 30 or (max_c < 60 and min_c > 190)
        vibrant = [(c, count) for c, count in most_common if not is_grayish(*c)]
        if not vibrant:
            vibrant = most_common[:num_colors]
        colors = []
        for c, _ in vibrant[:num_colors]:
            hex_color = "#{:02X}{:02X}{:02X}".format(*c)
            colors.append(hex_color)
        return colors
    except Exception:
        return ["#2563EB", "#0EA5E9", "#10B981"]


def hex_to_rgba(hex_color: str, alpha: float = 1.0) -> str:
    hex_color = hex_color.lstrip("#")
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def darken_color(hex_color: str, factor: float = 0.8) -> str:
    hex_color = hex_color.lstrip("#")
    r = int(int(hex_color[0:2], 16) * factor)
    g = int(int(hex_color[2:4], 16) * factor)
    b = int(int(hex_color[4:6], 16) * factor)
    return f"#{r:02X}{g:02X}{b:02X}"


def lighten_color(hex_color: str, factor: float = 1.2) -> str:
    hex_color = hex_color.lstrip("#")
    r = min(255, int(int(hex_color[0:2], 16) * factor))
    g = min(255, int(int(hex_color[2:4], 16) * factor))
    b = min(255, int(int(hex_color[4:6], 16) * factor))
    return f"#{r:02X}{g:02X}{b:02X}"


def is_light_color(hex_color: str) -> bool:
    hex_color = hex_color.lstrip("#")
    r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    return luminance > 0.5


class ChartColor:
    PRIMARY = "#4E79A7"
    SECONDARY = "#F28E2B"
    TERTIARY = "#E15759"
    QUATERNARY = "#76B7B2"
    QUINARY = "#59A14F"
    SENTARY = "#EDC948"
    SEPTENARY = "#B07AA1"
    OCTONARY = "#FF9DA7"

    CATEGORICAL = (
        "#4E79A7",
        "#F28E2B",
        "#E15759",
        "#76B7B2",
        "#59A14F",
        "#EDC948",
        "#B07AA1",
        "#FF9DA7",
        "#9C755F",
        "#BAB0AC",
    )

    DIVERGING = (
        "#4E79A7",
        "#F2834B",
        "#F28E2B",
        "#E15759",
        "#CD4A47",
    )

    SEQUENTIAL = (
        "#DEEBF7",
        "#C6DBEF",
        "#9ECAE1",
        "#6BAED6",
        "#4292C6",
        "#2171B5",
        "#084594",
    )

    @classmethod
    def from_list(cls, index: int):
        colors = cls.CATEGORICAL
        return colors[index % len(colors)]
