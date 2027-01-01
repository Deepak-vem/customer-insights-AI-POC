"""Tests for the rule-based recommendations engine."""

from recommendations.recommendations_engine import RecommendationsEngine


def setup_module():
    global engine
    engine = RecommendationsEngine()


def test_slow_network_triggers_high_priority_recommendation():
    recs = engine.generate_recommendations(
        {"performance_metrics": {"avg_speed": 40, "target": 100}}
    )
    assert recs[0]["issue"] == "slow_internet"
    assert recs[0]["priority"] == "high"
    assert recs[0]["recommendations"]


def test_healthy_metrics_fall_back_to_general():
    recs = engine.generate_recommendations(
        {"performance_metrics": {"avg_speed": 95, "target": 100}}
    )
    assert recs[0]["category"] == "general"


def test_negative_sentiment_and_complaint_spike():
    recs = engine.generate_recommendations(
        {"sentiment_trend": "negative", "complaint_count": 25}
    )
    issues = {r["issue"] for r in recs}
    assert issues == {"negative_sentiment", "complaint_spikes"}
    # High priority sorts before medium.
    assert recs[0]["priority"] == "high"


def test_specific_issue_mapping_is_case_insensitive():
    recs = engine.generate_recommendations({"issues": ["Connection Drops", "unknown thing"]})
    assert len(recs) == 1
    assert recs[0]["issue"] == "connection_drops"


def test_summary_counts():
    recs = engine.generate_recommendations(
        {"sentiment_trend": "negative", "complaint_count": 25}
    )
    summary = engine.get_recommendation_summary(recs)
    assert summary["total"] == 2
    assert summary["by_category"]["customer_satisfaction"] == 2
    assert engine.get_recommendation_summary([])["total"] == 0
