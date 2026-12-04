import tkinter as tk
from tkinter import ttk

from persian_number_to_words.widgets import NumberToWordsWidget, WordsToNumberWidget


def main():
    root = tk.Tk()
    root.title("Persian Number To Words")
    root.geometry("860x740")
    root.minsize(640, 620)
    root.configure(background="#EAF0F1")

    style = ttk.Style(root)
    style.configure(
        "Demo.TNotebook.Tab",
        padding=(18, 10),
        font=("Segoe UI", 10, "bold"),
    )

    heading = ttk.Frame(root, padding=(24, 20, 24, 8))
    heading.pack(fill="x")
    ttk.Label(
        heading,
        text="Number conversion tools",
        font=("Segoe UI", 18, "bold"),
        foreground="#17323B",
    ).pack(anchor="w")
    ttk.Label(
        heading,
        text="Persian and English · bidirectional · currency-aware",
        font=("Segoe UI", 10),
        foreground="#62777D",
    ).pack(anchor="w", pady=(4, 0))

    notebook = ttk.Notebook(root, style="Demo.TNotebook")
    notebook.pack(fill="both", expand=True, padx=20, pady=(8, 20))

    number_page = ttk.Frame(notebook, padding=12)
    words_page = ttk.Frame(notebook, padding=12)
    notebook.add(number_page, text="عدد به حروف")
    notebook.add(words_page, text="حروف به عدد")

    NumberToWordsWidget(
        number_page,
        lang="fa",
        currency="تومان",
        show_currency=True,
        mode="normal",
        accent_color="#087F8C",
        background="#F3F7F7",
        foreground="#17323B",
        style_prefix="NumberDemo",
    ).pack(fill="both", expand=True)

    WordsToNumberWidget(
        words_page,
        lang="fa",
        currency="تومان",
        show_currency=True,
        accent_color="#087F8C",
        background="#F3F7F7",
        foreground="#17323B",
        style_prefix="WordsDemo",
    ).pack(fill="both", expand=True)

    root.mainloop()


if __name__ == "__main__":
    main()
