# Changelog

All notable changes to this project are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0] - 2027-01-01

### Added

- Professional README (setup for Windows/macOS/Linux, configuration, data
  source honesty notes, troubleshooting, limitations/roadmap) and
  `docs/architecture.md` with Mermaid diagrams.
- Offline pytest suite (`tests/`) covering sentiment, data processing,
  recommendations, URL safety, and sample-data generation; GitHub Actions CI
  across Python 3.10–3.12.
- `.env.example` with placeholder variables, `requirements-dev.txt`,
  `pyproject.toml`, `.editorconfig`, MIT `LICENSE`, `CONTRIBUTING.md`,
  `SECURITY.md`, and this changelog.
- `OFFLINE_SAMPLE_MODE` to run/demo/test without network calls.
- SSRF guard (`utils/url_safety.py`) for custom-URL fetching, with a per-run
  URL cap and descriptive User-Agent.

### Changed

- Removed `.env` from the repository; `.gitignore` now ignores `.env*`
  (except `.env.example`) and generated `data/` / `outputs/`.
- Sample data is now explicitly labelled (`is_sample_data: true`) in output
  metadata, console messages, and documentation.
- AI features fail soft with a configuration hint when env vars are missing,
  and no longer echo raw provider exceptions to the UI.
- Core modules are stdlib-only at import time (pandas/requests/BeautifulSoup
  are imported lazily); importing `config.settings` no longer creates
  directories.
- Legacy `test_silent.py` moved to `scripts/smoke_check.py` so pytest does
  not collect it.

### Fixed

- `DataProcessor` average sentiment now reads `sentiment_score` (the field
  posts actually carry), CSV export returns `False` for unknown data types,
  and summary stats tolerate missing summaries.
- Recommendations prioritisation now orders impact correctly
  (high > medium > low).
- Sentiment keyword extraction returns deterministic first-seen order.

## [0.1.0]

- Initial proof of concept: Streamlit UI, social/Ookla data collection with
  sample fallbacks, rule-based sentiment and recommendations, JSON/CSV/Excel
  exports, and optional Azure OpenAI / OpenAI reporting.
