# Contributing

Thanks for your interest in improving this proof of concept.

## Getting started

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env             # optional; only for AI features
streamlit run app.py
```

## Ground rules

- **Never commit secrets.** Real keys belong in `.env` (git-ignored).
  `.env.example` must contain placeholders only. If you ever commit a key,
  rotate it immediately and tell the maintainer.
- **Never commit scraped personal data.** Generated files go in `data/` /
  `outputs/` (git-ignored). Test fixtures must be synthetic.
- **Label sample data as sample data.** Anything generated rather than
  collected live must carry `is_sample_data: true` in its metadata and be
  described honestly in the UI/README.
- **Respect source terms.** Only add collectors for data you are allowed to
  collect; honour Terms of Service, `robots.txt`, and rate limits, and prefer
  official APIs over scraping.
- **Keep the core offline-testable.** Sentiment, processing, recommendations,
  and sample-data paths should stay stdlib-only and deterministic where
  practical; heavy or network dependencies belong behind lazy imports.

## Making changes

1. Create a branch from `main`.
2. Keep changes focused; update the README/docs when behaviour changes.
3. Add or update tests in `tests/` for core-logic changes. Tests must run
   offline with sample data and no API keys:

   ```bash
   python -m pytest -q
   ```

4. Byte-compile before pushing: `python -m compileall -q app.py analysis config recommendations scrapers utils`
5. Open a pull request describing what changed, why, and how you tested it.
   CI runs the test suite on Python 3.10–3.12.

## Style

- Python 3.10+, 4-space indent (see `.editorconfig`).
- Small functions, clear names, docstrings on public classes/functions.
- Prefer returning readable error messages in the UI over echoing raw
  exception text (which can leak endpoints or account details).
