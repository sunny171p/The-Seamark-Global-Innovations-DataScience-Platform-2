# Contributing

Thank you for taking an interest in this project. Bug reports, questions and pull requests are all welcome. Everyone taking part follows the code of conduct in `CODE_OF_CONDUCT.md`, and `GOVERNANCE.md` explains who decides what.

## Reporting a bug or asking a question

Open an issue on GitHub: https://github.com/sunny171p/The-Seamark-Global-Innovations-DataScience-Platform-2/issues

Please include what you ran, what you expected and what happened instead. If a number looks wrong, say which output file and which row. Issues are public and searchable, so check whether someone has already reported the same thing.

Security problems are different. Please do not open a public issue for those; follow `SECURITY.md` instead.

## Setting up a development copy

You need Python 3.12 and git.

```
git clone https://github.com/sunny171p/The-Seamark-Global-Innovations-DataScience-Platform-2.git
cd The-Seamark-Global-Innovations-DataScience-Platform-2
python -m venv .venv
.venv\Scripts\activate        # Windows; on macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt
cp tests/fixtures/ci_sample_data/orders_export.csv raw_data/orders_export.csv
cp tests/fixtures/ci_sample_data/customers_export.csv raw_data/customers_export.csv
python pipeline.py
python -m pytest tests/ -v
```

The two `cp` lines copy in made-up sample orders, because the real order and customer files hold personal data and are never in the repository. On Windows, use `copy` in place of `cp` and backslashes in the paths.

## Making a change

1. Fork the repository and create a branch from `main`.
2. Make your change.
3. Run the test suite: `python -m pytest tests/ -v`
4. Run the linter: `ruff check --select F .`
5. Open a pull request against `main` and describe what changed and why.

GitHub Actions runs the tests (with a coverage report), the lint check and an end-to-end pipeline run on every pull request. A pull request is merged once all of them pass.

## Tests are required for new functionality

Every new stage, rule or calculation must come with automated tests in `tests/`. The tests in this project do not trust the pipeline's own arithmetic: they work the numbers out again from the raw or cleaned data and check that the saved output agrees. New tests should follow the same pattern.

A bug fix must include a test that fails without the fix and passes with it.

## Coding standards

- Python code follows PEP 8 (https://peps.python.org/pep-0008/).
- ruff's pyflakes rules (`--select F`: undefined names, unused imports, unused variables and similar) are enforced automatically. CI fails on any warning, so a pull request with one cannot be merged.
- Readable names, and a short comment at the top of each file saying why it exists.
- Money and other figures that are published must be recomputed in a test, never only printed.
- Never commit real customer data (names, emails, addresses) or credentials. Files holding real customer data are listed in `.gitignore`, and `DATA_PROVENANCE.md` explains where each data file comes from. If a change needs sample data, use clearly made-up rows, as in `tests/fixtures/ci_sample_data/`.
- Read credentials from environment variables; never write them into code.
- Keep changes small and focused on one thing.
