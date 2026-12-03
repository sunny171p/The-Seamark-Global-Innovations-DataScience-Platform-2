# Security assurance case

This file sets out why the project's security requirements are met: what needs protecting, who might attack it, where the trust boundaries are, which design principles were applied and which common weaknesses have been dealt with. `ARCHITECTURE.md` describes the parts named here.

## What needs protecting

1. Customer personal data (names, emails, addresses) in the raw Shopify order and customer exports, and in the cleaned files and DuckDB warehouse built from them.
2. Credentials: Shopify Admin API tokens and client secrets, the Shopify webhook signing secret, the Supabase service-role key, and the email app password used by the stock alerts.
3. The integrity of the published figures, so that a number in the dashboard, API or case study matches the raw data.

## Threats considered

- Someone on the internet sends crafted requests to the API or the webhook listener.
- Someone sends fake order webhooks to plant false data.
- A credential or customer file is committed to the public repository by mistake.
- A pull request changes code in a way that breaks the figures or adds a weakness.
- A dependency or GitHub Action is compromised or has a known vulnerability.

## Trust boundaries

| Boundary | What crosses it | Control |
|---|---|---|
| Internet to API | GET requests | Read-only routes; the one input (product handle) is checked against the list of known handles; unknown values get 404; Flask debug mode off |
| Internet to webhook listener | POST requests claiming to be from Shopify | HMAC-SHA256 signature checked on the raw body before anything else; constant-time comparison; all webhooks refused if the secret is not set |
| Shopify and other exports to `raw_data/` | CSV files from the store owner's accounts | Stage 1 cleaning, Pandera schema checks, tests that recompute figures from raw data |
| Developer machine to GitHub | Commits and pull requests | `.gitignore` for every file holding customer data or secrets; CI tests, pipeline run and lint on every pull request; CodeQL scanning |
| GitHub Actions | Workflow token | Token limited to `contents: read` |

## Secure design principles applied

- Least privilege. The CI token can only read. The API only reads. The pipeline makes no network calls at all.
- Fail-safe defaults. If the webhook secret is missing, the listener rejects every request instead of accepting unsigned ones. If a pipeline stage fails, `pipeline.py` exits with an error so CI fails.
- Complete mediation. Every webhook request is verified; there is no route around the check.
- Economy of mechanism. The pipeline is plain Python reading and writing local files. The API is a few short Flask routes with no database writes and no login system.
- Open design. Security relies on secrets kept outside the code, never on the code being hidden. The whole project is public.
- Separation of duties between parts. The live-network scripts are kept apart from `pipeline.py`, so running the analysis never sends or receives data.
- Input validation by allowlist. The API accepts only handles that exist in the cleaned product list. Webhook bodies are accepted only with a valid signature and must parse as JSON.

## Common weaknesses dealt with

| Weakness | Where it could happen | What the code does |
|---|---|---|
| CWE-22 path traversal | Webhook listener writing landing files | File names are the arrival time plus a random suffix; nothing from the request body goes into a path |
| CWE-208 timing side channel | Webhook signature check | `hmac.compare_digest` |
| CWE-345 data authenticity not verified | Fake webhooks | HMAC signature required |
| CWE-798 hard-coded credentials | All scripts | Credentials come from environment variables or `.env` files, which are gitignored |
| CWE-732 incorrect file permissions | `.env` written by `shopify_sync/setup_env.py` | Created with mode 0600 (owner only) |
| CWE-359 exposure of private personal data | Raw and cleaned customer files | Gitignored; CI uses clearly made-up sample orders instead |
| CWE-215 debug information exposure | Flask servers | `debug=False` in both servers; production API runs under gunicorn |
| CWE-89 SQL injection | API and warehouse | No SQL is built from request data; the API reads in-memory tables |

## Evidence

- GitHub CodeQL code scanning runs on the repository. Every finding it has reported so far has been fixed (see `CHANGELOG.md`).
- ruff's pyflakes rules run in CI and fail the build on any warning.
- `tests/test_api.py` checks the API's responses against the real data, including the 404 for an unknown handle.
- Dependabot watches the Python requirements files and the GitHub Actions used by the workflow.

## Known limits

- The API has no authentication, because everything it returns is already public in this repository.
- The webhook listener has no request rate limit of its own; it relies on the hosting platform.
- The bot-traffic flag works from city-level session counts in Shopify's export. It cannot see individual requests.
