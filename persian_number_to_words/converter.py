from decimal import ROUND_HALF_UP, Decimal
from typing import Literal

from .constants import (
    HUNDREDS_EN,
    HUNDREDS_FA,
    ONES_EN,
    ONES_FA,
    SCALES_EN,
    SCALES_FA,
    TEENS_EN,
    TEENS_FA,
    TENS_EN,
    TENS_FA,
)
from .models import NumberResult
from .utils import format_number, normalize_input

LangType = Literal["fa", "en"]
ModeType = Literal["normal", "financial"]


def _three_digit_to_words(n: int, lang: LangType):
    if lang == "fa":
        ONES, TEENS, TENS, HUNDREDS = ONES_FA, TEENS_FA, TENS_FA, HUNDREDS_FA
        joiner = " و "
    else:
        ONES, TEENS, TENS, HUNDREDS = ONES_EN, TEENS_EN, TENS_EN, HUNDREDS_EN
        joiner = " "

    words = []
    hundreds = n // 100
    tens_units = n % 100

    if hundreds:
        words.append(HUNDREDS[hundreds])

    if 10 <= tens_units <= 19:
        words.append(TEENS[tens_units])
    else:
        tens = tens_units // 10
        units = tens_units % 10
        if tens:
            words.append(TENS[tens])
        if units:
            words.append(ONES[units])

    return joiner.join(words)


def _get_scale_name(index: int, lang: LangType):
    SCALES = SCALES_FA if lang == "fa" else SCALES_EN
    if index < len(SCALES):
        return SCALES[index]

    if lang == "fa":
        return f"۱۰^{index * 3}"  # noqa: RUF001
    return f"10^{index * 3}"


def number_to_words(
    number: int | float | str | Decimal,
    lang: LangType = "fa",
    currency: str | None = None,
    mode: ModeType = "normal",
    show_currency: bool = True,
) -> NumberResult:
    """Convert a finite number to Persian or English words."""
    if lang not in ("fa", "en"):
        raise ValueError("lang must be 'fa' or 'en'")
    if mode not in ("normal", "financial"):
        raise ValueError("mode must be 'normal' or 'financial'")
    if not isinstance(show_currency, bool):
        raise TypeError("show_currency must be a boolean")
    if currency is not None and not isinstance(currency, str):
        raise TypeError("currency must be a string or None")

    normalized = normalize_input(number)

    negative = normalized < 0
    absolute = abs(normalized)

    if mode == "financial":
        if not isinstance(absolute, Decimal):
            absolute = Decimal(str(absolute))
        rounded = absolute.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        formatted = format_number(rounded)
        integer_part = int(rounded)
        cents = int((rounded - Decimal(integer_part)) * 100)
    else:
        formatted = format_number(normalized)
        integer_part = int(absolute)
        cents = 0

    joiner = " و " if lang == "fa" else " "
    parts = []
    scale_index = 0

    while integer_part > 0:
        chunk = integer_part % 1000
        if chunk:
            words = _three_digit_to_words(chunk, lang)
            scale = _get_scale_name(scale_index, lang)
            parts.append(f"{words} {scale}".strip())
        integer_part //= 1000
        scale_index += 1

    words = joiner.join(reversed(parts)) if parts else ("صفر" if lang == "fa" else "zero")

    if mode == "financial":
        fractional_words = _three_digit_to_words(cents, lang)
        if lang == "fa":
            if cents:
                currency_text = f" {currency}" if currency and show_currency else ""
                words = f"{words}{currency_text} و {fractional_words} ریال"
            else:
                if currency and show_currency:
                    words = f"{words} {currency}"
        else:
            if cents:
                currency_text = f" {currency}" if currency and show_currency else ""
                words = f"{words}{currency_text} and {fractional_words} cents"
            else:
                if currency and show_currency:
                    words = f"{words} {currency}"
    else:
        decimal_text = (
            format(normalized, "f").partition(".")[2] if isinstance(normalized, Decimal) else ""
        )
        if decimal_text:
            if lang == "fa":
                decimal_words = " ".join(
                    "صفر" if int(digit) == 0 else ONES_FA[int(digit)] for digit in decimal_text
                )
                words += f" ممیز {decimal_words}"
            else:
                decimal_words = " ".join(
                    "zero" if int(digit) == 0 else ONES_EN[int(digit)] for digit in decimal_text
                )
                words += f" point {decimal_words}"

        if currency and show_currency:
            words += f" {currency}"

    if negative:
        words = ("منفی " if lang == "fa" else "minus ") + words

    return NumberResult(
        formatted=formatted,
        words=words.strip(),
        language=lang,
        currency=currency,
    )
