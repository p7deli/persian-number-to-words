import json
from decimal import Decimal

import pytest

from persian_number_to_words import (
    InvalidNumberError,
    NumberWordsFormatError,
    number_to_words,
    words_to_number,
)


@pytest.mark.parametrize(
    ("value", "language", "formatted", "words"),
    [
        (0, "fa", "0", "صفر"),
        (123, "fa", "123", "صد و بیست و سه"),
        (123456, "en", "123,456", "one hundred twenty three thousand four hundred fifty six"),
        ("۰۱۲۳", "fa", "123", "صد و بیست و سه"),
        ("١٢٣٤", "en", "1,234", "one thousand two hundred thirty four"),
        ("1,234,567", "fa", "1,234,567", "یک میلیون و دویست و سی و چهار هزار و پانصد و شصت و هفت"),
        (" -2500 ", "fa", "-2,500", "منفی دو هزار و پانصد"),
        (
            "1,234.56",
            "en",
            "1,234.56",
            "one thousand two hundred thirty four point five six",
        ),
    ],
)
def test_basic_boundary_and_digit_variants(value, language, formatted, words):
    result = number_to_words(value, lang=language)
    assert result.formatted == formatted
    assert result.words == words


@pytest.mark.parametrize(
    "value", ["", "  ", "1 2", "12abc", "1.2.3", "--5", ".", "NaN", "Infinity"]
)
def test_malformed_numeric_strings_are_rejected(value):
    with pytest.raises(InvalidNumberError):
        number_to_words(value)


@pytest.mark.parametrize("value", [True, None, [], object(), complex(1, 2)])
def test_invalid_numeric_types_are_rejected(value):
    with pytest.raises(TypeError):
        number_to_words(value)


def test_nan_and_infinity_decimal_are_rejected():
    with pytest.raises(InvalidNumberError):
        number_to_words(Decimal("NaN"))
    with pytest.raises(InvalidNumberError):
        number_to_words(Decimal("Infinity"))


@pytest.mark.parametrize("language", ["fr", "", None])
def test_invalid_language_is_rejected(language):
    with pytest.raises(ValueError, match="lang"):
        number_to_words(100, lang=language)


@pytest.mark.parametrize("mode", ["gross", "", None])
def test_invalid_mode_is_rejected(mode):
    with pytest.raises(ValueError, match="mode"):
        number_to_words(100, mode=mode)


def test_financial_round_half_up_and_integer_carry():
    assert number_to_words("1.994", mode="financial").formatted == "1.99"
    assert number_to_words("1.995", mode="financial").formatted == "2.00"
    assert number_to_words("1.999", mode="financial").formatted == "2.00"
    assert number_to_words("999.999", lang="en", mode="financial").formatted == "1,000.00"


def test_financial_words_use_correct_subunits_and_carry():
    result = number_to_words("1.999", lang="fa", mode="financial", currency="تومان")
    assert result.words == "دو تومان"

    english = number_to_words("12500.75", lang="en", mode="financial", currency="dollars")
    assert english.words == "twelve thousand five hundred dollars and seventy five cents"


def test_large_named_scale_and_reverse_round_trip():
    value = 10**24
    result = number_to_words(value)
    assert "سپتیلیون" in result.words
    assert words_to_number(result.words, lang="fa") == "1,000,000,000,000,000,000,000,000"


def test_fallback_after_named_scale_is_predictable():
    value = 10**30
    result = number_to_words(value)
    assert "۱۰^30" not in result.words  # noqa: RUF001


def test_reverse_persian_and_english_basic_and_hyphenated():
    assert words_to_number("صد و بیست و سه هزار و چهارصد و پنجاه و شش", "fa") == "123,456"
    assert words_to_number("one hundred and twenty-three", "en") == "123"
    assert (
        words_to_number("minus one thousand two hundred and three point zero five", "en")
        == "-1,203.05"
    )


def test_reverse_rejects_unknown_or_malformed_words():
    with pytest.raises(NumberWordsFormatError):
        words_to_number("صد و اشتباه", "fa")
    with pytest.raises(NumberWordsFormatError):
        words_to_number("one hundred blargh", "en")
    with pytest.raises(NumberWordsFormatError):
        words_to_number("یک ممیز", "fa")


def test_symbolic_scale_reverse_round_trip():
    scale_text = "یک " + "۱۰^66"  # noqa: RUF001
    assert words_to_number(scale_text, lang="fa") == number_to_words(10**66, lang="fa").formatted


def test_reverse_rejects_multiple_decimal_markers_and_sign_only():
    with pytest.raises(NumberWordsFormatError):
        words_to_number("یک ممیز دو ممیز سه", lang="fa")
    with pytest.raises(NumberWordsFormatError):
        words_to_number("منفی", lang="fa")


def test_json_and_save_preserve_persian(tmp_path):
    result = number_to_words("۱۲۳", lang="fa")
    payload = json.loads(result.to_json())
    assert payload == result.to_dict()
    assert "\\u" not in result.to_json()

    destination = tmp_path / "nested" / "result.json"
    result.save(destination)
    assert json.loads(destination.read_text(encoding="utf-8")) == payload


def test_integer_financial_and_hidden_currency_paths():
    persian = number_to_words(5000, lang="fa", mode="financial", currency="تومان")
    assert persian.formatted == "5,000.00"
    assert persian.words == "پنج هزار تومان"

    hidden = number_to_words(
        5000,
        lang="en",
        mode="financial",
        currency="dollars",
        show_currency=False,
    )
    assert hidden.words == "five thousand"


def test_float_decimal_and_json_validation():
    assert number_to_words(12.5, lang="en").formatted == "12.5"
    assert number_to_words(Decimal("12.50"), lang="en").formatted == "12.50"

    with pytest.raises(InvalidNumberError):
        number_to_words(float("nan"))
    with pytest.raises(InvalidNumberError):
        number_to_words(float("inf"))

    result = number_to_words(123)
    with pytest.raises(ValueError):
        result.to_json(indent=-1)


def test_reverse_scale_fallback_and_zero():
    assert words_to_number("صفر", lang="fa") == "0"
    assert words_to_number("zero", lang="en") == "0"
