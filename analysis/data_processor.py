"""Data processing module for customer insights."""

import json
from datetime import datetime
from typing import Dict, List, Any
import sys
from pathlib import Path

class DataProcessor:
    """Processes and transforms customer insights data."""

    def __init__(self):
        self.processed_data = {}

    def process_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process raw scraped data into structured format."""
        try:
            processed = {}

            # Process social media data
            if "social_media" in raw_data:
                processed["social_media"] = self._process_social_media_data(raw_data["social_media"])

            # Process Ookla data
            if "ookla_global" in raw_data:
                processed["ookla_global"] = self._process_ookla_data(raw_data["ookla_global"])

            # Process custom URLs data
            if "custom_urls" in raw_data:
                processed["custom_urls"] = self._process_custom_urls_data(raw_data["custom_urls"])

            self.processed_data = processed
            return processed

        except Exception as e:
            print(f"Error processing data: {e}")
            return {}

    def _process_social_media_data(self, social_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process social media data."""
        if not social_data or "posts" not in social_data:
            return {"summary": {}, "posts": []}

        posts = social_data["posts"]

        # Calculate summary statistics
        total_posts = len(posts)
        avg_sentiment = sum(post.get("sentiment_score", post.get("sentiment", 0)) for post in posts) / total_posts if total_posts > 0 else 0

        # Group by severity
        severity_counts = {"high": 0, "medium": 0, "low": 0}
        issue_counts = {}

        for post in posts:
            severity = post.get("severity", "medium")
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

            issue_type = post.get("issue_type", "general")
            issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1

        summary = {
            "total_posts": total_posts,
            "avg_sentiment": round(avg_sentiment, 2),
            "by_severity": severity_counts,
            "by_issue_type": issue_counts
        }

        return {
            "summary": summary,
            "posts": posts
        }

    def _process_ookla_data(self, ookla_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process Ookla speedtest data."""
        if not ookla_data:
            return []

        # Ensure all required fields are present
        processed_ookla = []
        for item in ookla_data:
            processed_item = {
                "country": item.get("country", "Unknown"),
                "download_mbps": item.get("download_mbps", 0),
                "upload_mbps": item.get("upload_mbps", 0),
                "latency_ms": item.get("latency_ms", 0),
                "rank": item.get("rank", 999),
                "timestamp": item.get("timestamp", datetime.now().isoformat())
            }
            processed_ookla.append(processed_item)

        return processed_ookla

    def _process_custom_urls_data(self, custom_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process custom URLs scraping data."""
        if not custom_data:
            return {}

        # Basic processing - can be extended
        return custom_data

    def export_to_csv(self, data_type: str, filename: str) -> bool:
        """Export processed data to CSV."""
        try:
            if data_type not in self.processed_data:
                return False

            data = self.processed_data[data_type]

            import pandas as pd  # lazy: core processing stays stdlib-only

            if data_type == "social_media":
                # Export posts to CSV
                posts_df = pd.DataFrame(data["posts"])
                posts_df.to_csv(filename, index=False)
            elif data_type == "ookla_global":
                # Export Ookla data to CSV
                ookla_df = pd.DataFrame(data)
                ookla_df.to_csv(filename, index=False)
            else:
                return False

            return True

        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False

    def get_summary_stats(self) -> Dict[str, Any]:
        """Get summary statistics for all processed data."""
        stats = {}

        if "social_media" in self.processed_data:
            social = self.processed_data["social_media"]
            stats["social_media"] = social.get("summary", {})

        if "ookla_global" in self.processed_data:
            ookla = self.processed_data["ookla_global"]
            if ookla:
                avg_download = sum(item.get("download_mbps", 0) for item in ookla) / len(ookla)
                avg_upload = sum(item.get("upload_mbps", 0) for item in ookla) / len(ookla)
                stats["ookla_global"] = {
                    "total_countries": len(ookla),
                    "avg_download_mbps": round(avg_download, 2),
                    "avg_upload_mbps": round(avg_upload, 2)
                }

        return stats