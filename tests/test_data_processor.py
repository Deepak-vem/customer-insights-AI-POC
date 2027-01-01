"""Tests for DataProcessor using in-memory sample data."""

from analysis.data_processor import DataProcessor

SAMPLE = {
    "social_media": {
        "posts": [
            {"text": "great", "sentiment_score": 0.8, "severity": "low", "issue_type": "praise"},
            {"text": "bad", "sentiment_score": -0.6, "severity": "high", "issue_type": "connectivity"},
            {"text": "meh", "sentiment_score": 0.1, "severity": "medium", "issue_type": "connectivity"},
        ]
    },
    "ookla_global": [
        {"country": "Exampleland", "download_mbps": 100, "upload_mbps": 40, "latency_ms": 10, "rank": 1},
        {"country": "Sampleton", "download_mbps": 200, "upload_mbps": 60, "latency_ms": 20, "rank": 2},
        {"country": "Partialia"},  # missing fields get defaults
    ],
}


def test_process_social_media_summary():
    processed = DataProcessor().process_data(SAMPLE)
    summary = processed["social_media"]["summary"]
    assert summary["total_posts"] == 3
    assert summary["avg_sentiment"] == 0.1  # (0.8 - 0.6 + 0.1) / 3, rounded
    assert summary["by_severity"] == {"high": 1, "medium": 1, "low": 1}
    assert summary["by_issue_type"] == {"praise": 1, "connectivity": 2}


def test_process_ookla_defaults():
    processed = DataProcessor().process_data(SAMPLE)
    partial = processed["ookla_global"][2]
    assert partial["download_mbps"] == 0
    assert partial["rank"] == 999
    assert "timestamp" in partial


def test_empty_and_missing_input():
    processor = DataProcessor()
    assert processor.process_data({}) == {}
    processed = processor.process_data({"social_media": {}})
    assert processed["social_media"] == {"summary": {}, "posts": []}


def test_summary_stats():
    processor = DataProcessor()
    processor.process_data(SAMPLE)
    stats = processor.get_summary_stats()
    assert stats["ookla_global"]["total_countries"] == 3
    assert stats["ookla_global"]["avg_download_mbps"] == 100.0
    assert stats["social_media"]["total_posts"] == 3


def test_export_unknown_type_returns_false(tmp_path):
    processor = DataProcessor()
    processor.process_data(SAMPLE)
    assert processor.export_to_csv("nope", str(tmp_path / "x.csv")) is False
    assert processor.export_to_csv("missing", str(tmp_path / "x.csv")) is False
