# Security Policy

## Supported versions

This is a proof of concept. Only the latest commit on the default branch is
supported; there are no maintained release branches.

## Reporting a vulnerability

Please report security issues privately to the repository owner (for example
via GitHub's private vulnerability reporting / Security Advisories on the
repository, if enabled) rather than opening a public issue. Include steps to
reproduce and the impact you observed. Do not include real API keys or
personal data in a report.

## Secrets handling

- Real credentials belong only in a local `.env` file, which is git-ignored
  (`.env*`, except `.env.example`).
- `.env.example` contains placeholder values only — never put a real key,
  endpoint, or deployment name in it.
- If a key is ever committed, pushed, or shared: **rotate/revoke it first**,
  then clean up. Removing it from the latest commit is not enough, because it
  remains in git history and in any clones/forks. History rewriting is a
  maintainer decision and does not un-leak a published secret.
- The app reads Azure OpenAI / OpenAI settings from the environment and does
  not echo raw provider exceptions (which can contain endpoint/account
  details) to the UI.

## Deployment warnings

- **Custom-URL fetching is an SSRF-sensitive feature.** The app validates
  user-supplied URLs (`utils/url_safety.py`): public http/https only, no
  embedded credentials, no loopback/private/link-local IPs or internal
  hostnames, capped per run. It does **not** resolve DNS, so it cannot by
  itself prevent DNS-rebinding. Do not expose the app to untrusted users
  without authentication plus network egress controls (allow-list/proxy).
- **Streamlit has no built-in auth in this POC.** Run it locally or behind
  your own authenticated reverse proxy; don't publish it as-is.
- **AI features send extracted data to a third-party provider.** Don't feed
  personal, confidential, or scraped-without-permission data into AI chat or
  reports without the appropriate approvals and data-processing terms.
- **Scraping:** only collect data you are permitted to collect, respect
  Terms of Service / `robots.txt` / rate limits, and prefer official APIs.
  Sample data in this repo is synthetic and labelled as such.
