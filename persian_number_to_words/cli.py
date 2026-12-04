import argparse
import json
from pathlib import Path

from .converter import number_to_words
from .words_parser import NumberWordsFormatError, words_to_number


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert numbers to Persian/English words or words back to formatted numbers",
        epilog=(
            "Examples: pnum 123456 --lang fa | "
            "pnum 'one hundred twenty three' --from-words --lang en"
        ),
    )
    parser.add_argument("number", help="A numeric value or number words")
    parser.add_argument("--lang", choices=("fa", "en"), default="fa")
    parser.add_argument("--currency", default=None)
    parser.add_argument(
        "--currency-display",
        choices=("show", "hide"),
        default="show",
        help="Show or hide the selected currency in the displayed text",
    )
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
        try:
            formatted = words_to_number(
                args.number,
                lang=args.lang,
                currency=args.currency,
                show_currency=args.currency_display == "show",
            )
        except NumberWordsFormatError as error:
            parser.error(str(error))
        payload = {
            "input": args.number,
            "formatted": formatted,
            "language": args.lang,
            "currency": args.currency,
            "currency_display": args.currency_display,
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

    try:
        result = number_to_words(
            args.number,
            lang=args.lang,
            currency=args.currency,
            mode=args.mode,
            show_currency=args.currency_display == "show",
        )
    except (TypeError, ValueError) as error:
        parser.error(str(error))

    if args.save:
        try:
            result.save(args.save)
        except (OSError, ValueError) as error:
            parser.error(f"Could not save output: {error}")

    print(result.to_json() if args.format == "json" else result)
