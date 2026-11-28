import argparse
import json
from pathlib import Path

from .converter import number_to_words
from .words_parser import words_to_number


def main():
    parser = argparse.ArgumentParser(description="Convert between numbers and number words")
    parser.add_argument("number", help="A numeric value or number words")
    parser.add_argument("--lang", choices=("fa", "en"), default="fa")
    parser.add_argument("--currency", default=None)
    parser.add_argument("--mode", choices=("normal", "financial"), default="normal")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--save", metavar="PATH", help="Save the structured result as UTF-8 JSON")
    parser.add_argument(
        "--from-words",
        action="store_true",
        help="Parse number words instead of converting a numeral to words",
    )

    args = parser.parse_args()

    if args.from_words:
        formatted = words_to_number(args.number, lang=args.lang)
        payload = {
            "input": args.number,
            "formatted": formatted,
            "language": args.lang,
        }
        if args.save:
            Path(args.save).write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        print(
            json.dumps(payload, ensure_ascii=False, indent=2)
            if args.format == "json"
            else formatted
        )
        return

    result = number_to_words(
        args.number,
        lang=args.lang,
        currency=args.currency,
        mode=args.mode,
    )

    if args.save:
        result.save(args.save)

    print(result.to_json() if args.format == "json" else result)
