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
