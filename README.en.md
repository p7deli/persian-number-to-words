# Persian Number To Words

A Python library for bidirectional conversion between numbers and Persian or English words. It provides structured results, JSON/UTF-8 serialization, a command-line interface, and optional Tkinter widgets.

## Features

- Converts integers, decimal values, negative values, and zero
- Accepts Persian, Arabic-Indic, and English digits
- Supports Persian and English words
- Supports named and symbolic large-number scales
- Provides normal and financial conversion modes
- Provides currency selection and optional currency display
- Returns structured `NumberResult` objects
- Provides JSON, UTF-8 file saving, CLI, and Tkinter widget integrations

## Compatibility

- Python 3.10 or newer
- No third-party runtime dependency for core conversion or CLI use
- Tkinter is required only when using the GUI widgets

## API Overview

```python
from persian_number_to_words import number_to_words

result = number_to_words(123456)

print(result.formatted)
# 123,456

print(result.words)
# صد و بیست و سه هزار و چهارصد و پنجاه و شش

print(result.language)
# fa

print(result.currency)
# None
```

### Number to Words

```python
number_to_words(123456, lang="fa")
number_to_words(123456, lang="en")
number_to_words("۱۲۳۴۵۶")
number_to_words("1,234,567")
number_to_words(-2500, lang="en")
```

English output:

```text
one hundred twenty three thousand four hundred fifty six
```

Supported numeric inputs are `int`, `float`, `Decimal`, and numeric strings. Booleans and unsupported objects are rejected. Numeric strings may contain English commas or Persian thousands separators. Decimal points use `.`. `NaN` and positive or negative infinity are rejected.

### Decimal and Financial Conversion

Normal decimal mode reads digits after the decimal marker individually:

```python
number_to_words("1234.56", lang="en").words
# one thousand two hundred thirty four point five six
```

Financial mode uses two decimal places and `Decimal(...).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`.

```python
number_to_words("1.999", lang="en", mode="financial", currency="dollars")
# formatted: "2.00"
# words: "two dollars"

number_to_words("12500.75", lang="en", mode="financial", currency="dollars")
# twelve thousand five hundred dollars and seventy five cents
```

For financial values, Persian fractional units use `ریال` and English fractional units use `cents`. Rounding is applied before integer/decimal words are generated, so carry into the integer part is included.

### Currency Display

```python
number_to_words(5000, currency="تومان", show_currency=True).words
# پنج هزار تومان

number_to_words(5000, currency="تومان", show_currency=False).words
# پنج هزار
```

When hidden, the currency remains available in `NumberResult.currency` for serialization or UI metadata.

### Words to Number

```python
from persian_number_to_words import words_to_number

words_to_number("صد و بیست و سه هزار و چهارصد و پنجاه و شش", lang="fa")
# "123,456"

words_to_number("one hundred and twenty three", lang="en")
# "123"

words_to_number("minus one thousand point zero five", lang="en")
# "-1,000.05"

words_to_number(
    "صد و بیست و سه هزار",
    lang="fa",
    currency="تومان",
    show_currency=False,
)
# "123,000"
```

Currency names are output suffixes only when `show_currency=True`. Currency names are not accepted as part of number-word parsing.

## NumberResult

`number_to_words()` returns a frozen dataclass:

```python
result = number_to_words(123456, lang="fa", currency="تومان")

result.formatted  # "123,456"
result.words  # "صد و بیست و سه هزار و چهارصد و پنجاه و شش تومان"
result.language  # "fa"
result.currency  # "تومان"
```

### Dictionary and JSON

```python
payload = result.to_dict()
json_text = result.to_json(indent=2)
```

`to_json()` uses `ensure_ascii=False`, preserving Persian characters.

### UTF-8 File Output

```python
result.save("result.json")
```

The parent directory is created when needed. `save()` writes UTF-8 JSON.

## CLI

The `pnum` entry point is configured in `pyproject.toml`.

```bash
pnum 123456 --lang fa
pnum 123456 --lang en
pnum 12500.75 --currency dollars --mode financial
pnum 123456 --currency تومان --currency-display hide
pnum "one hundred and twenty-three" --from-words --lang en
pnum "صد و بیست و سه" --from-words --lang fa --currency تومان --format json
pnum 123456 --lang fa --format json --save result.json
```

CLI options:

| Option | Description | Default |
| --- | --- | --- |
| `number` | Numeric value or number words with `--from-words` | Required |
| `--lang` | `fa` or `en` | `fa` |
| `--currency` | Optional currency label | None |
| `--currency-display` | `show` or `hide` | `show` |
| `--mode` | `normal` or `financial` | `normal` |
| `--from-words` | Parse words instead of generating words | False |
| `--format` | `text` or `json` | `text` |
| `--save PATH` | Save structured JSON as UTF-8 | None |

Run `pnum --help` for the generated help text.

## Error Handling

- `InvalidNumberError` indicates an invalid or non-finite numeric value.
- `NumberWordsFormatError` indicates malformed Persian or English number words and includes corrective format guidance.
- `TypeError` is used for unsupported Python types.
- `ValueError` is used for invalid language, mode, or argument combinations.

```python
from persian_number_to_words import InvalidNumberError, number_to_words

try:
    number_to_words("12abc")
except InvalidNumberError as error:
    print(error)
```

## Large Numbers

Large integers are grouped in three-digit blocks. Named scales follow the package scale tables. Persian currently extends through `ویجنتیلیون`; English table coverage extends through `quinvigintillion`. Values beyond a named scale use a predictable symbolic fallback such as `10^n` in Persian or `10^n` in English.

There is no mathematical integer-size ceiling from the conversion algorithm itself. Practical limits depend on Python integer conversion and operating memory.

## Tkinter Widgets

Optional Tkinter widgets embed the two conversion directions into a desktop application:

```python
import tkinter as tk
from tkinter import ttk

from persian_number_to_words.widgets import NumberToWordsWidget, WordsToNumberWidget

root = tk.Tk()
tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True)

number_page = ttk.Frame(tabs)
words_page = ttk.Frame(tabs)
tabs.add(number_page, text="Number to words")
tabs.add(words_page, text="Words to number")

NumberToWordsWidget(number_page, lang="fa", currency="تومان").pack(fill="both", expand=True)
WordsToNumberWidget(words_page, lang="en", currency="dollars").pack(fill="both", expand=True)

root.mainloop()
```

Available customization fields include `lang`, `currency`, `show_currency`, `mode`, `accent_color`, `background`, `surface_color`, `foreground`, `muted_color`, `font_family`, `font_size`, `style_prefix`, and `on_result`.

Run the demonstration:

```bash
python examples/tkinter_demo.py
```

## Testing

```bash
pytest
pytest --cov=persian_number_to_words --cov-report=term-missing
ruff check .
ruff format --check .
python -m build
```

## License

MIT License. See [LICENSE](LICENSE).

## Author

Poria Delavariyan
