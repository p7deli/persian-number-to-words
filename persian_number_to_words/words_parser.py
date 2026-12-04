import re
import unicodedata

from .constants import (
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


class NumberWordsFormatError(ValueError):
    """Raised when number words do not match the selected language format."""

    def __init__(self, input_words: str, lang: str, reason: str) -> None:
        self.input_words = input_words
        self.lang = lang
        self.reason = reason
        super().__init__(self._build_message())

    def _localized_reason(self) -> str:
        if self.reason.startswith("Unsupported word in number: "):
            word = self.reason.partition(": ")[2]
            return f"واژهٔ ناشناخته: «{word}»" if self.lang == "fa" else f"Unknown word: '{word}'"
        if self.reason.startswith("Expected a digit word after the decimal marker: "):
            word = self.reason.partition(": ")[2]
            return (
                f"بعد از جداکنندهٔ اعشار، واژهٔ رقم معتبر نیست: «{word}»"
                if self.lang == "fa"
                else f"Expected a digit word after the decimal marker, got: '{word}'"
            )

        reasons = {
            "No number words were provided": (
                "هیچ واژهٔ عددی وارد نشده است"
                if self.lang == "fa"
                else "No number words were provided"
            ),
            "A sign must be followed by number words": (
                "بعد از علامت منفی باید واژه‌های عددی بیاید"
                if self.lang == "fa"
                else "A negative sign must be followed by number words"
            ),
            "Only one decimal marker is supported": (
                "فقط یک جداکنندهٔ اعشار مجاز است"
                if self.lang == "fa"
                else "Only one decimal marker is supported"
            ),
            "A decimal marker must be followed by digit words": (
                "بعد از جداکنندهٔ اعشار، واژه‌های رقم را وارد کنید"
                if self.lang == "fa"
                else "Add digit words after the decimal marker"
            ),
            "A scale word must follow a non-zero number group": (
                "نام مرتبه باید بعد از یک گروه عددی غیرصفر بیاید"
                if self.lang == "fa"
                else "A scale word must follow a non-zero number group"
            ),
        }
        return reasons.get(self.reason, self.reason)

    def _build_message(self) -> str:
        if self.lang == "fa":
            return (
                "تبدیل حروف به عدد انجام نشد.\n"
                f"ورودی: «{self.input_words}»\n"
                f"دلیل: {self._localized_reason()}\n"
                "فرمت درست: واژه‌های عددی فارسی را با فاصله بنویسید؛ "
                "برای اتصال بخش‌ها «و»، برای اعشار «ممیز» و برای عدد منفی "  # noqa: RUF001
                "«منفی» را به‌کار ببرید.\n"
                "نمونهٔ درست: «صد و بیست و سه هزار و چهارصد و پنجاه و شش»\n"
                "نمونهٔ اعشاری: «یک ممیز صفر پنج»"
            )
        return (
            "Could not convert the number words.\n"
            f"Input: '{self.input_words}'\n"
            f"Reason: {self._localized_reason()}\n"
            "Correct format: use English number words separated by spaces; "
            "use 'point' for decimals "
            "and 'minus' for negative numbers.\n"
            "Valid example: 'one hundred twenty three thousand four hundred fifty six'\n"
            "Decimal example: 'one point zero five'"
        )


def _normalize_word(word: str) -> str:
    normalized = unicodedata.normalize("NFKC", word)
    normalized = normalized.replace("ي", "ی").replace("ك", "ک")
    normalized = normalized.replace("‌", " ").replace("-", " ")
    return " ".join(normalized.lower().split())


def _build_word_values(words: dict[int, str]) -> dict[str, int]:
    return {_normalize_word(word): value for value, word in words.items() if word}


def _parse_integer(tokens: list[str], lang: str) -> int:
    if lang == "fa":
        small_values = _build_word_values(ONES_FA)
        small_values.update(_build_word_values(TEENS_FA))
        small_values.update({_normalize_word(word): value * 10 for value, word in TENS_FA.items()})
        small_values.update(
            {_normalize_word(word): value * 100 for value, word in HUNDREDS_FA.items()}
        )
        scales = {
            _normalize_word(scale): 1000**index
            for index, scale in enumerate(SCALES_FA)
            if index and scale
        }
        conjunction = "و"
        zero_word = _normalize_word("صفر")
    else:
        small_values = _build_word_values(ONES_EN)
        small_values.update(_build_word_values(TEENS_EN))
        small_values.update({_normalize_word(word): value * 10 for value, word in TENS_EN.items()})
        scales = {
            _normalize_word(scale): 1000**index
            for index, scale in enumerate(SCALES_EN)
            if index and scale
        }
        conjunction = "and"
        zero_word = "zero"

    total = 0
    current = 0
    recognized = False

    for token in tokens:
        if token in (conjunction, "و" if lang == "en" else conjunction):
            continue
        if token == zero_word:
            recognized = True
            continue
        if token in small_values:
            current += small_values[token]
            recognized = True
            continue
        if lang == "en" and token == "hundred":
            current = (current or 1) * 100
            recognized = True
            continue
        if token in scales:
            if current == 0:
                raise ValueError("A scale word must follow a non-zero number group")
            total += current * scales[token]
            current = 0
            recognized = True
            continue
        fallback_scale = re.fullmatch(r"(?:10|۱۰)\^([0-9۰-۹]+)", token)  # noqa: RUF001
        if fallback_scale:
            if current == 0:
                raise ValueError("A scale word must follow a non-zero number group")
            exponent_text = fallback_scale.group(1).translate(
                str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")
            )
            total += current * (10 ** int(exponent_text))
            current = 0
            recognized = True
            continue
        raise ValueError(f"Unsupported word in number: {token}")

    if not recognized:
        raise ValueError("No number words were provided")
    return total + current


def _parse_words(words: str, lang: str) -> str:
    normalized = _normalize_word(words.strip())
    if not normalized:
        raise ValueError("No number words were provided")

    tokens = normalized.split()
    negative_words = {"منفی"} if lang == "fa" else {"minus", "negative"}
    negative = tokens[0] in negative_words
    if negative:
        tokens = tokens[1:]
        if not tokens:
            raise ValueError("A sign must be followed by number words")

    decimal_marker = "ممیز" if lang == "fa" else "point"
    if tokens.count(decimal_marker) > 1:
        raise ValueError("Only one decimal marker is supported")

    if decimal_marker in tokens:
        marker_index = tokens.index(decimal_marker)
        integer_tokens = tokens[:marker_index]
        fractional_tokens = tokens[marker_index + 1 :]
        if not fractional_tokens:
            raise ValueError("A decimal marker must be followed by digit words")
        integer_value = _parse_integer(integer_tokens, lang) if integer_tokens else 0
        digit_words = _build_word_values(ONES_FA) if lang == "fa" else _build_word_values(ONES_EN)
        zero_word = _normalize_word("صفر") if lang == "fa" else "zero"
        conjunction = "و" if lang == "fa" else "and"
        fractional_digits = []
        for token in fractional_tokens:
            if token == conjunction:
                continue
            if token == zero_word:
                fractional_digits.append("0")
            elif token in digit_words and 1 <= digit_words[token] <= 9:
                fractional_digits.append(str(digit_words[token]))
            else:
                raise ValueError(f"Expected a digit word after the decimal marker: {token}")
        if not fractional_digits:
            raise ValueError("A decimal marker must be followed by digit words")
        result = f"{integer_value:,}.{''.join(fractional_digits)}"
    else:
        integer_value = _parse_integer(tokens, lang)
        result = f"{integer_value:,}"

    if negative:
        result = f"-{result}"
    return result


def words_to_number(
    words: str,
    lang: str = "fa",
    currency: str | None = None,
    show_currency: bool = True,
) -> str:
    """Convert supported Persian or English number words to a formatted numeral."""
    if not isinstance(words, str):
        raise TypeError("words must be a string")
    if lang not in ("fa", "en"):
        raise ValueError("lang must be 'fa' or 'en'")

    try:
        formatted = _parse_words(words, lang)
    except ValueError as error:
        raise NumberWordsFormatError(words, lang, str(error)) from error
    return f"{formatted} {currency}" if currency and show_currency else formatted
