# Changelog

## 1.2.0

### Added

- Bidirectional word conversion validation and dedicated format exceptions
- UTF-8 JSON serialization and file-saving improvements
- Currency visibility controls for API and CLI output
- Tkinter widgets for number-to-words and words-to-number conversion
- Comprehensive parser, financial rounding, CLI, model, and widget tests
- Ruff, pytest, coverage, and build configuration

### Fixed

- Integer inputs no longer create synthetic decimal fractions
- Financial values use Decimal `ROUND_HALF_UP` rounding
- Financial rounding carry updates the integer and fractional words
- NaN, infinity, booleans, malformed strings, and unsupported types are rejected
- Persian and English public APIs now share clearer validation behavior

### Changed

- Project metadata now targets Python 3.10+
- The package/license metadata now uses the standard `LICENSE` filename
- Documentation has been expanded and standardized in English
