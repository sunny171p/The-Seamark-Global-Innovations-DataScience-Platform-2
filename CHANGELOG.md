# Changelog

All notable changes to this project are recorded here. Version numbers follow Semantic Versioning (https://semver.org).

## [Unreleased]

- The dashboard shows the checkout conversion rate as a range (1.007% to 1.643%) instead of one bot-adjusted figure, since the bot flag is a city-matching heuristic. Added `conversion_range()` to `analytics/bot_detection.py`, with tests.

## [1.1.0] - 2026-12-03

- Added a Kaggle notebook that runs four of the pipeline's checks on 99,441 Olist orders (`notebooks/olist-checking-every-number-twice.ipynb`).
- Documented running the API with gunicorn in production, matching the Render start command.
- Added `CONTRIBUTING.md`, `SECURITY.md` and this changelog.
- Fixed all CodeQL findings (webhook file names, owner-only .env, read-only CI token) and the seven ruff warnings; the lint step now blocks the build.
- Earned the OpenSSF Best Practices passing badge.
- Added `CODE_OF_CONDUCT.md`, `GOVERNANCE.md`, `ROADMAP.md`, `ARCHITECTURE.md` and `ASSURANCE_CASE.md`.
- Set out the vulnerability handling steps and reporter credit in `SECURITY.md`, and the coding standards and development set-up in `CONTRIBUTING.md`.
- Turned on Dependabot for the Python requirements files and GitHub Actions.
- Releases are signed with Sigstore by a new release workflow; `SECURITY.md` explains how to check one.
- CI measures coverage across the test suite and a full pipeline run (84%).

## [1.0.0] - 2026-11-30

First public release, archived on Zenodo (DOI 10.5281/zenodo.24684521).

- Ten-stage analytics pipeline (`pipeline.py`): data cleaning, product classification, bot-adjusted checkout funnel, forecast against actual, pricing integrity and margins, channel visibility, affiliates, pipeline health check, catalogue against sales mix, and an external benchmark on the Olist data set.
- DuckDB warehouse, dbt project, Pandera schema checks and a Prefect flow.
- Flask API and Streamlit dashboard.
- pytest suite that rebuilds the published figures from raw data, run on every push by GitHub Actions.
- Scale checks on 99,441 Olist orders: pandas and SQL agree on all 72 categories.
- `CITATION.cff` for citing the software.

No security vulnerabilities were reported or fixed in this release.
