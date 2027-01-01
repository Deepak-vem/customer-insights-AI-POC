"""Offline/sample-mode tests: no network access and no API keys required."""

from scrapers.ookla_scraper import OoklaScraper
from scrapers.social_scraper import SocialMediaScraper


def test_social_sample_data_shape():
    scraper = SocialMediaScraper()
    scraper.scrape_meta_platforms()
    assert scraper.data, "sample mode should produce posts"
    post = scraper.data[0]
    for field in ("source", "text", "sentiment_score", "issue_type", "severity", "created_at"):
        assert field in post
    assert all(-1.0 <= p["sentiment_score"] <= 1.0 for p in scraper.data)


def test_ookla_offline_sample_mode(monkeypatch):
    monkeypatch.setenv("OFFLINE_SAMPLE_MODE", "true")
    scraper = OoklaScraper()
    scraper.scrape_global_index()  # must not touch the network
    assert scraper.used_sample_data is True
    assert scraper.data
    assert {"country", "download_mbps", "upload_mbps", "latency_ms", "rank"} <= set(scraper.data[0])
