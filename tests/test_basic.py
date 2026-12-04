import json
import sys

import pytest

from persian_number_to_words import (
    NumberWordsFormatError,
    number_to_words,
    words_to_number,
)
from persian_number_to_words.cli import main


def test_simple():
    result = number_to_words(123)
    assert "صد" in result.words


def test_zero():
    result = number_to_words(0)
    assert result.words == "صفر"


def test_english_output():
    result = number_to_words(123, lang="en")
    assert result.words == "one hundred twenty three"
    assert result.language == "en"


def test_json_output_preserves_persian_text():
    result = number_to_words(123)
    serialized = result.to_json()

    assert json.loads(serialized) == result.to_dict()
    assert "\\u" not in serialized


def test_save_writes_utf8_json(tmp_path):
    result = number_to_words(123)
    output = tmp_path / "result.json"

    result.save(output)

    assert json.loads(output.read_text(encoding="utf-8")) == result.to_dict()


def test_cli_can_save_selected_language_as_json(tmp_path, monkeypatch, capsys):
    output = tmp_path / "result.json"
    monkeypatch.setattr(
        sys,
        "argv",
        ["pnum", "123", "--lang", "en", "--format", "json", "--save", str(output)],
    )

    main()

    printed = json.loads(capsys.readouterr().out)
    assert printed["words"] == "one hundred twenty three"
    assert json.loads(output.read_text(encoding="utf-8")) == printed


@pytest.mark.parametrize(
    ("currency_display", "currency_is_visible"),
    [("show", True), ("hide", False)],
)
def test_cli_currency_display_for_number_to_words(
    currency_display,
    currency_is_visible,
    monkeypatch,
    capsys,
):
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "pnum",
            "123456",
            "--lang",
            "fa",
            "--currency",
            "تومان",
            "--currency-display",
            currency_display,
        ],
    )

    main()

    output = capsys.readouterr().out
    assert ("تومان" in output) is currency_is_visible


def test_words_to_number_persian():
    words = "صد و بیست و سه هزار و چهارصد و پنجاه و شش"

    assert words_to_number(words, lang="fa") == "123,456"


def test_words_to_number_english():
    words = "one hundred and twenty three thousand four hundred fifty six"

    assert words_to_number(words, lang="en") == "123,456"


def test_words_to_number_appends_selected_currency():
    words = "صد و بیست و سه هزار و چهارصد و پنجاه و شش"

    assert words_to_number(words, lang="fa", currency="تومان") == "123,456 تومان"
    assert words_to_number(words, lang="fa", currency="ریال") == "123,456 ریال"


def test_currency_display_can_be_hidden_without_losing_metadata():
    result = number_to_words(5000, currency="تومان", show_currency=False)
    words = "پنج هزار"

    assert result.words == "پنج هزار"
    assert result.currency == "تومان"
    assert words_to_number(words, currency="تومان", show_currency=False) == "5,000"


def test_financial_currency_can_be_hidden_while_fraction_unit_remains():
    result = number_to_words(
        "12500.75",
        lang="en",
        currency="dollars",
        mode="financial",
        show_currency=False,
    )

    assert result.words == "twelve thousand five hundred and seventy five cents"
    assert result.currency == "dollars"


def test_words_to_number_preserves_decimal_zero_and_negative_sign():
    assert words_to_number("منفی یک هزار و دویست و سه ممیز صفر پنج") == "-1,203.05"
    assert (
        words_to_number("minus one thousand two hundred three point zero five", lang="en")
        == "-1,203.05"
    )


def test_number_words_decimal_round_trip_preserves_zero():
    for lang in ("fa", "en"):
        result = number_to_words("1203.05", lang=lang)
        assert words_to_number(result.words, lang=lang) == "1,203.05"


def test_cli_can_parse_words_and_save_json(tmp_path, monkeypatch, capsys):
    output = tmp_path / "parsed.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "pnum",
            "صد و بیست و سه",
            "--from-words",
            "--lang",
            "fa",
            "--currency",
            "تومان",
            "--currency-display",
            "hide",
            "--save",
            str(output),
        ],
    )

    main()

    assert capsys.readouterr().out.strip() == "123"
    saved = json.loads(output.read_text(encoding="utf-8"))
    assert saved["formatted"] == "123"
    assert saved["language"] == "fa"
    assert saved["currency"] == "تومان"
    assert saved["currency_display"] == "hide"


def test_words_to_number_rejects_unknown_words():
    with pytest.raises(NumberWordsFormatError) as error:
        words_to_number("صد و اشتباه", lang="fa")

    message = str(error.value)
    assert "واژهٔ ناشناخته: «اشتباه»" in message
    assert "فرمت درست" in message
    assert "نمونهٔ درست" in message


def test_english_parse_error_shows_correct_format():
    with pytest.raises(NumberWordsFormatError) as error:
        words_to_number("one hundred blargh", lang="en")

    message = str(error.value)
    assert "Unknown word: 'blargh'" in message
    assert "Correct format" in message
    assert "Valid example" in message


def test_cli_displays_parse_guidance_without_traceback(monkeypatch, capsys):
    monkeypatch.setattr(
        sys,
        "argv",
        ["pnum", "صد و اشتباه", "--from-words", "--lang", "fa"],
    )

    with pytest.raises(SystemExit) as error:
        main()

    assert error.value.code == 2
    output = capsys.readouterr().err
    assert "فرمت درست" in output
    assert "نمونهٔ درست" in output
    assert "Traceback" not in output
