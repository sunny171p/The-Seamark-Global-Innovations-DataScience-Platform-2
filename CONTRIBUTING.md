# Contributing

Thank you for taking an interest in this project. Bug reports, questions and pull requests are all welcome.

## Reporting a bug or asking a question

Open an issue on GitHub: https://github.com/sunny171p/The-Seamark-Global-Innovations-DataScience-Platform-2/issues

Please include what you ran, what you expected and what happened instead. If a number looks wrong, say which output file and which row. Issues are public and searchable, so check whether someone has already reported the same thing.

Security problems are different. Please do not open a public issue for those; follow `SECURITY.md` instead.

## Making a change

1. Fork the repository and create a branch from `main`.
2. Make your change.
3. Run the test suite: `python -m pytest tests/ -v`
4. Run the linter: `ruff check --select F .`
5. Open a pull request against `main` and describe what changed and why.

GitHub Actions runs the tests and an end-to-end pipeline run on every pull request. A pull request is merged once both pass.

## Tests are required for new functionality

Every new stage, rule or calculation must come with automated tests in `tests/`. The tests in this project do not trust the pipeline's own arithmetic: they work the numbers out again from the raw or cleaned data and check that the saved output agrees. New tests should follow the same pattern.

A bug fix should include a test that fails without the fix and passes with it.

## Data

Never commit real customer data (names, emails, addresses) or credentials. Files holding real customer data are listed in `.gitignore`, and `DATA_PROVENANCE.md` explains where each data file comes from. If a change needs sample data, use clearly made-up rows, as in `tests/fixtures/ci_sample_data/`.

## Style

Plain Python, readable names, and a short comment at the top of each file saying why it exists. Keep changes small and focused on one thing.
