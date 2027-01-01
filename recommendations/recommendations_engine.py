"""Recommendations engine for customer insights and actions."""

from typing import Dict, List, Any
import sys
from pathlib import Path

class RecommendationsEngine:
    """Generates actionable recommendations based on customer insights."""

    def __init__(self):
        self.recommendation_templates = {
            "network_performance": {
                "slow_internet": [
                    "Upgrade to higher bandwidth plans for affected customers",
                    "Optimize network infrastructure in low-performance areas",
                    "Implement Quality of Service (QoS) prioritization",
                    "Deploy additional network equipment for capacity expansion"
                ],
                "connection_drops": [
                    "Investigate and repair physical network infrastructure",
                    "Update firmware on network equipment",
                    "Implement redundant connection paths",
                    "Monitor signal strength and adjust antenna placements"
                ],
                "high_latency": [
                    "Optimize routing paths and reduce network hops",
                    "Upgrade to lower latency equipment",
                    "Implement edge computing solutions",
                    "Monitor and address congestion points"
                ]
            },
            "customer_satisfaction": {
                "negative_sentiment": [
                    "Enhance customer support response times",
                    "Provide proactive communication about network issues",
                    "Offer compensation packages for service disruptions",
                    "Implement customer feedback loops for continuous improvement"
                ],
                "complaint_spikes": [
                    "Conduct root cause analysis for complaint categories",
                    "Develop targeted solutions for common issues",
                    "Improve customer service training programs",
                    "Create self-service troubleshooting resources"
                ]
            },
            "equipment_issues": {
                "router_failures": [
                    "Replace aging equipment with newer models",
                    "Implement predictive maintenance programs",
                    "Provide extended warranty options",
                    "Develop equipment upgrade incentives"
                ],
                "configuration_problems": [
                    "Simplify router setup and configuration processes",
                    "Provide detailed setup guides and video tutorials",
                    "Implement remote configuration assistance",
                    "Develop user-friendly mobile apps for device management"
                ]
            }
        }

    def generate_recommendations(self, insights: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate recommendations based on insights data."""
        recommendations = []

        try:
            # Analyze network performance issues
            if "performance_metrics" in insights:
                perf_recs = self._analyze_performance_issues(insights["performance_metrics"])
                recommendations.extend(perf_recs)

            # Analyze customer sentiment issues
            if "sentiment_trend" in insights:
                sentiment_recs = self._analyze_sentiment_issues(insights)
                recommendations.extend(sentiment_recs)

            # Analyze specific issues mentioned
            if "issues" in insights:
                issue_recs = self._analyze_specific_issues(insights["issues"])
                recommendations.extend(issue_recs)

            # Add general recommendations if none specific found
            if not recommendations:
                recommendations.extend(self._get_general_recommendations())

            # Prioritize and rank recommendations
            recommendations = self._prioritize_recommendations(recommendations)

        except Exception as e:
            print(f"Error generating recommendations: {e}")
            recommendations = self._get_fallback_recommendations()

        return recommendations

    def _analyze_performance_issues(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze performance metrics and generate recommendations."""
        recommendations = []

        avg_speed = metrics.get("avg_speed", 0)
        target_speed = metrics.get("target", 100)

        if avg_speed < target_speed * 0.7:  # Speed is less than 70% of target
            recommendations.append({
                "category": "network_performance",
                "issue": "slow_internet",
                "priority": "high",
                "recommendations": self.recommendation_templates["network_performance"]["slow_internet"],
                "impact": "High",
                "effort": "Medium",
                "timeline": "3-6 months"
            })

        # Check for other performance issues
        if metrics.get("latency_spikes", False):
            recommendations.append({
                "category": "network_performance",
                "issue": "high_latency",
                "priority": "medium",
                "recommendations": self.recommendation_templates["network_performance"]["high_latency"],
                "impact": "Medium",
                "effort": "Medium",
                "timeline": "1-3 months"
            })

        return recommendations

    def _analyze_sentiment_issues(self, insights: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze sentiment trends and generate recommendations."""
        recommendations = []

        sentiment_trend = insights.get("sentiment_trend", "neutral")

        if sentiment_trend == "negative":
            recommendations.append({
                "category": "customer_satisfaction",
                "issue": "negative_sentiment",
                "priority": "high",
                "recommendations": self.recommendation_templates["customer_satisfaction"]["negative_sentiment"],
                "impact": "High",
                "effort": "Low",
                "timeline": "1-2 months"
            })

        # Check for complaint spikes
        complaint_count = insights.get("complaint_count", 0)
        if complaint_count > 10:  # Arbitrary threshold
            recommendations.append({
                "category": "customer_satisfaction",
                "issue": "complaint_spikes",
                "priority": "medium",
                "recommendations": self.recommendation_templates["customer_satisfaction"]["complaint_spikes"],
                "impact": "Medium",
                "effort": "Medium",
                "timeline": "2-4 months"
            })

        return recommendations

    def _analyze_specific_issues(self, issues: List[str]) -> List[Dict[str, Any]]:
        """Analyze specific issues mentioned and generate recommendations."""
        recommendations = []

        issue_mapping = {
            "slow internet": ("network_performance", "slow_internet"),
            "connection drops": ("network_performance", "connection_drops"),
            "high latency": ("network_performance", "high_latency"),
            "router failure": ("equipment_issues", "router_failures"),
            "configuration": ("equipment_issues", "configuration_problems")
        }

        for issue in issues:
            issue_lower = issue.lower()
            if issue_lower in issue_mapping:
                category, issue_type = issue_mapping[issue_lower]
                if category in self.recommendation_templates and issue_type in self.recommendation_templates[category]:
                    recommendations.append({
                        "category": category,
                        "issue": issue_type,
                        "priority": "medium",
                        "recommendations": self.recommendation_templates[category][issue_type],
                        "impact": "Medium",
                        "effort": "Medium",
                        "timeline": "2-4 months"
                    })

        return recommendations

    def _prioritize_recommendations(self, recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Prioritize recommendations based on impact and effort."""
        priority_order = {"high": 3, "medium": 2, "low": 1}
        impact_order = {"high": 3, "medium": 2, "low": 1}

        # Sort by priority (high first), then by impact (high first)
        sorted_recs = sorted(
            recommendations,
            key=lambda x: (
                priority_order.get(str(x.get("priority", "low")).lower(), 1),
                impact_order.get(str(x.get("impact", "Low")).lower(), 1),
            ),
            reverse=True,
        )

        return sorted_recs

    def _get_general_recommendations(self) -> List[Dict[str, Any]]:
        """Get general recommendations when no specific issues found."""
        return [{
            "category": "general",
            "issue": "monitoring",
            "priority": "low",
            "recommendations": [
                "Implement continuous network monitoring",
                "Regular customer satisfaction surveys",
                "Proactive maintenance schedules",
                "Customer education programs"
            ],
            "impact": "Low",
            "effort": "Low",
            "timeline": "Ongoing"
        }]

    def _get_fallback_recommendations(self) -> List[Dict[str, Any]]:
        """Get fallback recommendations in case of errors."""
        return [{
            "category": "general",
            "issue": "system_health",
            "priority": "medium",
            "recommendations": [
                "Review system logs for potential issues",
                "Verify data collection processes",
                "Check API integrations",
                "Validate data processing pipelines"
            ],
            "impact": "Medium",
            "effort": "Low",
            "timeline": "1-2 weeks"
        }]

    def get_recommendation_summary(self, recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get a summary of recommendations."""
        if not recommendations:
            return {"total": 0, "by_priority": {}, "by_category": {}}

        summary = {
            "total": len(recommendations),
            "by_priority": {},
            "by_category": {}
        }

        for rec in recommendations:
            priority = rec.get("priority", "unknown")
            category = rec.get("category", "unknown")

            summary["by_priority"][priority] = summary["by_priority"].get(priority, 0) + 1
            summary["by_category"][category] = summary["by_category"].get(category, 0) + 1

        return summary