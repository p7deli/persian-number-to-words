from decimal import Decimal, ROUND_HALF_UP
from typing import Union, Literal, Optional
from .models import NumberResult
from .utils import normalize_input, format_number
from .constants import *

LangType = Literal["fa", "en"]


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
        return f"۱۰^{index * 3}"
    return f"10^{index * 3}"


def number_to_words(
    number: Union[int, float, str],
    lang: LangType = "fa",
    currency: Optional[str] = None,
    mode: Literal["normal", "financial"] = "normal",
    show_currency: bool = True,
) -> NumberResult:

    number = normalize_input(number)
    formatted = format_number(number)

    negative = False
    if number < 0:
        negative = True
        number = abs(number)

    integer_part = int(number)
    number_text = format(number, "f") if isinstance(number, Decimal) else str(number)
    _, _, decimal_text = number_text.partition(".")
    has_decimal = bool(decimal_text and int(decimal_text) != 0)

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

    if mode == "financial" and has_decimal:
        if isinstance(number, Decimal):
            decimal_value = int(((number - int(number)) * 100).to_integral_value(rounding=ROUND_HALF_UP))
        else:
            decimal_value = int(round((number - int(number)) * 100))

        decimal_words = _three_digit_to_words(decimal_value, lang)
        currency_text = f" {currency}" if currency and show_currency else ""
        if lang == "fa":
            words = f"{words}{currency_text} و {decimal_words} ریال"
        else:
            words = f"{words}{currency_text} and {decimal_words} cents"
    else:
        if has_decimal:
            if lang == "fa":
                decimal_words = " ".join(
                    "صفر" if int(d) == 0 else ONES_FA[int(d)]
                    for d in decimal_text
                )
                words += f" ممیز {decimal_words}"
            else:
                decimal_words = " ".join(
                    "zero" if int(d) == 0 else ONES_EN[int(d)]
                    for d in decimal_text
                )
                words += f" point {decimal_words}"

    if currency and mode != "financial" and show_currency:
        words += f" {currency}"

    if negative:
        words = ("منفی " if lang=="fa" else "minus ") + words

    return NumberResult(
        formatted=formatted,
        words=words.strip(),
        language=lang,
        currency=currency,
    )
