"""Configuration settings for the customer insights platform."""

import os
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
MODELS_DIR = BASE_DIR / "ml_models" / "saved_models"

# Directories are created lazily by the code that writes to them, so importing
# this module has no filesystem side effects.

# Scraping settings
SCRAPING_CONFIG = {
    "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "request_timeout": 30,
    "max_retries": 3,
    "delay_between_requests": 2,  # seconds
    "respectful_crawling": True,
}

# Ookla settings
OOKLA_CONFIG = {
    "base_url": "https://www.speedtest.net",
    "regions": ["north-america", "europe", "asia"],
    "metrics": ["download", "upload", "latency", "jitter"],
}

# Social media settings
SOCIAL_CONFIG = {
    "meta": {
        "platforms": ["facebook", "instagram"],
        "pages": ["Nokia support", "Nokia networking", "router reviews"],
        "keywords": ["Nokia router", "Nokia WiFi", "Nokia mesh", "Nokia network", "Nokia gateway"],
        "limit": 100,
    }
}

# ML model settings
ML_CONFIG = {
    "churn_threshold": 0.7,
    "test_size": 0.2,
    "random_state": 42,
    "cv_folds": 5,
}

# Analysis settings
ANALYSIS_CONFIG = {
    "sentiment_threshold": -0.3,  # Negative sentiment threshold
    "min_complaint_frequency": 5,  # Minimum occurrences to flag an issue
    "churn_risk_categories": {
        "high": 0.7,
        "medium": 0.4,
        "low": 0.0,
    }
}

# Output formats
OUTPUT_CONFIG = {
    "report_format": "html",
    "save_visualizations": True,
    "export_csv": True,
}
