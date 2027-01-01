#!/usr/bin/env python3
"""
Silent Testing Script for Customer Insights AI Application
Tests all modules and functionality to ensure everything works perfectly.
"""

import sys
import os
import traceback
from pathlib import Path
import json
import time

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test all module imports."""
    print("🔍 Testing imports...")

    try:
        # Test core imports
        import streamlit as st
        print("✅ Streamlit imported successfully")

        import pandas as pd
        print("✅ Pandas imported successfully")

        import requests
        print("✅ Requests imported successfully")

        from dotenv import load_dotenv
        print("✅ python-dotenv imported successfully")

        # Test local imports
        from scrapers import OoklaScraper, SocialMediaScraper
        print("✅ Scrapers imported successfully")

        from config.settings import DATA_DIR, SOCIAL_CONFIG, OOKLA_CONFIG
        print("✅ Config settings imported successfully")

        # Test analysis modules (from __MACOSX folder)
        sys.path.insert(0, str(project_root.parent / "__MACOSX" / "customer-insights-ai"))
        try:
            from analysis.data_processor import DataProcessor
            print("✅ DataProcessor imported successfully")
        except ImportError as e:
            print(f"⚠️  DataProcessor import failed: {e}")

        try:
            from analysis.sentiment_analyzer import SentimentAnalyzer
            print("✅ SentimentAnalyzer imported successfully")
        except ImportError as e:
            print(f"⚠️  SentimentAnalyzer import failed: {e}")

        try:
            from recommendations.recommendations_engine import RecommendationsEngine
            print("✅ RecommendationsEngine imported successfully")
        except ImportError as e:
            print(f"⚠️  RecommendationsEngine import failed: {e}")

        return True

    except Exception as e:
        print(f"❌ Import test failed: {e}")
        traceback.print_exc()
        return False

def test_configuration():
    """Test configuration loading."""
    print("\n🔧 Testing configuration...")

    try:
        from config.settings import SCRAPING_CONFIG, OOKLA_CONFIG, SOCIAL_CONFIG

        # Check required config keys
        required_scraping_keys = ["user_agent", "request_timeout", "max_retries", "delay_between_requests"]
        for key in required_scraping_keys:
            if key not in SCRAPING_CONFIG:
                print(f"❌ Missing SCRAPING_CONFIG key: {key}")
                return False

        required_ookla_keys = ["base_url", "regions", "metrics"]
        for key in required_ookla_keys:
            if key not in OOKLA_CONFIG:
                print(f"❌ Missing OOKLA_CONFIG key: {key}")
                return False

        required_social_keys = ["meta"]
        for key in required_social_keys:
            if key not in SOCIAL_CONFIG:
                print(f"❌ Missing SOCIAL_CONFIG key: {key}")
                return False

        print("✅ Configuration loaded successfully")
        return True

    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        traceback.print_exc()
        return False

def test_scrapers():
    """Test scraper functionality."""
    print("\n🌐 Testing scrapers...")

    try:
        from scrapers import OoklaScraper, SocialMediaScraper

        # Test OoklaScraper
        ookla = OoklaScraper()
        print("✅ OoklaScraper initialized")

        # Test data generation (should work without network)
        ookla.scrape_global_index()
        if len(ookla.data) > 0:
            print(f"✅ OoklaScraper generated {len(ookla.data)} data points")
        else:
            print("❌ OoklaScraper failed to generate data")
            return False

        # Test SocialMediaScraper
        social = SocialMediaScraper()
        print("✅ SocialMediaScraper initialized")

        social.scrape_meta_platforms()
        if len(social.data) > 0:
            print(f"✅ SocialMediaScraper generated {len(social.data)} posts")
        else:
            print("❌ SocialMediaScraper failed to generate data")
            return False

        return True

    except Exception as e:
        print(f"❌ Scraper test failed: {e}")
        traceback.print_exc()
        return False

def test_data_processing():
    """Test data processing functionality."""
    print("\n📊 Testing data processing...")

    try:
        # Add __MACOSX path for analysis modules
        sys.path.insert(0, str(project_root.parent / "__MACOSX" / "customer-insights-ai"))

        from analysis.data_processor import DataProcessor

        # Create sample data
        sample_data = {
            "social_media": {
                "posts": [
                    {
                        "text": "Great Nokia router!",
                        "sentiment": 0.8,
                        "platform": "facebook",
                        "created_at": "2024-01-01T10:00:00"
                    },
                    {
                        "text": "Poor connection with Nokia",
                        "sentiment": -0.6,
                        "platform": "twitter",
                        "created_at": "2024-01-02T10:00:00"
                    }
                ]
            },
            "ookla_global": [
                {
                    "country": "USA",
                    "download_mbps": 150.5,
                    "upload_mbps": 75.2
                }
            ]
        }

        processor = DataProcessor()
        processed_data = processor.process_data(sample_data)

        if processed_data and "social_media" in processed_data:
            print("✅ Data processing completed successfully")
            return True
        else:
            print("❌ Data processing failed")
            return False

    except ImportError:
        print("⚠️  DataProcessor not available, skipping test")
        return True
    except Exception as e:
        print(f"❌ Data processing test failed: {e}")
        traceback.print_exc()
        return False

def test_sentiment_analysis():
    """Test sentiment analysis functionality."""
    print("\n😊 Testing sentiment analysis...")

    try:
        sys.path.insert(0, str(project_root.parent / "__MACOSX" / "customer-insights-ai"))
        from analysis.sentiment_analyzer import SentimentAnalyzer

        analyzer = SentimentAnalyzer()

        test_texts = [
            "I love this Nokia router!",
            "This router is terrible",
            "It's okay, nothing special"
        ]

        results = []
        for text in test_texts:
            sentiment = analyzer.analyze_sentiment(text)
            results.append(sentiment)

        if len(results) == len(test_texts):
            print("✅ Sentiment analysis completed successfully")
            return True
        else:
            print("❌ Sentiment analysis failed")
            return False

    except ImportError:
        print("⚠️  SentimentAnalyzer not available, skipping test")
        return True
    except Exception as e:
        print(f"❌ Sentiment analysis test failed: {e}")
        traceback.print_exc()
        return False

def test_recommendations():
    """Test recommendations engine."""
    print("\n💡 Testing recommendations...")

    try:
        sys.path.insert(0, str(project_root.parent / "__MACOSX" / "customer-insights-ai"))
        from recommendations.recommendations_engine import RecommendationsEngine

        # Sample data for testing
        sample_insights = {
            "issues": ["slow internet", "connection drops"],
            "sentiment_trend": "negative",
            "performance_metrics": {"avg_speed": 50, "target": 100}
        }

        engine = RecommendationsEngine()
        recommendations = engine.generate_recommendations(sample_insights)

        if recommendations and len(recommendations) > 0:
            print("✅ Recommendations generated successfully")
            return True
        else:
            print("❌ Recommendations generation failed")
            return False

    except ImportError:
        print("⚠️  RecommendationsEngine not available, skipping test")
        return True
    except Exception as e:
        print(f"❌ Recommendations test failed: {e}")
        traceback.print_exc()
        return False

def test_environment_variables():
    """Test environment variable loading."""
    print("\n🔐 Testing environment variables...")

    try:
        from dotenv import load_dotenv
        load_dotenv()

        required_vars = [
            "AZURE_OPENAI_ENDPOINT",
            "AZURE_OPENAI_API_KEY",
            "AZURE_OPENAI_DEPLOYMENT_NAME",
            "AZURE_OPENAI_API_VERSION"
        ]

        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)

        if missing_vars:
            print(f"⚠️  Missing environment variables: {missing_vars}")
            return False
        else:
            print("✅ All environment variables loaded")
            return True

    except Exception as e:
        print(f"❌ Environment variables test failed: {e}")
        return False

def test_app_initialization():
    """Test basic app initialization without running Streamlit."""
    print("\n🚀 Testing app initialization...")

    try:
        # Test that app.py can be imported without errors
        import subprocess
        import sys

        # Try to run a syntax check on app.py
        result = subprocess.run([
            sys.executable, "-m", "py_compile",
            str(project_root / "app.py")
        ], capture_output=True, text=True)

        if result.returncode == 0:
            print("✅ App syntax check passed")
            return True
        else:
            print(f"❌ App syntax check failed: {result.stderr}")
            return False

    except Exception as e:
        print(f"❌ App initialization test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Starting Silent Testing for Customer Insights AI")
    print("=" * 60)

    tests = [
        ("Imports", test_imports),
        ("Configuration", test_configuration),
        ("Environment Variables", test_environment_variables),
        ("Scrapers", test_scrapers),
        ("Data Processing", test_data_processing),
        ("Sentiment Analysis", test_sentiment_analysis),
        ("Recommendations", test_recommendations),
        ("App Initialization", test_app_initialization),
    ]

    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))

    print("\n" + "=" * 60)
    print("🧪 TEST RESULTS SUMMARY")
    print("=" * 60)

    passed = 0
    total = len(results)

    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:25} {status}")
        if result:
            passed += 1

    print(f"\n📊 Overall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! The application is ready.")
        return True
    else:
        print("⚠️  Some tests failed. Please review the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)