# Customer Insights AI POC

A Streamlit proof of concept that collects network-performance and
customer-feedback data, scores sentiment, and turns it into prioritised,
actionable recommendations — with optional AI-generated reports and chat
(Azure OpenAI / OpenAI) when you configure your own API keys.

> **Status: proof of concept.** It runs end-to-end offline with clearly
> labelled sample data and needs **no API keys** for the core demo. Parts of
> the data layer are synthetic (see [Data sources & honesty notes](#data-sources--honesty-notes))
> and there is no trained ML/churn model yet. See [Limitations & roadmap](#limitations--roadmap).

## What it does

A product/support team for home-networking equipment (the sample content is
modelled on Nokia routers/gateways) can:

1. Pick keywords, a timeline, and data sources in the sidebar.
2. Run an extraction that gathers feedback posts and network-performance rows.
3. See a summary dashboard: post counts, average sentiment, severity and
   issue-type breakdowns, and performance metrics.
4. Explore the raw structured JSON, and export results as JSON, CSV, or Excel.
5. Optionally ask an AI assistant questions about the extracted data and
   generate narrative insight reports (requires your own Azure OpenAI or
   OpenAI credentials).

## Use cases

- **Voice-of-customer triage** — spot recurring complaint themes (connectivity,
  coverage, firmware, support) and how severe they are.
- **Network-quality benchmarking** — compare download/upload/latency figures
  across countries or products.
- **Support & product planning** — convert issue patterns into prioritised
  recommendations with impact/effort/timeline estimates.
- **Demo / interview POC** — a self-contained example of a
  collect → process → analyse → recommend pipeline with a web UI.

## Features

- Streamlit web UI (`app.py`) with sidebar configuration and timeline filters
  (7/30/90 days, 1 year, custom range).
- Three data sources: social-feedback sample data, Ookla Speedtest Global
  Index (live attempt with labelled sample fallback), and user-supplied
  custom URLs (public http/https only, capped per run).
- Rule-based sentiment analysis (`analysis/sentiment_analyzer.py`) — lexicon
  scoring with intensifiers, no model download, fully offline.
- Data processing and summary statistics (`analysis/data_processor.py`),
  including CSV export.
- Rule-based recommendations engine (`recommendations/`) mapping performance,
  sentiment, and issue signals to prioritised actions.
- Optional AI chat and report generation via Azure OpenAI / OpenAI.
- JSON / CSV / Excel (openpyxl) downloads.
- Offline sample mode (`OFFLINE_SAMPLE_MODE=true`) for demos and CI.
- Test suite that runs offline with sample data — no keys, no network.

## Architecture

```mermaid
flowchart LR
    subgraph UI["Streamlit UI (app.py)"]
        A[Sidebar: keywords,<br/>timeline, sources]
        B[Dashboard, JSON viewer,<br/>exports, AI chat]
    end

    subgraph Sources["Data sources (scrapers/)"]
        C[SocialMediaScraper<br/>synthetic sample posts]
        D[OoklaScraper<br/>live Global Index attempt<br/>+ labelled sample fallback]
        E[Custom URLs<br/>validated public pages]
    end

    subgraph Core["Core logic"]
        F[DataProcessor<br/>summaries & CSV]
        G[SentimentAnalyzer<br/>rule-based lexicon]
        H[RecommendationsEngine<br/>rule-based actions]
    end

    I[(data/ JSON files)]
    J[Azure OpenAI / OpenAI<br/>optional, your keys]

    A --> C & D & E
    C & D & E --> F
    F --> G
    F --> H
    F --> B
    C & D --> I
    B -.->|only if configured| J
```

More detail: [docs/architecture.md](docs/architecture.md).

## Tech stack

| Layer | Technology |
| --- | --- |
| Language | Python 3.10+ |
| Web UI | Streamlit |
| Data handling | pandas, openpyxl (Excel export) |
| HTTP / HTML parsing | requests, BeautifulSoup4, lxml |
| AI (optional) | Azure OpenAI / OpenAI (`openai` SDK) |
| Config | python-dotenv (`.env`, git-ignored) |
| Tests / CI | pytest, GitHub Actions (Python 3.10–3.12) |

## Project structure

```text
.
├── app.py                          # Streamlit UI + extraction orchestration
├── analysis/
│   ├── data_processor.py           # Summaries, aggregation, CSV export
│   └── sentiment_analyzer.py       # Rule-based sentiment scoring
├── config/
│   └── settings.py                 # Paths and source/analysis settings
├── recommendations/
│   └── recommendations_engine.py   # Rule-based prioritised actions
├── scrapers/
│   ├── ookla_scraper.py            # Ookla Global Index + sample fallback
│   └── social_scraper.py           # Synthetic social-feedback sample data
├── utils/
│   └── url_safety.py               # SSRF guard for custom URLs
├── scripts/
│   └── smoke_check.py              # Manual smoke checks (not part of pytest)
├── tests/                          # Offline pytest suite (sample data)
├── docs/
│   └── architecture.md
├── .env.example                    # Placeholder env vars — copy to .env
├── requirements.txt                # Runtime dependencies
└── requirements-dev.txt            # Test dependencies
```

Generated files land in `data/` and `outputs/` (both git-ignored).

## Prerequisites

- Python 3.10 or newer (`python3 --version` / `py --version` on Windows)
- `pip` and `venv` (bundled with Python)
- Optional: an Azure OpenAI resource or OpenAI API key for AI features

## Setup

### macOS / Linux

```bash
git clone https://github.com/Deepak-vem/customer-insights-AI-POC.git
cd customer-insights-AI-POC

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env   # optional; only needed for AI features
```

### Windows (PowerShell)

```powershell
git clone https://github.com/Deepak-vem/customer-insights-AI-POC.git
cd customer-insights-AI-POC

py -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
copy .env.example .env   # optional; only needed for AI features
```

If PowerShell blocks activation, run
`Set-ExecutionPolicy -Scope Process RemoteSigned` once in that terminal, or
use `.venv\Scripts\activate.bat` from `cmd.exe`.

## Configuration

Copy `.env.example` to `.env` and fill in your own values. **Every variable
is optional** — without them the app still runs; only AI chat/reports are
disabled, with an in-app message explaining what to set.

| Variable | Required | Purpose |
| --- | --- | --- |
| `AZURE_OPENAI_API_KEY` | For Azure AI features | Azure OpenAI key |
| `AZURE_OPENAI_ENDPOINT` | For Azure AI features | e.g. `https://your-resource.openai.azure.com/` |
| `AZURE_OPENAI_API_VERSION` | For Azure AI features | e.g. `2024-02-01` |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | For Azure AI features | Your chat model deployment |
| `OPENAI_API_KEY` | For dynamic reports | OpenAI API key |
| `OFFLINE_SAMPLE_MODE` | No | `true` skips the live Ookla request and uses labelled sample data |

`.env` is git-ignored (`.env*`, except `.env.example`). Never commit real
keys; see [SECURITY.md](SECURITY.md). Non-secret tunables (keywords, delays,
thresholds) live in `config/settings.py`.

## Running

```bash
streamlit run app.py
```

Then open the URL Streamlit prints (default <http://localhost:8501>), choose
sources in the sidebar, and click **Run Extraction**.

Offline demo (no network calls to Ookla, no keys needed):

```bash
# macOS / Linux
OFFLINE_SAMPLE_MODE=true streamlit run app.py

# Windows PowerShell
$env:OFFLINE_SAMPLE_MODE = "true"; streamlit run app.py
```

Individual modules can also be run directly, e.g.
`python -m scrapers.social_scraper` (writes sample JSON to `data/`).
Prefer the app for the full pipeline.

## Data sources & honesty notes

Please read this before quoting any output:

- **Social feedback is synthetic sample data.** `SocialMediaScraper` does
  **not** scrape Facebook/Instagram/X. It generates realistic, hand-written
  sample posts so the pipeline can be demoed without platform credentials.
  Output files are labelled `is_sample_data: true`. For production, use the
  official Meta Graph API (or equivalent) with proper permissions.
- **Ookla data is best-effort.** `OoklaScraper` attempts to read the public
  Speedtest Global Index page; if that fails or returns nothing usable, it
  falls back to generated sample rows and labels them
  (`is_sample_data: true`, and the UI metadata reflects the source). Product
  performance rows are always synthetic sample data.
- **Custom URLs are fetched live** — only public `http`/`https` URLs without
  embedded credentials, at most 20 per run, with a descriptive User-Agent.
  Private/loopback/link-local addresses are blocked
  (`utils/url_safety.py`).
- **Scraping caveats:** only collect data you are allowed to collect. Respect
  each site's Terms of Service, `robots.txt`, and rate limits; keep delays
  between requests (see `SCRAPING_CONFIG` in `config/settings.py`); do not
  collect personal data; and prefer official APIs where they exist. Page
  layouts change, so parsers can break without notice.
- **Sentiment and recommendations are rule-based**, not trained models.
  Scores are indicative, English-only, and easy to fool with sarcasm/negation.

## Testing

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

The suite covers sentiment scoring, data processing, recommendations, the
URL-safety guard, and offline sample-data generation. It needs no network
and no API keys. CI (`.github/workflows/ci.yml`) runs it on Python
3.10/3.11/3.12, plus a byte-compile check of all sources.

`scripts/smoke_check.py` is a legacy manual check script (imports, config,
env presence). It is intentionally outside `tests/` so pytest never collects
it; run it manually with `python scripts/smoke_check.py` if you want it.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `streamlit: command not found` | Activate the venv, or run `python -m streamlit run app.py`. |
| AI chat says "not configured" | Copy `.env.example` to `.env`, set the Azure/OpenAI variables, restart the app. |
| AI request errors | Check the endpoint/deployment/API version match your Azure resource; confirm quota and that the deployment exists. |
| Excel download unavailable | `pip install openpyxl` (it is in `requirements.txt`; reinstall if the venv is stale). |
| Ookla numbers look made up | They may be the labelled sample fallback — check `is_sample_data` in the JSON / metadata. Unset `OFFLINE_SAMPLE_MODE` for a live attempt. |
| Custom URL blocked | Only public http/https URLs are fetched; localhost/private IPs and credential-bearing URLs are rejected by design. |
| Port 8501 in use | `streamlit run app.py --server.port 8502` |
| Windows activation blocked | See the PowerShell note under [Setup](#setup). |

## Security

- Secrets live only in `.env` (git-ignored); `.env.example` contains
  placeholders only. Rotate any key that was ever committed or shared.
- Custom-URL fetching is SSRF-guarded but is still a fetch-what-the-user-types
  feature: don't expose the app to untrusted users without authentication and
  network egress controls. See [SECURITY.md](SECURITY.md).
- AI prompts include extracted data — don't send personal or confidential
  data to a third-party model provider without approval.

## Limitations & roadmap

Current limitations, honestly:

- No trained ML model: no churn prediction, no learned sentiment — rules only.
- Social data is synthetic; there is no Meta/X integration.
- Ookla parsing depends on the public page structure and often falls back to
  sample data.
- Single-user Streamlit app: no auth, no database, no scheduling, state is
  per-session, outputs are local files.
- English-only sentiment lexicon; no negation/sarcasm handling.

Sensible next steps:

1. Official API integrations (Meta Graph API, Ookla licensed data) behind the
   existing scraper interfaces, keeping sample mode for demos/tests.
2. A real sentiment model (e.g. a small transformer) with an evaluation set,
   keeping the lexicon as a fallback.
3. Persistence (SQLite/Postgres) + scheduled ingestion and trend history.
4. Churn/issue forecasting once labelled historical data exists.
5. Auth, deployment hardening, and structured logging/metrics.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: keep tests offline and
green, never commit secrets or scraped personal data, and label sample data
as sample data.

## License

[MIT](LICENSE).

## Live demo

https://customer-insights-deepak-vem.streamlit.app/
