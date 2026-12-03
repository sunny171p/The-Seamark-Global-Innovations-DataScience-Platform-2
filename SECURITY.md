# Security policy

## Reporting a vulnerability

If you find a security problem in this project, please report it privately. Do not open a public issue.

You can report it in either of these ways:

- Through GitHub's private vulnerability reporting: open the repository's Security tab and click "Report a vulnerability".
- By email to theseamarkglobalinnovations@gmail.com, with "Security" in the subject line.

Please include a description of the problem, the steps to reproduce it and the file or endpoint affected.

## How a report is handled

1. You get a first reply within 14 days, confirming the report has been received.
2. The maintainer reproduces the problem and tells you whether it is accepted as a vulnerability, and why.
3. An accepted problem is fixed on a private branch or in a GitHub security advisory draft, with a test that fails without the fix. The aim is a fixed release within 60 days of the report.
4. The fix is released, and a GitHub security advisory is published describing the problem, the versions affected and how to upgrade. A CVE is requested through GitHub where the problem warrants one.
5. You are told when the advisory goes public.

## Credit

Reporters are named in the security advisory and in `CHANGELOG.md` unless they ask to stay anonymous.

## Checking a release

From release 1.1.0 on, each GitHub release has three extra files: the source archive (`seamark-project2-<tag>.tar.gz`), its SHA-256 checksum and a Sigstore signature bundle (`.sigstore.json`). The release workflow (`.github/workflows/release.yml`) signs the archive with Sigstore's keyless signing, so the signature is tied to this repository's workflow, not to a key that could be copied.

To check a release, install cosign (https://docs.sigstore.dev/cosign/system_config/installation/), download the three files and run, replacing `<tag>` with the release tag:

```
cosign verify-blob seamark-project2-<tag>.tar.gz \
  --bundle seamark-project2-<tag>.tar.gz.sigstore.json \
  --certificate-identity "https://github.com/sunny171p/The-Seamark-Global-Innovations-DataScience-Platform-2/.github/workflows/release.yml@refs/tags/<tag>" \
  --certificate-oidc-issuer "https://token.actions.githubusercontent.com"
```

cosign prints `Verified OK` if the archive is the one the workflow signed. Any other result means the file has been changed or did not come from this repository; do not use it, and report it as in "Reporting a vulnerability" above.

## Supported versions

Only the latest release on the `main` branch receives security fixes.

## What this project protects, and what it does not

The project is designed to:

- keep customer personal data and credentials out of the public repository (see `.gitignore` and `DATA_PROVENANCE.md`);
- accept order webhooks only when Shopify's HMAC signature is valid;
- serve data through the API without changing anything;
- never call the network while the analysis pipeline runs.

It does not:

- authenticate API callers, because everything the API returns is already public in this repository;
- encrypt files on your own disk, so keep your copies of `raw_data/` and your `.env` files private;
- rate-limit requests itself; run it behind a host or proxy that does if you expose it to the internet.

`ASSURANCE_CASE.md` explains the threat model, trust boundaries and the weaknesses the code guards against.
