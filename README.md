# Persian Number To Words

یک کتابخانهٔ پایتون برای تبدیل دوطرفهٔ عدد به حروف فارسی یا انگلیسی و تبدیل حروف عددی به عدد قالب‌بندی‌شده. این پروژه خروجی ساختاریافته، سریال‌سازی JSON با پشتیبانی UTF-8، رابط خط فرمان و ویجت‌های اختیاری Tkinter ارائه می‌کند.

## ویژگی‌ها

- پشتیبانی از عددهای صحیح، اعشاری، منفی و صفر
- پشتیبانی از رقم‌های فارسی، عربی و لاتین در ورودی
- پشتیبانی از حروف عددی فارسی و انگلیسی
- پشتیبانی از مقیاس‌های نام‌گذاری‌شده و fallback نمادین برای عددهای بسیار بزرگ
- ارائهٔ حالت معمول و حالت مالی
- انتخاب واحد پول و قابلیت نمایش یا مخفی‌سازی آن
- خروجی ساختاریافته از نوع `NumberResult`
- خروجی JSON، ذخیرهٔ UTF-8، CLI و ویجت‌های Tkinter

## سازگاری

- پایتون ۳٫۱۰ یا بالاتر
- برای هستهٔ تبدیل و CLI به پکیج شخص ثالث نیازی نیست
- برای استفاده از ویجت‌های رابط گرافیکی باید Tkinter در سیستم در دسترس باشد

## مرور API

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

### تبدیل عدد به حروف

```python
number_to_words(123456, lang="fa")
number_to_words(123456, lang="en")
number_to_words("۱۲۳۴۵۶")
number_to_words("1,234,567")
number_to_words(-2500, lang="en")
```

نمونهٔ خروجی انگلیسی:

```text
one hundred twenty three thousand four hundred fifty six
```

ورودی‌های پشتیبانی‌شده شامل `int`، `float`، `Decimal` و رشتهٔ عددی هستند. مقدارهای بولی و انواع نامعتبر Python پذیرفته نمی‌شوند. رشته‌ها می‌توانند جداکنندهٔ هزارگان انگلیسی (`،` یا در کد `,`) یا فارسی (`٬`) داشته باشند. نقطهٔ اعشار باید `.` باشد. مقدارهای `NaN` و `Infinity` یا `-Infinity` پذیرفته نمی‌شوند.

### اعشار و حالت مالی

در حالت معمول، رقم‌های اعشار به‌صورت تکی پس از واژهٔ «ممیز» در فارسی یا `point` در انگلیسی خوانده می‌شوند:

```python
number_to_words("1234.56", lang="en").words
# one thousand two hundred thirty four point five six
```

حالت مالی از دو رقم اعشار و گردکردن `ROUND_HALF_UP` استفاده می‌کند:

```python
number_to_words("1.999", lang="en", mode="financial", currency="dollars")
# formatted: "2.00"
# words: "two dollars"

number_to_words("12500.75", lang="en", mode="financial", currency="dollars")
# twelve thousand five hundred dollars and seventy five cents
```

در حالت مالی، واحد جزء اعشار فارسی «ریال» و واحد جزء اعشار انگلیسی «cents» است. گردکردن قبل از ساخت واژه‌های عددی انجام می‌شود؛ بنابراین انتقال اعشار به عدد صحیح هم لحاظ می‌شود.

### نمایش واحد پول

```python
number_to_words(5000, currency="تومان", show_currency=True).words
# پنج هزار تومان

number_to_words(5000, currency="تومان", show_currency=False).words
# پنج هزار
```

وقتی واحد مخفی باشد، نام آن همچنان در `NumberResult.currency` برای سریال‌سازی یا رابط کاربری حفظ می‌شود.

### تبدیل حروف به عدد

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

نام واحد پول فقط در خروجی تبدیل معکوس به‌صورت پسوند اضافه می‌شود و هنگام `show_currency=True` فعال است. واژه‌های واحد پول مثل «تومان»، «ریال» یا `cents` هنوز بخشی از تجزیه‌گر حروف عددی نیستند.

## نوع خروجی NumberResult

تابع `number_to_words()` یک dataclass تغییرناپذیر برمی‌گرداند:

```python
result = number_to_words(123456, lang="fa", currency="تومان")

result.formatted  # "123,456"
result.words      # "صد و بیست و سه هزار و چهارصد و پنجاه و شش تومان"
result.language   # "fa"
result.currency   # "تومان"
```

### دیکشنری و JSON

```python
payload = result.to_dict()
json_text = result.to_json(indent=2)
```

متد `to_json()` از `ensure_ascii=False` استفاده می‌کند؛ بنابراین نویسه‌های فارسی به شکل مستقیم حفظ می‌شوند.

### ذخیره‌سازی UTF-8

```python
result.save("result.json")
```

در صورت نیاز پوشهٔ والد ایجاد می‌شود و محتوا با کدگذاری UTF-8 نوشته می‌شود.

## رابط خط فرمان

ورودی `pnum` در فایل `pyproject.toml` تنظیم شده است:

```bash
pnum 123456 --lang fa
pnum 123456 --lang en
pnum 12500.75 --currency dollars --mode financial
pnum 123456 --currency تومان --currency-display hide
pnum "one hundred and twenty-three" --from-words --lang en
pnum "صد و بیست و سه" --from-words --lang fa --currency تومان --format json
pnum 123456 --lang fa --format json --save result.json
```

گزینه‌های CLI:

| گزینه | توضیح | مقدار پیش‌فرض |
| --- | --- | --- |
| `number` | عدد یا حروف عددی همراه با `--from-words` | الزامی |
| `--lang` | زبان `fa` یا `en` | `fa` |
| `--currency` | نام اختیاری واحد پول | `None` |
| `--currency-display` | حالت `show` یا `hide` | `show` |
| `--mode` | حالت `normal` یا `financial` | `normal` |
| `--from-words` | تبدیل حروف به عدد به‌جای عدد به حروف | غیرفعال |
| `--format` | قالب متن یا JSON: `text` یا `json` | `text` |
| `--save PATH` | ذخیرهٔ JSON ساختاریافته با UTF-8 | بدون ذخیره |

برای مشاهدهٔ راهنمای کامل:

```bash
pnum --help
```

## مدیریت خطا

- `InvalidNumberError`: مقدار عددی نامعتبر یا نامحدود.
- `NumberWordsFormatError`: حروف عددی فارسی یا انگلیسی ناقص یا نامعتبر؛ همراه با راهنمای اصلاح قالب.
- `TypeError`: انواع پایتون پشتیبانی‌نشده.
- `ValueError`: زبان، mode یا ترکیب آرگومان‌های نامعتبر.

```python
from persian_number_to_words import InvalidNumberError, number_to_words

try:
    number_to_words("12abc")
except InvalidNumberError as error:
    print(error)
```

## عددهای بسیار بزرگ

عددهای بزرگ به گروه‌های سه‌رقمی تقسیم می‌شوند. نام مقیاس‌ها از جدول‌های زبان فارسی و انگلیسی خوانده می‌شوند. پس از تمام شدن مقیاس‌های نام‌گذاری‌شده، fallback قابل‌پیش‌بینیِ نمادین مثل `10^n` استفاده می‌شود.

هیچ سقف ریاضی خودکار برای اندازهٔ عددی تعیین نشده است؛ رفتار عملی به حافظهٔ سیستم و محدودیت‌های پایتون وابسته است.

## ویجت‌های Tkinter

دو ویجت اختیاری برای تبدیل در هر جهت با Tkinter در دسترس‌اند:

```python
import tkinter as tk
from tkinter import ttk

from persian_number_to_words.widgets import NumberToWordsWidget, WordsToNumberWidget

root = tk.Tk()
tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True)

number_page = ttk.Frame(tabs)
words_page = ttk.Frame(tabs)
tabs.add(number_page, text="عدد به حروف")
tabs.add(words_page, text="حروف به عدد")

NumberToWordsWidget(number_page, lang="fa", currency="تومان").pack(fill="both", expand=True)
WordsToNumberWidget(words_page, lang="en", currency="dollars").pack(fill="both", expand=True)

root.mainloop()
```

فیلدهای قابل شخصی‌سازی عبارت‌اند از: `lang`، `currency`، `show_currency`، `mode`، `accent_color`، `background`، `surface_color`، `foreground`، `muted_color`، `font_family`، `font_size`، `style_prefix` و `on_result`.

اجرای نمونهٔ کامل:

```bash
python examples/tkinter_demo.py
```

## تست‌ها

```bash
pytest
pytest --cov=persian_number_to_words --cov-report=term-missing
ruff check .
ruff format --check .
python -m build
```

## مجوز

این پروژه با مجوز MIT منتشر شده است. برای جزئیات فایل [LICENSE](LICENSE) را ببینید.

## سازنده

Poria Delavariyan
