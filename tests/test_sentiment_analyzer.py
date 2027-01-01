"""Tests for the rule-based sentiment analyzer (no network, no API keys)."""

from analysis.sentiment_analyzer import SentimentAnalyzer


def setup_module():
    global analyzer
    analyzer = SentimentAnalyzer()


def test_positive_text():
    result = analyzer.analyze_sentiment("I love this router, it is fast and reliable")
    assert result["sentiment_label"] == "positive"
    assert result["sentiment_score"] > 0.1


def test_negative_text():
    result = analyzer.analyze_sentiment("Terrible connection, it keeps dropping and is very slow")
    assert result["sentiment_label"] == "negative"
    assert result["sentiment_score"] < -0.1


def test_neutral_and_empty_text():
    assert analyzer.analyze_sentiment("The router is on the desk")["sentiment_label"] == "neutral"
    empty = analyzer.analyze_sentiment("")
    assert empty == {"sentiment_score": 0.0, "sentiment_label": "neutral", "confidence": 0.0}
    assert analyzer.analyze_sentiment(None)["sentiment_label"] == "neutral"


def test_score_is_bounded():
    result = analyzer.analyze_sentiment("excellent amazing fantastic wonderful perfect brilliant!")
    assert -1.0 <= result["sentiment_score"] <= 1.0
    assert 0.0 <= result["confidence"] <= 1.0


def test_batch_and_distribution():
    texts = ["great and fast", "awful and broken", "a plain statement"]
    results = analyzer.analyze_batch(texts)
    assert [r["sentiment_label"] for r in results] == ["positive", "negative", "neutral"]

    dist = analyzer.get_sentiment_distribution(texts)
    assert dist["total"] == 3
    assert dist["positive"] == dist["negative"] == dist["neutral"] == 1
    assert analyzer.get_sentiment_distribution([])["total"] == 0


def test_extract_keywords_dedupes_in_order():
    keywords = analyzer.extract_keywords("slow, slow and broken but fast")
    assert keywords == ["slow", "broken", "fast"]
    assert analyzer.extract_keywords("") == []
