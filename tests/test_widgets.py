import tkinter as tk

import pytest

from persian_number_to_words.widgets import NumberToWordsWidget, WordsToNumberWidget


@pytest.fixture
def tk_root():
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk display is unavailable: {error}")
    root.withdraw()
    yield root
    root.destroy()


def test_number_to_words_widget_honors_currency_visibility(tk_root):
    widget = NumberToWordsWidget(
        tk_root,
        lang="fa",
        currency="تومان",
        show_currency=False,
        accent_color="#125B66",
        font_family="Segoe UI",
        style_prefix="ForwardTest",
    )
    widget.pack(fill="both", expand=True)
    widget.input_var.set("123")

    result = widget.convert()

    assert result.formatted == "123"
    assert result.currency == "تومان"
    assert result.words == "صد و بیست و سه"
    assert "تومان" not in widget.output_text.get("1.0", "end-1c")


def test_words_to_number_widget_renders_result_and_error(tk_root):
    widget = WordsToNumberWidget(
        tk_root,
        lang="fa",
        currency="ریال",
        show_currency=True,
        style_prefix="ReverseTest",
    )
    widget.pack(fill="both", expand=True)
    widget.input_var.set("صد و بیست و سه")

    assert widget.convert() == "123 ریال"
    assert widget.output_text.get("1.0", "end-1c") == "123 ریال"

    widget.input_var.set("صد و اشتباه")
    assert widget.convert() is None
    assert "فرمت درست" in widget.output_text.get("1.0", "end-1c")


def test_language_and_mode_controls_refresh_the_widget(tk_root):
    widget = NumberToWordsWidget(tk_root, lang="fa", style_prefix="ControlsTest")
    widget.pack(fill="both", expand=True)

    widget.language_combo.set("انگلیسی")
    widget.language_combo.event_generate("<<ComboboxSelected>>")
    tk_root.update_idletasks()
    assert widget.lang == "en"
    assert widget.input_entry.cget("justify") == tk.LEFT
    assert widget._title_label.cget("text") == "Number to words"

    widget.financial_mode_button.invoke()
    assert widget.mode == "financial"
