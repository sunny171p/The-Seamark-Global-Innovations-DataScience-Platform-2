# Seamark Global Innovations — Post-Launch Data Science Project (Project 2)

[![CI](https://github.com/sunny171p/The-Seamark-Global-Innovations-DataScience-Platform-2/actions/workflows/ci.yml/badge.svg)](https://github.com/sunny171p/The-Seamark-Global-Innovations-DataScience-Platform-2/actions/workflows/ci.yml) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24684521.svg)](https://doi.org/10.5281/zenodo.24684521) [![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17340/badge)](https://www.bestpractices.dev/projects/17340)

Author: Sunday Emmanuel Azeez

This is a real-data analysis of Seamark's relaunched Shopify store. It covers product classification, pricing integrity, the checkout funnel and bot-traffic adjustment, forecast-vs-actual revenue, omnichannel visibility, and affiliate signups, all served through a numbered pipeline, a Flask API, and a Streamlit dashboard. Every number traces back to a real export listed in `DATA_PROVENANCE.md`. Nothing on the dashboard, in the API, or in `outputs/` is simulated. The point of this README is that anyone can clone it, install it, and run the whole thing without hitting an error, not just someone who's been following along the whole time.

## Live demo

Both of these run against this project's own real, non-PII data -- the same committed `cleaned_data/` and `outputs/` CSVs the pipeline produces, nothing simulated, nothing entered by hand:

- **Dashboard:** https://the-seamark-global-innovations-datascience-platform-2-knkjlrym.streamlit.app
- **API:** https://seamark-api.onrender.com (try `/health`, `/products`, `/forecast/summary`, `/pipeline/health`)

The API is on a free instance and spins down after inactivity, so the first request after a while can take up to a minute to wake it back up -- that's Render's free tier, not a bug.

Both of these redeploy automatically on every push to `main` -- a webhook on this repo triggers each one, so what's live always matches what's on GitHub, not a stale snapshot from whenever they were first set up.

## Dashboard

These are full-page captures of every section in `streamlit run dashboard/app.py`, taken from a live run against this project's own real data. No mockups. If you want to regenerate them after a data refresh, see `dashboard/capture_screenshots.py`.

### Overview
![Overview](assets/dashboard/overview.png)

### Products & Pricing
![Products & Pricing](assets/dashboard/products_pricing.png)

### Funnel & Checkout
![Funnel & Checkout](assets/dashboard/funnel_checkout.png)

### Omnichannel
![Omnichannel](assets/dashboard/omnichannel.png)

### Affiliates
![Affiliates](assets/dashboard/affiliates.png)

### AI Forecast
![AI Forecast](assets/dashboard/ai_forecast.png)

### Pipeline Health
![Pipeline Health](assets/dashboard/pipeline_health.png)

### Stock Alerts
![Stock Alerts](assets/dashboard/stock_alerts.png)

## How data actually flows through this

```mermaid
flowchart TD
    subgraph SRC["Data sources"]
        SHOPIFY(["Shopify Admin API (live)"])
        MANUAL["Manual exports (traffic, UpPromote, Google Merchant Center)"]
        OLIST(["Olist dataset (external, real, static)"])
    end

    SHOPIFY -->|"shopify_sync/refresh_raw_data.py"| RAW
    MANUAL --> RAW
    OLIST --> RAW

    RAW["raw_data/ products, orders, customers, traffic, affiliates, external_olist/"]

    RAW -->|"python pipeline.py (10 numbered stages)"| ANALYTICS["analytics/ cleaning, classification, pricing integrity, funnel, forecast check, catalog-vs-sales, external benchmark, health check"]

    ANALYTICS --> CLEANED["cleaned_data/"]
    ANALYTICS --> OUTPUTS["outputs/ (CSV summaries + charts)"]

    CLEANED --> DASH["dashboard/app.py (Streamlit)"]
    OUTPUTS --> DASH
    CLEANED --> API["api/main.py (Flask JSON API)"]
    OUTPUTS --> API
    CLEANED --> SUPA["supabase/sync_to_supabase.py"]
    OUTPUTS --> SUPA
    SUPA --> HOSTED(["Supabase (optional hosted dashboard)"])

    RAW -.->|"independently re-derives every number"| TESTS["tests/ (pytest safety net)"]
    CLEANED -.-> TESTS
    OUTPUTS -.-> TESTS

    SHOPIFY -->|"stock_alerts/check_stock.py (weekly, live, separate from pipeline.py)"| ALERT["Email + desktop stockout alert"]

    DASH -.->|"capture_screenshots.py"| SHOTS["assets/dashboard/*.png (for this README)"]
```

Two things worth pointing out about this shape on purpose. First, `stock_alerts/` is drawn going straight from the live Shopify API to an alert, bypassing `pipeline.py` entirely — that's deliberate, covered in the "Quick start — stock alerts" section below, since `pipeline.py` should never silently hit the network. Second, `tests/` reads from `raw_data/`, `cleaned_data/`, and `outputs/` at the same time and checks them against each other, not just against a single stage's own output — that's what "independently re-derives every number" means in practice, and it's why a passing test suite is worth more here than a script that just ran without crashing.

## Project structure

```
analytics/     10 numbered stages — the actual analysis (run via pipeline.py)
api/           Flask API that serves the pipeline's outputs as JSON
dashboard/     Streamlit dashboard — the single-screen view of everything
supabase/      Optional: push pipeline outputs to Supabase for a hosted dashboard
stock_alerts/  Optional: weekly live Shopify stock check, with email +
               desktop out-of-stock alerts — separate from pipeline.py
               on purpose, since it's the one thing here that calls a
               live API instead of reading a dated export
tests/         pytest suite — re-derives every number independently and checks it
raw_data/      Real Shopify/UpPromote/Google Merchant Center exports, plus
               raw_data/external_olist/ — a real external dataset used only
               for one labelled comparison chart, never blended into
               Seamark's own numbers (see DATA_PROVENANCE.md)
cleaned_data/  Stage 1's output — the cleaned products/orders/customers
outputs/       Every other stage's output CSVs — what the API/dashboard read
```

There isn't one single `requirements.txt` for the whole project. The pipeline, the API, the dashboard, and the Supabase sync each have their own, because most people running this only need one of them. Install whichever one you actually need, following the steps below.

## Quick start — analytics pipeline only

```
pip install -r requirements.txt
python pipeline.py
python -m pytest tests/ -v
```

`pipeline.py` runs all 10 stages in order and prints `[OK]` or `[FAIL]` for each one at the end. If a stage fails with `ModuleNotFoundError`, it just means a package from `requirements.txt` isn't installed in whichever Python environment you're running. Re-run the `pip install` line above, in that same environment, and try again.

The test suite doesn't trust the pipeline's own arithmetic. Every test file recomputes its numbers independently from `raw_data/`/`cleaned_data/` and checks that the saved output agrees. So a passing suite means the outputs are actually correct, not just that the scripts ran without crashing.

**A fresh clone won't have `raw_data/orders_export.csv` or `raw_data/customers_export.csv`.** Those two carry real customer names and emails, so they're gitignored on purpose -- see `DATA_PROVENANCE.md` for what every raw file is and `CASE_STUDY.md` for why real customer data gets kept out of git specifically. Two ways to actually run the pipeline without them:

- **Your own data.** Export your own store's orders and customers from Shopify Admin (native export format) and drop them into `raw_data/` under those exact filenames.
- **Made-up data, so you can try this right now.** Copy the same synthetic files the CI workflow already runs against on every push:
  ```
  cp tests/fixtures/ci_sample_data/orders_export.csv raw_data/orders_export.csv
  cp tests/fixtures/ci_sample_data/customers_export.csv raw_data/customers_export.csv
  ```
  Then `python pipeline.py` runs the real code end to end against three made-up orders referencing real product SKUs -- see `tests/fixtures/ci_sample_data/README.md` for exactly what's in them and why. This is the same thing `.github/workflows/ci.yml`'s `pipeline-smoke-test` job does on every push, so you know in advance it works.

## Quick start — dashboard

```
python pipeline.py                     # if you haven't already
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

Full details, including the optional Supabase-backed setup for a hosted dashboard, are in `dashboard/README.md`.

## Quick start — API

```
pip install -r api/requirements.txt
python api/main.py
```

`python api/main.py` starts Flask's own development server, which is fine on your own machine. The live API on Render runs behind gunicorn instead:

```
gunicorn --chdir api --bind 0.0.0.0:5050 --workers 1 --threads 4 main:app
```

One worker with four threads keeps memory inside a 512 MB instance, since each extra worker loads its own copy of pandas and the data.

Full endpoint list and honest-scope notes are in `api/README.md`.

## Quick start — stock alerts (optional)

Everything above reads a dated CSV export. This one's different: it checks your **live** Shopify inventory once a week and emails plus notifies you if anything's hit 0 stock. It needs your own Shopify Admin API credentials, so it's opt-in and not part of `pipeline.py`. Full setup (getting a Shopify token, an email app password, and scheduling it weekly on Windows) is in `stock_alerts/README.md`.

## If something fails on a fresh machine

1. If the failure is a `FileNotFoundError` for `raw_data/orders_export.csv` or `raw_data/customers_export.csv`, that's not a bug -- see "Quick start -- analytics pipeline only" above. Those two are gitignored on purpose and a fresh clone never has them.
2. Check you're installing into the same Python environment you're running scripts from. Running `pip install X` in one environment and `python script.py` in another is the most common cause of a `ModuleNotFoundError` that looks like a real bug but isn't.
3. Run the pipeline stage that failed on its own (`cd analytics && python 0X_whatever.py`) to see the full traceback, rather than the trimmed error `pipeline.py` prints.
4. Run stages in order. `pipeline.py` does this for you automatically, but running an analytics script by hand out of order (Stage 4 before Stage 1, say) will fail, because later stages read earlier stages' output files.
5. Nothing here reads from or writes to any path outside this project folder, and nothing is hardcoded to a specific machine or OS. If you hit a path error, it's almost certainly #4, not some difference in your environment.

## Honest scope — read before trusting a number for something real

This project is deliberately conservative about what it claims:

- The AI Forecast is a real **store-wide** revenue forecast (from Project 1's Prophet model), checked against real actual revenue. It's not a per-product prediction. This store has 7 real orders across 275 products, nowhere near enough history for a per-SKU forecast that wouldn't just be fabricated precision.
- Affiliate numbers are UpPromote signup and engagement counts, not order attribution. UpPromote's export doesn't have an order-reference column to attribute from.
- Bot-traffic flagging is a documented heuristic (data-center-town matching), not a claim of certainty. See `BOT_MITIGATION_README.md` for how it works.
- No static inventory-quantity export exists, so nothing in the core pipeline or dashboard claims a dead-stock or stockout count from a dated file. The one exception is the optional `stock_alerts/` add-on. It reads real, live stock levels straight from Shopify's Admin API, but only once you've set up your own Shopify credentials for it (see `stock_alerts/README.md`). It's opt-in, not part of the core pipeline's own data.
- The external category benchmark (Olist Brazilian E-Commerce dataset, 2016–2018) is a labelled reference point against one large, real, unrelated business. It's not a prediction, and it's never used to adjust the AI Forecast or any other Seamark number.

`DATA_PROVENANCE.md` has the full source-by-source breakdown of every raw file used, what was verified against what, and what was explicitly excluded and why.

## Background: Project 1 and Project 2

Project 1 came first, before the store had taken a single real order. It cleaned up the raw Shopify product export, sorted 316 products into categories, and audited every price for the "compare at" trick stores use to fake a discount. It benchmarked prices against Amazon UK, looked at traffic and affiliate signups, and built a Prophet forecasting model. There was no real sales history yet, so that forecast ran on a synthetic order series just to prove the engine worked. The biggest thing it turned up: roughly 95.6% of price-checked products had a discount the pricing data didn't actually support. Worth catching before customers start noticing.

Project 2 is what happens once the store actually goes live. Same checks, mostly: pricing integrity, the funnel, traffic, competitive pricing, affiliates. But now against real orders instead of a pre-launch snapshot, with a bot-traffic adjustment added so the funnel numbers don't get skewed by fake sessions. It compares what's in the catalog against what people are actually buying, and it pulls fresh data straight from Shopify through `shopify_sync` instead of someone exporting a CSV by hand every time. There's a full test suite too, one that re-derives every number independently rather than trusting the pipeline's own math. And at one point real customer data ended up in the repo's git history by mistake. That got fixed, and it's written up here instead of quietly buried, because it's a real lesson worth passing on.

## Forking this for your own store

Point it at your own Shopify export and a few things just come with it. A pricing-integrity check most small stores never bother running, the kind that catches a "sale" badge that isn't really a sale, which is a trust problem and possibly a compliance one. A funnel analysis that already knows to filter out bot traffic, so your conversion rate isn't quietly lying to you. A catalog-vs-sales comparison, one number that tells you whether you're stocking the wrong mix. A forecasting engine that's honest about what it can and can't predict; it won't pretend to know per-product numbers once your order history is too thin for that. A weekly stock-alert script instead of paying for one. And a test suite plus a provenance habit baked in already, so a change you make later gets caught fast if it breaks something, and your customers' data doesn't quietly end up somewhere public the way it briefly did here.

## Past the CSV pipeline: a small data engineering layer

Everything above still works exactly as described, `pipeline.py`, the CSVs, the test suite that recomputes its own numbers, none of that changed or got replaced. What sits on top of it now is a second layer that most small-store projects skip, added deliberately to show the shape a bigger version of this would need to take, not because eleven real orders actually require it yet. Worth saying plainly, since a reviewer who knows this space will notice the mismatch between the tooling and the order volume, and the honest answer is that it's there on purpose, built ahead of the data rather than because of it.

**A queryable warehouse.** `warehouse/build_duckdb.py` loads every CSV in `cleaned_data/` and `outputs/` into a single local DuckDB file. No server, no credentials, nothing to host, just a file that turns "open two CSVs and join them in pandas" into one SQL query. It's the same numbers, just queryable. Re-running it is genuinely idempotent -- same tables, same rows, every time, including cleaning up a table whose CSV no longer exists -- proven by `tests/test_warehouse.py` rather than just claimed. See `warehouse/README.md` for what that means in practice and why this is a full-refresh load rather than an incremental one, on purpose.

**A dbt project.** `dbt_seamark/` reads from that same DuckDB file and answers one question a second way, in SQL instead of pandas: how the catalog compares to what actually sold, category by category. It's built to be checked against `analytics/09_catalog_vs_sales_mix.py`'s own answer, not to replace it, the same independent-verification habit the test suite already follows, just in a different tool. It also generates a real, browsable lineage graph and documentation site with one command, `dbt docs generate && dbt docs serve`.

**Schema validation with Pandera.** `quality/validate.py` checks that `cleaned_data/`'s files still have the shape every downstream script expects, right column names, no negative prices, no unexpected financial status, before a silent schema drift has the chance to cause a confusing error three stages later instead of a clear one immediately. It deliberately never prints the contents of a failed row from `orders_clean.csv`, since that file can carry a real customer's data, only which column failed and why.

**Docker Compose.** `docker-compose.yml` runs the dashboard and the API together with one command, `docker compose up --build`, for anyone who'd rather not worry about matching a local Python version. It expects `cleaned_data/` and `outputs/` to already exist, run `python pipeline.py` first, same as always, and mounts them in rather than baking any real data into an image.

**A Shopify webhook listener.** `shopify_sync/refresh_raw_data.py` is still how this project pulls data, on demand, in batches. `shopify_sync/webhook_listener.py` is the other way to do it: Shopify posts to it the instant a real order happens, instead of waiting to be asked. It verifies the request actually came from Shopify, then lands the raw event as its own JSON file under `raw_data/webhook_events/`, gitignored, same as every other real-customer-data file here. `shopify_sync/fold_webhook_events.py` is the separate second step that turns those landed files into rows appended to `orders_export.csv`. Splitting receiving from transforming like that turned out to matter for real, not just on paper, once this actually got tested end to end. A real webhook subscription, registered in Shopify's own admin, tunnelled out to a local run with ngrok, fired through Shopify's own "send test notification" button. The signature check passed. The event landed as a file. The fold step picked it up and appended it correctly. That same test also caught something worth catching before it mattered rather than after, and the full story's in `CASE_STUDY.md`.

**A real dependency graph, not just a fixed script order.** `pipeline.py` runs all ten stages one at a time, in one fixed order -- genuinely fine at this project's real size, but not how this would actually get run at a bigger one. `orchestration/prefect_flow.py` is a second way to run the exact same ten scripts, unchanged, using Prefect to express which stages can run at the same time because neither needs the other's output (five of them do, once Stage 1's done) and which genuinely have to wait their turn, plus an automatic retry on a transient failure instead of the whole run just dying. See `orchestration/README.md` for the actual dependency graph and how to run it, including an honest note on what could and couldn't be verified before this was called done.

## Testing it at 99,441 orders

Seven real orders can't show whether the logic holds at volume, so `scale_check/` runs parts of the pipeline against the Olist data set already in `raw_data/external_olist/` (99,441 orders, 112,650 order lines, 32,951 products). Both scripts were run on a Windows laptop, and their full output is saved next to them.

**`scale_check/olist_scale_check.py`** answers the stage 9 question twice, once in pandas following `09_catalog_vs_sales_mix.py` and once in SQL following the dbt mart (joined on `product_id`, the stable key the mart's own comment asks for). The two agreed on all 72 categories: product counts matched exactly and revenue matched to the centavo at 13,221,498.11 BRL. On DuckDB 1.5.5 the SQL version took a median of 48 ms against 76 ms for pandas. Output: `scale_check/scale_check_result.txt`.

**`scale_check/olist_stage1_stage4_check.py`** asks stage 1's data-quality questions and repeats stage 4's forecast-against-actual comparison. Olist's keys were clean, but 775 orders had no order lines and 8 orders marked delivered had no delivery date. Prophet, trained on January 2017 to June 2018, forecast the next 41 days to within 0.1% in total, while its average daily error was 30.4%. Output: `scale_check/stage1_stage4_result.txt`.

Stages 1, 4, 9 and 10 now have a test at this size. The other six need data Olist doesn't have (product titles, website sessions, crossed-out prices and costs, Google Shopping data, affiliate sign-ups), and stage 8 checks the other stages' outputs.

```
python scale_check/olist_scale_check.py
python scale_check/olist_stage1_stage4_check.py   # needs prophet
```

## Cash flow forecasting (a separate tool built on the same Shopify app)

![Cash forecast dashboard (sample data)](assets/cash_forecast/dashboard.png)

*The screenshot uses sample data, not Seamark's real figures.*

Before writing any code for this one, I sat down to work out what actually worries small online sellers about money. I read through the Shopify Community forums and Reddit (r/shopify, r/ecommerce and r/smallbusinessuk), then went through reviews of the tools sellers already pay for, one by one: Shopify App Store reviews for profit apps like TrueProfit, BeProfit and A2X, G2 reviews, and cash flow tools like Float, Agicap and Cash Flow Frog. I also posted questions on Medium, DEV and Bluesky to hear from sellers and developers directly.

The same problems kept coming up. Shopify holds or delays payouts and sellers only find out when the money doesn't arrive. VAT bills land as a surprise. It's hard to tell whether you can afford a stock order before you place it. Most tools show profit, not cash, and a store can be profitable on paper and still run out of money in the bank. The proper cash flow tools are built and priced for bigger companies.

So I built a 13-week cash forecast for small UK sellers. It shows the lowest point your cash will reach and when, warns you before it drops below zero or below a safety buffer, and lets you test "what if my payout is two weeks late?" and "can I afford this stock order?" before committing. It also knows UK VAT due dates.

**Shopify.** It reuses this project's Shopify app from the Dev Dashboard, with two extra read-only scopes (`read_shopify_payments_payouts` and `read_shopify_payments_accounts`). That lets it read payouts already paid, payouts on their way and the balance waiting to be paid out. It can't change anything in the store, and there are no CSV exports to download by hand.

**Render.** The online version runs on Render, the same host as this project's API. It keeps the dashboard up 24/7 behind a password and rebuilds the forecast from Shopify whenever it's opened and is more than 30 minutes old. It can also rebuild the moment Shopify reports a paid order, through a signed webhook. The Shopify keys live in Render's settings, never in code.

**Locally.** Windows Task Scheduler runs the same forecast every morning at 8:00 and keeps a log of each run. The bank balance only needs entering once; after that each new payout and planned cost is added to it automatically.

**Why the code is in a private repository.** Everything else in this project is public under MIT, so anyone can copy it. The forecaster is different: I'm developing it into a paid Shopify app for other small sellers, so its code stays private while this README shows what it does and how it was built. The next steps are letting other stores install it through Shopify's normal install flow, giving each seller a simple form instead of a settings file, storing each store's data separately, and charging through Shopify's own billing. Before building all of that I want a handful of small sellers to try the current version and tell me whether it's worth paying for.

It's plain Python with no third-party packages and has its own test suite (34 tests), covering the money maths, VAT dates, the Shopify connection, the balance roll-forward and the web service's password and webhook checks.

## How to cite

This project is archived on Zenodo with a permanent DOI: [10.5281/zenodo.24684521](https://doi.org/10.5281/zenodo.24684521). `CITATION.cff` holds the full citation details, and GitHub's "Cite this repository" button reads it.

> Azeez, S. E. (2026). *Seamark Ecommerce Intelligence Pipeline* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.24684521

## License

MIT — see `LICENSE`. Fork it, run it against your own store, adapt it for your own portfolio; the one condition is that the copyright notice in `LICENSE` stays intact in any copy.
