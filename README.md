# Persian Number To Words

کتابخانهٔ پایتون برای تبدیل عدد به حروف فارسی یا انگلیسی. خروجی علاوه بر متن خوانا، مقدار عددی قالب‌بندی‌شده و اطلاعات زبان و واحد پول را هم نگه می‌دارد و می‌تواند به صورت JSON ذخیره شود.

## قابلیت‌ها

- تبدیل عددهای صحیح، اعشاری، منفی و صفر
- پشتیبانی از رقم‌های فارسی و انگلیسی در ورودی رشته‌ای
- انتخاب زبان خروجی فارسی (`fa`) یا انگلیسی (`en`)
- حالت معمول و حالت مالی برای بخش اعشاری
- خروجی ساخت‌یافته از نوع `NumberResult`
- تبدیل نتیجه به دیکشنری و JSON، یا ذخیرهٔ مستقیم آن در فایل UTF-8
- رابط خط فرمان با نام `pnum`
- جداکنندهٔ سه‌رقمی در مقدار قالب‌بندی‌شده

## نصب

نام توزیع در تنظیمات پروژه `persian-number-to-word` است:

```bash
pip install persian-number-to-word
```

برای نصب نسخهٔ محلی در حالت توسعه:

```bash
git clone https://github.com/p7deli/persian-number-to-word.git
cd persian-number-to-word
pip install -e .
```

## استفادهٔ سریع

```python
from persian_number_to_words import number_to_words

result = number_to_words(123456)

print(result.formatted)
# 123,456
print(result.words)
# صد و بیست و سه هزار و چهارصد و پنجاه و شش
```

زبان پیش‌فرض فارسی است. برای خروجی انگلیسی مقدار `lang="en"` را بدهید:

```python
english = number_to_words(123456, lang="en")
print(english.words)
# one hundred twenty three thousand four hundred fifty six
```

هر فراخوانی یک نتیجه در زبان انتخاب‌شده برمی‌گرداند؛ برای داشتن هر دو زبان، عدد را یک بار برای هر زبان تبدیل کنید:

```python
persian = number_to_words(123456, lang="fa")
english = number_to_words(123456, lang="en")
```

## تبدیل حروف به عدد

تابع `words_to_number` عبارت عددی فارسی یا انگلیسی را می‌خواند و یک رشتهٔ عددی با جداکنندهٔ هزارگان برمی‌گرداند:

```python
from persian_number_to_words import words_to_number

words_to_number("صد و بیست و سه هزار و چهارصد و پنجاه و شش", lang="fa")
# "123,456"

words_to_number("one hundred and twenty three thousand four hundred fifty six", lang="en")
# "123,456"

words_to_number("صد و بیست و سه هزار و چهارصد و پنجاه و شش", lang="fa", currency="تومان")
# "123,456 تومان"

words_to_number(
    "صد و بیست و سه هزار و چهارصد و پنجاه و شش",
    lang="fa",
    currency="تومان",
    show_currency=False,
)
# "123,456"
```

خروجی رشته است تا دقت اعداد بزرگ و صفرهای اعشاری حفظ شوند. اعداد منفی و اعشار در قالب معمولی هم پشتیبانی می‌شوند:

```python
words_to_number("منفی یک هزار و دویست و سه ممیز صفر پنج", lang="fa")
# "-1,203.05"

words_to_number("minus one thousand two hundred three point zero five", lang="en")
# "-1,203.05"
```

پارسر واژه‌های عددی و نام مرتبه‌های تعریف‌شده در همین کتابخانه را می‌پذیرد. عبارت مالی دارای واحدهایی مانند «تومان»، «ریال»، `dollars` یا `cents`، و نمایش نمادین مرتبه‌های بسیار بزرگ (`10^n`) در حال حاضر به عدد تبدیل نمی‌شوند.

اگر ورودی با قالب انتخاب‌شده سازگار نباشد، `NumberWordsFormatError` (زیرکلاس `ValueError`) متن ورودی، علت خطا و نمونهٔ قالب صحیح را به همان زبان ارائه می‌کند:

```python
from persian_number_to_words import NumberWordsFormatError, words_to_number

try:
    value = words_to_number("صد و اشتباه", lang="fa")
except NumberWordsFormatError as error:
    print(error)  # راهنمای فارسی و نمونهٔ ورودی صحیح
```

در CLI نیز `--from-words` پیام راهنما را نمایش می‌دهد و با کد خروج غیرموفق تمام می‌شود تا ورودی قابل اصلاح باشد.

## ورودی‌های پشتیبانی‌شده

تابع `number_to_words` ورودی `int`، `float` یا رشتهٔ عددی می‌پذیرد. در رشته می‌توان از رقم‌های فارسی استفاده کرد؛ جداکنندهٔ کامای انگلیسی و جداکنندهٔ هزارگان فارسی `٬` نیز حذف می‌شوند. جداکنندهٔ اعشار نقطه است.

```python
number_to_words(1000)
number_to_words(1234.56)
number_to_words("123456")
number_to_words("1,234,567")
number_to_words("۱۲۳۴۵۶")
number_to_words("۱۲٬۳۴۵.۶۷")
```

برای مقدار پولی دقیق، رشتهٔ اعشاری مانند `"12500.75"` انتخاب مناسبی است؛ در این صورت مقدار پیش از تبدیل از مسیر اعشاری عبور می‌کند.

عددها به گروه‌های سه‌رقمی شکسته می‌شوند. برای مرتبه‌های تعریف‌شده، نام فارسی یا انگلیسی نمایش داده می‌شود؛ پس از آخرین نام موجود، مرتبه به شکل `10^n` (یا معادل فارسی آن) نشان داده می‌شود. بنابراین نام‌گذاری واژگانی برای مرتبه‌های بی‌نهایت تضمین نمی‌شود.

## انتخاب زبان و واحد پول

پارامتر `lang` یکی از `"fa"` یا `"en"` است:

```python
number_to_words(123456, lang="fa")
number_to_words(123456, lang="en")
```

برای افزودن واحد پول به خروجی معمول، از `currency` استفاده کنید:

```python
result = number_to_words(5000, currency="تومان")
print(result.words)
# پنج هزار تومان
```

نام واحد پول رشته‌ای است و همان‌طور که داده شده به خروجی اضافه می‌شود.
برای مخفی‌کردن واحد از متن خروجی، `show_currency=False` بدهید؛ مقدار واحد در فیلد `result.currency` باقی می‌ماند:

```python
result = number_to_words(5000, currency="تومان", show_currency=False)
print(result.words)     # پنج هزار
print(result.currency)  # تومان
```

همین گزینه در `words_to_number` هم قابل استفاده است. در حالت مالی، مخفی‌کردن واحد اصلی، واحد جزء اعشار مانند «ریال» یا `cents` را حذف نمی‌کند.

## اعشار و حالت مالی

در حالت `normal`، رقم‌های اعشار پس از واژهٔ «ممیز» در فارسی یا `point` در انگلیسی خوانده می‌شوند:

```python
number_to_words("1234.56", lang="fa").words
# یک هزار و دویست و سی و چهار ممیز پنج شش

number_to_words("1234.56", lang="en").words
# one thousand two hundred thirty four point five six
```

در حالت `financial`، بخش اعشار به عنوان واحد خرد پولی خوانده می‌شود. در خروجی فارسی این واحد «ریال» و در خروجی انگلیسی «cents» است:

```python
result = number_to_words(
    "12500.75",
    currency="تومان",
    mode="financial",
)
print(result)
# 12,500.75
# دوازده هزار و پانصد تومان و هفتاد و پنج ریال
```

نمونهٔ انگلیسی:

```python
result = number_to_words(
    "12500.75",
    lang="en",
    currency="dollars",
    mode="financial",
)
print(result.words)
# twelve thousand five hundred dollars and seventy five cents
```

## اعداد منفی

```python
number_to_words(-2500).words
# منفی دو هزار و پانصد

number_to_words(-2500, lang="en").words
# minus two thousand five hundred
```

## ساختار خروجی و ذخیره‌سازی

تابع `number_to_words` یک شیء `NumberResult` برمی‌گرداند:

```python
result = number_to_words(123456, lang="fa")

result.formatted  # "123,456"
result.words      # "صد و بیست و سه هزار و چهارصد و پنجاه و شش"
result.language   # "fa"
result.currency   # None
```

برای استفاده در API یا پردازش بیشتر، نتیجه را به دیکشنری تبدیل کنید:

```python
payload = result.to_dict()
```

برای JSON با حفظ مستقیم نویسه‌های فارسی:

```python
json_text = result.to_json()
result.save("result.json")  # فایل UTF-8 با تورفتگی پیش‌فرض دو فاصله
```

`to_json(indent=2)` یک رشتهٔ JSON برمی‌گرداند. با `indent=None` می‌توان JSON فشرده گرفت. متد `save(path, indent=2)` فایل را با کدگذاری UTF-8 می‌نویسد.

ساختار JSON:

```json
{
  "formatted": "123,456",
  "words": "صد و بیست و سه هزار و چهارصد و پنجاه و شش",
  "language": "fa",
  "currency": null
}
```

## خط فرمان

بعد از نصب پکیج، مقدار را به فرمان `pnum` بدهید:

```bash
pnum 123456
pnum 12500.75 --currency تومان --mode financial
pnum 123456 --lang en
pnum 123456 --lang fa --currency تومان --currency-display hide
```

برای تبدیل حروف به عدد، متن چندکلمه‌ای را داخل کوتیشن قرار دهید و `--from-words` را اضافه کنید:

```bash
pnum "صد و بیست و سه هزار و چهارصد و پنجاه و شش" --from-words --lang fa
pnum "one hundred and twenty three" --from-words --lang en
pnum "صد و بیست و سه هزار" --from-words --lang fa --currency تومان
pnum "صد و بیست و سه هزار" --from-words --lang fa --currency تومان --currency-display hide
```

گزینه‌ها:

| گزینه | کاربرد | مقدار پیش‌فرض |
| --- | --- | --- |
| `--lang` | زبان خروجی: `fa` یا `en` | `fa` |
| `--currency` | افزودن نام واحد پول به خروجی (در هر دو جهت تبدیل) | بدون واحد |
| `--currency-display` | نمایش یا مخفی‌کردن واحد انتخاب‌شده: `show` یا `hide` | `show` |
| `--mode` | حالت `normal` یا `financial` | `normal` |
| `--from-words` | تفسیر ورودی به‌عنوان عددِ نوشته‌شده با حروف | غیرفعال |
| `--format` | قالب نمایش در خروجی استاندارد: `text` یا `json` | `text` |
| `--save PATH` | ذخیرهٔ نتیجه به صورت JSON با کدگذاری UTF-8 | ذخیره نمی‌شود |

نمونهٔ چاپ JSON در ترمینال:

```bash
pnum 123456 --lang en --format json
```

نمونهٔ ذخیره در فایل:

```bash
pnum 123456 --lang fa --save result.json
```

`--format` فقط قالب چاپ‌شده در ترمینال را تعیین می‌کند. `--save` مستقل از آن، نتیجهٔ ساخت‌یافته را به صورت JSON ذخیره می‌کند؛ بنابراین می‌توان هر دو گزینه را هم‌زمان استفاده کرد.

در حالت `--from-words`، خروجی متنی فقط عدد قالب‌بندی‌شده است. با `--format json` یا `--save PATH`، ورودی، زبان و مقدار تبدیل‌شده در JSON ارائه می‌شوند.

## نمونهٔ FastAPI

```python
from fastapi import FastAPI
from persian_number_to_words import number_to_words

app = FastAPI()


@app.get("/convert/{number}")
def convert(number: str, lang: str = "fa"):
    result = number_to_words(number, lang=lang)
    return result.to_dict()
```

## استفاده در رابط کاربری

دو ویجت قابل embed با Tkinter در `persian_number_to_words.widgets` موجود است:

- `NumberToWordsWidget`: تبدیل عدد به حروف، با حالت `normal` یا `financial`
- `WordsToNumberWidget`: تبدیل عبارت عددی به عدد قالب‌بندی‌شده

نمونهٔ قرار دادن هر دو ویجت در tabهای یک برنامه:

```python
import tkinter as tk
from tkinter import ttk

from persian_number_to_words.widgets import NumberToWordsWidget, WordsToNumberWidget

root = tk.Tk()
root.title("Number converter")

tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True)

number_tab = ttk.Frame(tabs)
words_tab = ttk.Frame(tabs)
tabs.add(number_tab, text="عدد به حروف")
tabs.add(words_tab, text="حروف به عدد")

NumberToWordsWidget(
    number_tab,
    lang="fa",
    currency="تومان",
    show_currency=True,
    mode="normal",
    accent_color="#087F8C",
    background="#F3F7F7",
    font_family="Segoe UI",
    style_prefix="InvoiceNumber",
).pack(fill="both", expand=True)

WordsToNumberWidget(
    words_tab,
    lang="fa",
    currency="تومان",
    show_currency=True,
    accent_color="#087F8C",
    background="#F3F7F7",
    font_family="Segoe UI",
    style_prefix="InvoiceWords",
).pack(fill="both", expand=True)

root.mainloop()
```

هر دو کلاس زبان، واحد پول و وضعیت نمایش واحد را تنظیم‌پذیر دارند؛ ویجت عدد به حروف علاوه بر آن حالت مالی را هم می‌پذیرد. می‌توان `accent_color`، `background`، `surface_color`، `foreground`، `muted_color`، `font_family`، `font_size` و `style_prefix` را برای هماهنگی با برنامه تغییر داد. callback اختیاری `on_result` پس از تبدیل موفق نتیجه را دریافت می‌کند. ویجت‌ها خطا را داخل خود فرم نمایش می‌دهند و دکمهٔ پاک‌کردن و کپی خروجی دارند.

برای اجرای نمونهٔ کامل با هر دو tab:

```bash
python examples/tkinter_demo.py
```

## اجرای تست‌ها

در نصب توسعه، ابتدا `pytest` را نصب و سپس تست‌ها را اجرا کنید:

```bash
pip install -e .
pip install pytest
pytest
```

## توسعهٔ مقیاس‌های عددی

نام مرتبه‌های سه‌رقمی در `persian_number_to_words/constants.py` تعریف شده‌اند. برای افزودن نام‌های بیشتر، مقدار متناظر را به هر دو فهرست `SCALES_FA` و `SCALES_EN` اضافه کنید.

## لایسنس و سازنده

این پروژه با مجوز MIT منتشر شده است. توسعه‌دهنده: Poriya Delavariyan (`p7deli`).
