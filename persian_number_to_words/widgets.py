import tkinter as tk
from collections.abc import Callable
from tkinter import ttk
from typing import Any

from .converter import number_to_words
from .words_parser import NumberWordsFormatError, words_to_number

_TEXT = {
    "fa": {
        "eyebrow": "ابزار تبدیل عدد",
        "language": "زبان",
        "currency": "واحد پول",
        "show_currency": "نمایش واحد پول",
        "mode": "حالت",
        "normal": "عادی",
        "financial": "مالی",
        "convert": "تبدیل",
        "clear": "پاک‌کردن",
        "copy": "کپی خروجی",
        "output": "خروجی",
        "success": "تبدیل انجام شد",
        "copied": "خروجی کپی شد",
        "empty": "یک مقدار وارد کنید تا تبدیل آغاز شود.",
        "invalid": "مقدار ورودی معتبر نیست.",
        "forward_title": "تبدیل عدد به حروف",
        "forward_description": "عدد را وارد کنید و زبان و قالب خروجی را انتخاب کنید.",
        "forward_input": "عدد ورودی",
        "reverse_title": "تبدیل حروف به عدد",
        "reverse_description": "عبارت عددی را وارد کنید تا به عدد قالب‌بندی‌شده تبدیل شود.",
        "reverse_input": "حروف عددی",
    },
    "en": {
        "eyebrow": "NUMBER CONVERSION",
        "language": "Language",
        "currency": "Currency",
        "show_currency": "Show currency",
        "mode": "Mode",
        "normal": "Normal",
        "financial": "Financial",
        "convert": "Convert",
        "clear": "Clear",
        "copy": "Copy output",
        "output": "Output",
        "success": "Conversion complete",
        "copied": "Output copied",
        "empty": "Enter a value to start the conversion.",
        "invalid": "Enter a valid value.",
        "forward_title": "Number to words",
        "forward_description": "Enter a number and choose the language and output options.",
        "forward_input": "Number",
        "reverse_title": "Words to number",
        "reverse_description": "Enter number words to get a formatted numeral.",
        "reverse_input": "Number words",
    },
}


class _ConversionWidget(ttk.Frame):
    _direction = "forward"
    _supports_financial_mode = False

    def __init__(
        self,
        master,
        *,
        lang: str = "fa",
        currency: str | None = None,
        show_currency: bool = True,
        mode: str = "normal",
        accent_color: str = "#087F8C",
        background: str = "#F3F7F7",
        surface_color: str = "#E8F0EF",
        foreground: str = "#17323B",
        muted_color: str = "#62777D",
        font_family: str = "Segoe UI",
        font_size: int = 10,
        style_prefix: str = "PNum",
        on_result: Callable[[Any], None] | None = None,
        **kwargs,
    ) -> None:
        if lang not in ("fa", "en"):
            raise ValueError("lang must be 'fa' or 'en'")
        if mode not in ("normal", "financial"):
            raise ValueError("mode must be 'normal' or 'financial'")
        if not style_prefix or any(character.isspace() for character in style_prefix):
            raise ValueError("style_prefix must be a non-empty name without spaces")

        self.lang = lang
        self.currency = currency or ""
        self.show_currency = bool(show_currency)
        self.mode = mode
        self.on_result = on_result
        self._background = background
        self._surface_color = surface_color
        self._foreground = foreground
        self._muted_color = muted_color
        self._accent_color = accent_color
        self._font_family = font_family
        self._font_size = font_size
        self._style_prefix = style_prefix

        frame_style = kwargs.pop("style", f"{style_prefix}.TFrame")
        super().__init__(master, style=frame_style, **kwargs)

        self.language_var = tk.StringVar(self, value=lang)
        self.currency_var = tk.StringVar(self, value=self.currency)
        self.show_currency_var = tk.BooleanVar(self, value=self.show_currency)
        self.mode_var = tk.StringVar(self, value=mode)
        self._language_display_var = tk.StringVar(self)
        self._mode_display_var = tk.StringVar(self)
        self.input_var = tk.StringVar(self)

        self._configure_styles()
        self._build_layout()
        self._refresh_labels()

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        prefix = self._style_prefix
        style.configure(f"{prefix}.TFrame", background=self._background)
        style.configure(
            f"{prefix}.Surface.TFrame",
            background=self._surface_color,
            relief="flat",
            borderwidth=0,
        )
        style.configure(
            f"{prefix}.TLabel",
            background=self._background,
            foreground=self._foreground,
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.Title.TLabel",
            background=self._background,
            foreground=self._foreground,
            font=(self._font_family, self._font_size + 5, "bold"),
        )
        style.configure(
            f"{prefix}.Eyebrow.TLabel",
            background=self._background,
            foreground=self._accent_color,
            font=(self._font_family, max(8, self._font_size - 1), "bold"),
        )
        style.configure(
            f"{prefix}.Settings.TLabel",
            background=self._surface_color,
            foreground=self._foreground,
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.Muted.TLabel",
            background=self._background,
            foreground=self._muted_color,
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.Error.TLabel",
            background=self._background,
            foreground="#B42318",
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.Success.TLabel",
            background=self._background,
            foreground="#16794B",
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.TEntry",
            padding=(10, 8),
            font=(self._font_family, self._font_size + 1),
        )
        style.configure(
            f"{prefix}.TCombobox",
            padding=(7, 5),
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.TCheckbutton",
            background=self._background,
            foreground=self._foreground,
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.Settings.TCheckbutton",
            background=self._surface_color,
            foreground=self._foreground,
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.TButton",
            padding=(12, 8),
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.Accent.TButton",
            padding=(14, 8),
            foreground="#FFFFFF",
            background=self._accent_color,
            font=(self._font_family, self._font_size, "bold"),
        )
        style.map(
            f"{prefix}.Accent.TButton",
            background=[("pressed", "#075E66"), ("active", "#066C75")],
        )
        style.configure(
            f"{prefix}.Segment.TButton",
            padding=(12, 7),
            foreground=self._foreground,
            background=self._surface_color,
            font=(self._font_family, self._font_size),
        )
        style.configure(
            f"{prefix}.SegmentSelected.TButton",
            padding=(12, 7),
            foreground="#FFFFFF",
            background=self._accent_color,
            font=(self._font_family, self._font_size, "bold"),
        )
        style.map(
            f"{prefix}.SegmentSelected.TButton",
            background=[("active", "#066C75")],
        )

    def _build_layout(self) -> None:
        prefix = self._style_prefix
        self.columnconfigure(0, weight=1)
        self._body = ttk.Frame(self, style=f"{prefix}.TFrame", padding=(24, 22))
        self._body.grid(row=0, column=0, sticky="nsew")
        self._body.columnconfigure(0, weight=1)
        self._body.rowconfigure(7, weight=1)

        self._header = ttk.Frame(self._body, style=f"{prefix}.TFrame")
        self._header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        self._header.columnconfigure(0, weight=1)
        self._accent_rule = tk.Frame(
            self._header,
            height=3,
            background=self._accent_color,
            borderwidth=0,
        )
        self._accent_rule.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        self._eyebrow_label = ttk.Label(
            self._header,
            style=f"{prefix}.Eyebrow.TLabel",
            anchor="e",
        )
        self._eyebrow_label.grid(row=1, column=0, sticky="ew")
        self._title_label = ttk.Label(
            self._header,
            style=f"{prefix}.Title.TLabel",
            anchor="e",
        )
        self._title_label.grid(row=2, column=0, sticky="ew", pady=(4, 0))
        self._description_label = ttk.Label(
            self._header,
            style=f"{prefix}.Muted.TLabel",
            anchor="e",
            wraplength=680,
        )
        self._description_label.grid(row=3, column=0, sticky="ew", pady=(5, 0))

        self._input_label = ttk.Label(self._body, style=f"{prefix}.TLabel")
        self._input_label.grid(row=1, column=0, sticky="e", pady=(0, 7))
        self.input_entry = ttk.Entry(
            self._body,
            textvariable=self.input_var,
            style=f"{prefix}.TEntry",
        )
        self.input_entry.grid(row=2, column=0, sticky="ew")
        self.input_entry.bind("<Return>", self._on_return)

        self._options_frame = ttk.Frame(
            self._body,
            style=f"{prefix}.Surface.TFrame",
            padding=(14, 12),
        )
        self._options_frame.grid(row=3, column=0, sticky="ew", pady=(16, 16))
        self._options_frame.columnconfigure(1, weight=1)
        self._options_frame.columnconfigure(3, weight=1)

        self._language_label = ttk.Label(self._options_frame, style=f"{prefix}.Settings.TLabel")
        self._language_label.grid(row=0, column=0, sticky="e", padx=(0, 8), pady=4)
        self.language_combo = ttk.Combobox(
            self._options_frame,
            state="readonly",
            textvariable=self._language_display_var,
            style=f"{prefix}.TCombobox",
            width=12,
        )
        self.language_combo.grid(row=0, column=1, sticky="ew", padx=(0, 18), pady=4)
        self.language_combo.bind("<<ComboboxSelected>>", self._on_language_selected)

        self._currency_label = ttk.Label(self._options_frame, style=f"{prefix}.Settings.TLabel")
        self._currency_label.grid(row=0, column=2, sticky="e", padx=(0, 8), pady=4)
        self.currency_entry = ttk.Entry(
            self._options_frame,
            textvariable=self.currency_var,
            style=f"{prefix}.TEntry",
            width=18,
        )
        self.currency_entry.grid(row=0, column=3, sticky="ew", pady=4)

        self._mode_label = None
        self._mode_group = None
        self.normal_mode_button = None
        self.financial_mode_button = None
        if self._supports_financial_mode:
            self._mode_label = ttk.Label(
                self._options_frame,
                style=f"{prefix}.Settings.TLabel",
            )
            self._mode_label.grid(row=1, column=0, sticky="e", padx=(0, 8), pady=(8, 0))
            self._mode_group = ttk.Frame(
                self._options_frame,
                style=f"{prefix}.Surface.TFrame",
            )
            self._mode_group.grid(row=1, column=1, sticky="w", padx=(0, 18), pady=(8, 0))
            self.normal_mode_button = ttk.Button(
                self._mode_group,
                command=lambda: self._select_mode("normal"),
            )
            self.normal_mode_button.pack(side="left")
            self.financial_mode_button = ttk.Button(
                self._mode_group,
                command=lambda: self._select_mode("financial"),
            )
            self.financial_mode_button.pack(side="left", padx=(2, 0))

        self.currency_check = ttk.Checkbutton(
            self._options_frame,
            variable=self.show_currency_var,
            style=f"{prefix}.Settings.TCheckbutton",
        )
        self.currency_check.grid(
            row=1,
            column=2,
            columnspan=2,
            sticky="e",
            pady=(8, 0),
        )

        self._actions = ttk.Frame(self._body, style=f"{prefix}.TFrame")
        self._actions.grid(row=4, column=0, sticky="ew", pady=(0, 18))
        self._actions.columnconfigure(0, weight=1)
        self.convert_button = ttk.Button(
            self._actions,
            style=f"{prefix}.Accent.TButton",
            command=self.convert,
        )
        self.convert_button.grid(row=0, column=1, padx=(8, 0))
        self.clear_button = ttk.Button(
            self._actions,
            style=f"{prefix}.TButton",
            command=self.clear,
        )
        self.clear_button.grid(row=0, column=2, padx=(8, 0))

        self._status_label = ttk.Label(
            self._body,
            style=f"{prefix}.Muted.TLabel",
            anchor="e",
            justify="right",
            wraplength=680,
        )
        self._status_label.grid(row=5, column=0, sticky="ew", pady=(0, 9))

        self._output_header = ttk.Frame(self._body, style=f"{prefix}.TFrame")
        self._output_header.grid(row=6, column=0, sticky="ew", pady=(2, 7))
        self._output_header.columnconfigure(0, weight=1)
        self._output_label = ttk.Label(self._output_header, style=f"{prefix}.TLabel")
        self._output_label.grid(row=0, column=0, sticky="e")
        self.copy_button = ttk.Button(
            self._output_header,
            style=f"{prefix}.TButton",
            command=self.copy_output,
        )
        self.copy_button.grid(row=0, column=1, padx=(8, 0))

        self.output_text = tk.Text(
            self._body,
            height=4,
            wrap="word",
            font=(self._font_family, self._font_size + 1),
            background="#FFFFFF",
            foreground=self._foreground,
            insertbackground=self._foreground,
            relief="flat",
            padx=12,
            pady=12,
            highlightthickness=1,
            highlightbackground="#D8E2E3",
            highlightcolor=self._accent_color,
            state="disabled",
        )
        self.output_text.grid(row=7, column=0, sticky="nsew")

    def _labels(self):
        labels = dict(_TEXT[self.lang])
        direction = "forward" if self._direction == "forward" else "reverse"
        labels["title"] = labels[f"{direction}_title"]
        labels["description"] = labels[f"{direction}_description"]
        labels["input"] = labels[f"{direction}_input"]
        return labels

    def _refresh_labels(self) -> None:
        labels = self._labels()
        anchor = "e" if self.lang == "fa" else "w"
        justify = tk.RIGHT if self.lang == "fa" else tk.LEFT
        self._eyebrow_label.configure(text=labels["eyebrow"], anchor=anchor)
        self._title_label.configure(text=labels["title"], anchor=anchor)
        self._description_label.configure(text=labels["description"], anchor=anchor)
        self._input_label.configure(text=labels["input"], anchor=anchor)
        self._language_label.configure(text=labels["language"], anchor=anchor)
        self._currency_label.configure(text=labels["currency"], anchor=anchor)
        self.currency_check.configure(text=labels["show_currency"])
        self.convert_button.configure(text=labels["convert"])
        self.clear_button.configure(text=labels["clear"])
        self.copy_button.configure(text=labels["copy"])
        self._output_label.configure(text=labels["output"], anchor=anchor)
        self._status_label.configure(anchor=anchor, justify=justify)
        self._input_label.grid_configure(sticky=anchor)
        self._language_label.grid_configure(sticky=anchor)
        self._currency_label.grid_configure(sticky=anchor)
        self._output_label.grid_configure(sticky=anchor)
        self.currency_entry.configure(justify=justify)

        language_labels = ("فارسی", "انگلیسی") if self.lang == "fa" else ("Persian", "English")
        self.language_combo.configure(values=language_labels)
        self._language_display_var.set(language_labels[0 if self.lang == "fa" else 1])

        if self._mode_group is not None:
            self._mode_label.configure(text=labels["mode"])
            self.normal_mode_button.configure(
                text=labels["normal"],
                style=(
                    f"{self._style_prefix}.SegmentSelected.TButton"
                    if self.mode == "normal"
                    else f"{self._style_prefix}.Segment.TButton"
                ),
            )
            self.financial_mode_button.configure(
                text=labels["financial"],
                style=(
                    f"{self._style_prefix}.SegmentSelected.TButton"
                    if self.mode == "financial"
                    else f"{self._style_prefix}.Segment.TButton"
                ),
            )

        self.input_entry.configure(justify=justify)
        self.output_text.tag_configure(
            "rendered",
            justify=justify,
        )

    def _on_language_selected(self, _event=None) -> None:
        selected = self._language_display_var.get()
        if selected in ("فارسی", "Persian"):
            self.lang = "fa"
        else:
            self.lang = "en"
        self.language_var.set(self.lang)
        self._refresh_labels()

    def _select_mode(self, mode: str) -> None:
        self.mode = mode
        self.mode_var.set(self.mode)
        self._refresh_labels()

    def _on_return(self, _event=None):
        self.convert()
        return "break"

    def _set_output(self, value: str) -> None:
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", value, "rendered")
        self.output_text.configure(state="disabled")

    def _set_status(self, message: str, error: bool = False, success: bool = False) -> None:
        if error:
            style = f"{self._style_prefix}.Error.TLabel"
        elif success:
            style = f"{self._style_prefix}.Success.TLabel"
        else:
            style = f"{self._style_prefix}.Muted.TLabel"
        self._status_label.configure(text=message, style=style)

    def _show_error(self, message: str) -> None:
        self._set_output(message)
        self._set_status("خطا" if self.lang == "fa" else "Error", error=True)

    def convert(self):
        raw_value = self.input_var.get().strip()
        labels = self._labels()
        if not raw_value:
            self._show_error(labels["empty"])
            return None

        try:
            result = self._convert(raw_value)
        except NumberWordsFormatError as error:
            self._show_error(str(error))
            return None
        except (ValueError, TypeError, ArithmeticError):
            self._show_error(labels["invalid"])
            return None

        rendered = self._render_result(result)
        self._set_output(rendered)
        self._set_status(labels["success"], success=True)
        if self.on_result is not None:
            self.on_result(result)
        return result

    def _convert(self, raw_value: str):
        raise NotImplementedError

    def _render_result(self, result) -> str:
        return str(result)

    def clear(self) -> None:
        self.input_var.set("")
        self._set_output("")
        self._set_status("")
        self.input_entry.focus_set()

    def copy_output(self) -> None:
        value = self.output_text.get("1.0", "end-1c")
        if not value:
            return
        self.clipboard_clear()
        self.clipboard_append(value)
        self._set_status(self._labels()["copied"], success=True)


class NumberToWordsWidget(_ConversionWidget):
    """Tkinter widget for converting numeric input into words."""

    _direction = "forward"
    _supports_financial_mode = True

    def _convert(self, raw_value: str):
        return number_to_words(
            raw_value,
            lang=self.lang,
            currency=self.currency_var.get().strip() or None,
            mode=self.mode,
            show_currency=self.show_currency_var.get(),
        )

    def _render_result(self, result) -> str:
        return f"{result.formatted}\n{result.words}"


class WordsToNumberWidget(_ConversionWidget):
    """Tkinter widget for converting number words into a formatted numeral."""

    _direction = "reverse"

    def _convert(self, raw_value: str):
        return words_to_number(
            raw_value,
            lang=self.lang,
            currency=self.currency_var.get().strip() or None,
            show_currency=self.show_currency_var.get(),
        )
