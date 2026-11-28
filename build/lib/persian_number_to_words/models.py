import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Union


@dataclass
class NumberResult:
    formatted: str
    words: str
    language: str
    currency: Optional[str] = None

    def to_dict(self):
        return {
            "formatted": self.formatted,
            "words": self.words,
            "language": self.language,
            "currency": self.currency,
        }

    def to_json(self, indent: Optional[int] = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def save(self, path: Union[str, Path], indent: Optional[int] = 2) -> None:
        Path(path).write_text(self.to_json(indent=indent), encoding="utf-8")

    def __str__(self):
        return f"{self.formatted}\n{self.words}"
