import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class NumberResult:
    """Structured result returned by number-to-words conversion."""

    formatted: str
    words: str
    language: str
    currency: str | None = None

    def to_dict(self) -> dict[str, str | None]:
        """Return a JSON-serializable mapping."""
        return {
            "formatted": self.formatted,
            "words": self.words,
            "language": self.language,
            "currency": self.currency,
        }

    def to_json(self, indent: int | None = 2) -> str:
        """Serialize the result as UTF-8-safe JSON text."""
        if indent is not None and (
            not isinstance(indent, int) or isinstance(indent, bool) or indent < 0
        ):
            raise ValueError("indent must be a non-negative integer or None")
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def save(self, path: str | Path, indent: int | None = 2) -> None:
        """Write the result to a UTF-8 JSON file."""
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(self.to_json(indent=indent), encoding="utf-8")

    def __str__(self) -> str:
        return f"{self.formatted}\n{self.words}"
