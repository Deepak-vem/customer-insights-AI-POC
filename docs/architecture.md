# Architecture

## Overview

The POC is a single Streamlit application (`app.py`) backed by small,
single-purpose Python packages. There is no database, queue, or separate
backend service; state lives in Streamlit session state and generated JSON
files under `data/`.

```mermaid
flowchart TD
    UI[app.py — Streamlit UI] --> ORCH[scrape_data orchestration]
    ORCH --> SOC[scrapers.SocialMediaScraper<br/>synthetic sample posts]
    ORCH --> OOK[scrapers.OoklaScraper<br/>live attempt + sample fallback]
    ORCH --> URL[Custom URL fetch<br/>utils.url_safety guard]
    SOC & OOK & URL --> DP[analysis.DataProcessor]
    DP --> SA[analysis.SentimentAnalyzer]
    DP --> RE[recommendations.RecommendationsEngine]
    UI --> EXP[JSON / CSV / Excel export]
    UI -. optional .-> AI[Azure OpenAI / OpenAI]
    SOC & OOK --> FILES[(data/*.json)]
```

## Components

| Component | Responsibility | Notes |
| --- | --- | --- |
| `app.py` | UI, sidebar config, extraction orchestration, timeline filtering, dashboard, JSON viewer, exports, AI chat/reports | The only Streamlit-dependent module. AI calls are guarded: missing env vars produce a setup message, not a stack trace. |
| `scrapers/social_scraper.py` | Produces social-feedback records | **Synthetic sample data only** — no live Meta/X scraping. Output is labelled `is_sample_data`. Stdlib-only imports. |
| `scrapers/ookla_scraper.py` | Network-performance records | Attempts the public Ookla Global Index page (`requests`/`BeautifulSoup`, imported lazily); falls back to labelled sample data on any failure or when `OFFLINE_SAMPLE_MODE=true`. |
| `analysis/data_processor.py` | Aggregates posts/performance rows into summaries; CSV export | Core logic is stdlib-only; pandas is imported lazily for CSV export. |
| `analysis/sentiment_analyzer.py` | Lexicon-based sentiment score/label/confidence, batch + distribution, keyword extraction | Deterministic and offline; English-only. |
| `recommendations/recommendations_engine.py` | Maps performance/sentiment/issue signals to prioritised actions | Template-based rules with impact/effort/timeline. |
| `config/settings.py` | Paths and tunables (keywords, delays, thresholds) | Importing it has no filesystem side effects; writers create `data/` lazily. |
| `utils/url_safety.py` | Validates user-supplied URLs before fetching | Blocks non-http(s), credential-bearing, loopback/private/link-local and internal-hostname URLs. Does not resolve DNS (see SECURITY.md). |

## Data flow

1. The user picks keywords, timeline, and sources; **Run Extraction** calls
   `scrape_data()` in `app.py`.
2. Each selected source returns plain dicts/lists:
   - social: `{"summary": {...}, "posts": [...]}` with per-post
     `sentiment_score`, `severity`, `issue_type`, `created_at`;
   - Ookla: `{"performance_data": [...]}` rows with country/download/upload/
     latency/rank, plus metadata including `is_sample_data`;
   - custom URLs: title + text preview per URL, or a per-URL error entry.
3. `filter_data_by_timeline()` trims posts to the selected window and
   recomputes the summary.
4. The dashboard renders metrics; the user can inspect raw JSON or download
   JSON/CSV/Excel.
5. If configured, AI chat/report functions send a compact summary of the
   extracted data to Azure OpenAI/OpenAI and render the response. Without
   keys they return a configuration hint and nothing leaves the machine.

## Design choices

- **Sample-first:** every source can produce labelled sample data, so the
  demo, tests, and CI run offline with no credentials. Sample output is
  always marked `is_sample_data: true` in file metadata.
- **Stdlib core:** sentiment, processing, recommendations, and sample-data
  generation avoid heavy imports, which keeps unit tests fast and
  dependency-light. Heavy/optional dependencies (Streamlit, pandas,
  requests/BeautifulSoup, openai) are confined to the UI/export/live-fetch
  paths.
- **Secrets via environment only:** `.env` (git-ignored) loaded with
  python-dotenv; `.env.example` documents names with placeholders.
- **Fail soft:** a failing source or AI call degrades to sample data or a
  readable message instead of crashing the app; raw provider exceptions are
  not echoed to the UI.

## Known gaps

- No persistence layer, auth, scheduling, or multi-user support.
- No trained ML models; sentiment/recommendations are rules.
- Live social data would require official platform APIs and permissions.
- The Ookla parser depends on the current public page structure.
