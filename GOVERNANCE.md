# Governance

## Who runs the project

Project 2 is maintained by Sunday Emmanuel Azeez (GitHub: sunny171p), founder of The Seamark Global Innovations Limited. He wrote the code and owns the repository.

## Roles

Maintainer. Reviews and merges pull requests, decides what goes into each release and when it ships, answers security reports (see `SECURITY.md`), keeps the roadmap (`ROADMAP.md`) up to date and enforces the code of conduct (`CODE_OF_CONDUCT.md`). The project has one maintainer at present.

Contributor. Anyone who opens an issue, reports a bug, reviews a change or sends a pull request. Contributors follow `CONTRIBUTING.md` and the code of conduct.

## How decisions are made

A change starts as an issue or a pull request, so the discussion is public. The maintainer makes the final decision and writes the reason in the issue or pull request. Anyone who disagrees can say so there, with evidence; a decision can be reopened if new facts come in.

Pull requests are merged only when the GitHub Actions checks pass (tests, the end-to-end pipeline run and the lint step).

## Becoming a maintainer

A contributor who has had several pull requests merged and has helped other people in issues can be invited to become a maintainer. The invitation is made in public, in an issue.

## Keeping the project going

The project is set up so that it can carry on if the maintainer is unable to:

- The code, history and issues are public on GitHub, and each release is archived on Zenodo (DOI 10.5281/zenodo.24684521), so anyone can fork the project from its last release.
- A second person is named as the GitHub account successor for sunny171p. If the maintainer dies or can no longer act, GitHub can pass the account's repositories to that person, who can then create and close issues, accept pull requests and publish releases.
- The repository holds no secrets. Every credential the code uses (Shopify, Supabase, email) is read from environment variables that each person running the code sets for themselves, so nothing has to be handed over for the code to keep working.
