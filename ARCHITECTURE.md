# Architecture

This file describes how the parts of Project 2 fit together and where data crosses from one part to another. The diagram in `README.md` ("How data actually flows through this") shows the same thing as a picture.

## Components

| Folder | What it is | Network access |
|---|---|---|
| `raw_data/` | Exports from Shopify, UpPromote, Google Merchant Center and the public Olist data set | None |
| `analytics/` and `pipeline.py` | Ten numbered stages, run in order by `pipeline.py`. Each stage reads files and writes files | None |
| `cleaned_data/`, `outputs/` | The pipeline's results, as CSV files and charts | None |
| `quality/` | Pandera schema checks on the cleaned data | None |
| `warehouse/`, `dbt_seamark/`, `orchestration/` | DuckDB warehouse built from the CSV files, dbt models on top of it, and a Prefect flow that runs the steps | None |
| `api/` | Flask JSON API. Read-only: every route is a GET, and the data is loaded once at start-up | Serves HTTP |
| `dashboard/` | Streamlit dashboard reading the same files | Serves HTTP |
| `shopify_sync/` | `refresh_raw_data.py` downloads exports from the Shopify Admin API. `webhook_listener.py` receives order webhooks from Shopify | Outbound to Shopify; the listener serves HTTP |
| `stock_alerts/` | Weekly stock check against the live Shopify Admin API, with an email alert | Outbound to Shopify and the mail server |
| `supabase/` | Optional copy of the outputs to Supabase for a hosted dashboard | Outbound to Supabase |
| `tests/` | pytest suite that works the published figures out again from the raw data | None |

## How data moves

1. Exports land in `raw_data/`, either by hand or through `shopify_sync/refresh_raw_data.py`.
2. `python pipeline.py` runs the ten stages. Each stage reads the files the earlier stages wrote, so they must run in order. The pipeline exits with a non-zero code if any stage fails.
3. The API, the dashboard and the Supabase sync read `cleaned_data/` and `outputs/`. None of them change those files.
4. The tests read `raw_data/`, `cleaned_data/` and `outputs/` together and check that they agree.

The pipeline never touches the network. The parts that do (`shopify_sync/`, `stock_alerts/`, `supabase/`) are separate scripts that a person runs on purpose.

## Where untrusted input enters

- The API takes one value from the caller: the product handle in `/products/<handle>`. It is looked up in the list of known handles, and anything not in the list gets a 404.
- The webhook listener accepts POST requests from the internet. It checks the Shopify HMAC signature on the raw body before reading anything else and returns 401 if the check fails. Nothing from the body is used in a file name.
- Exports in `raw_data/` come from the store owner's own accounts. Stage 1 cleans them and the Pandera schemas check their shape.

`ASSURANCE_CASE.md` explains the security reasoning in more detail.

## Configuration and secrets

Credentials are read from environment variables or from a `.env` file next to the script that needs them. Every `.env` file is listed in `.gitignore`. `dashboard/`, `shopify_sync/` and `stock_alerts/` each have a `.env.example` showing the names without values. `shopify_sync/setup_env.py` writes its `.env` file with owner-only permissions.

## Tests and CI

`.github/workflows/ci.yml` runs on every push and pull request to `main`. The `test` job runs the pytest suite with a coverage report and then the ruff lint check. The `pipeline-smoke-test` job runs `pipeline.py` end to end against made-up sample orders.
