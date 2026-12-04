# Contributing

Thank you for helping improve Persian Number To Words.

## Development Setup

Create a virtual environment and install the repository's development tools:

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -e .
.venv/Scripts/python -m pip install pytest pytest-cov ruff build
```

## Quality Checks

Before submitting a pull request, run:

```bash
pytest
pytest --cov=persian_number_to_words --cov-report=term-missing
ruff check .
ruff format --check .
python -m build
```

## Contribution Guidelines

- Preserve backward compatibility for public imports and existing CLI arguments.
- Add focused regression tests for bug fixes.
- Keep conversion logic separate from CLI, model, and GUI concerns.
- Use type hints and clear docstrings.
- Avoid wildcard imports and unnecessary runtime dependencies.
- Keep Persian and English behavior symmetrical where the feature applies.
- Document financial rounding and scale behavior in `README.md`.

## Pull Requests

1. Create a focused branch.
2. Add or update tests before changing behavior.
3. Run the complete local quality checks.
4. Describe the bug or feature and include observable input/output examples.
