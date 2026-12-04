import re
import unicodedata
from decimal import Decimal, InvalidOperation

NumericInput = int | float | str | Decimal
_NUMERIC_STRING = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$")


class InvalidNumberError(ValueError):
    """Raised when a value cannot be converted to a finite decimal number."""


def normalize_input(number: NumericInput) -> Decimal | int:
    """Normalize supported numeric input while preserving decimal precision."""
    if isinstance(number, bool):
        raise TypeError("Boolean values are not supported numeric inputs")

    if isinstance(number, Decimal):
        value = number
    elif isinstance(number, int):
        return number
    elif isinstance(number, float):
        if not float(number) == float(number) or float(number) in (float("inf"), float("-inf")):
            raise InvalidNumberError("NaN and Infinity are not valid numbers")
        value = Decimal(str(number))
    elif isinstance(number, str):
        text = unicodedata.normalize("NFKC", number).strip()
        unsigned_text = text.lstrip("+-")
        integer_text, decimal_marker, fractional_text = unsigned_text.partition(".")
        if decimal_marker and not fractional_text:
            raise InvalidNumberError(
                f"Malformed numeric string: {number!r}. Decimal point must be followed by digits"
            )
        for separator in (",", "٬"):
            if separator in integer_text:
                unsigned = integer_text
                groups = unsigned.replace("٬", ",").split(",")
                if (
                    len(groups) < 2
                    or not groups[0].isdigit()
                    or len(groups[0]) > 3
                    or any(not group.isdigit() or len(group) != 3 for group in groups[1:])
                ):
                    raise InvalidNumberError(
                        f"Malformed thousands separators: {number!r}. "
                        "Use comma or Persian separator in 3-digit groups"
                    )
        text = text.replace(",", "").replace("٬", "")
        if not text:
            raise InvalidNumberError("Number string cannot be empty")
        if not _NUMERIC_STRING.fullmatch(text):
            raise InvalidNumberError(
                f"Malformed numeric string: {number!r}. Use digits with an optional decimal point"
            )
        try:
            value = Decimal(text)
        except InvalidOperation as error:
            raise InvalidNumberError(f"Malformed numeric string: {number!r}") from error
    else:
        raise TypeError(
            f"Unsupported numeric type: {type(number).__name__}. Use int, float, Decimal, or str"
        )

    if not value.is_finite():
        raise InvalidNumberError("NaN and Infinity are not valid numbers")
    if value == value.to_integral_value():
        return int(value)
    return value


def format_number(number: Decimal | int) -> str:
    """Format a number with thousands separators and preserve decimal digits."""
    if isinstance(number, Decimal):
        text = format(number, "f")
        integer, separator, decimal = text.partition(".")
        formatted_integer = f"{int(Decimal(integer)):,}"
        if separator:
            return f"{formatted_integer}.{decimal}"
        return formatted_integer
    return f"{int(number):,}"
