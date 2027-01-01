"""Streamlit Web UI for Web Scraper & Insight Extraction."""

import streamlit as st
import json
import sys
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd
import time
import io
import csv
import os
from dotenv import load_dotenv

# Try to import openpyxl for Excel support
try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
    print("✅ openpyxl available - Excel downloads enabled")
except ImportError:
    OPENPYXL_AVAILABLE = False
    print("⚠️ openpyxl not available - Excel downloads disabled")
    print("💡 To enable Excel downloads, run: pip install openpyxl")

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from scrapers import OoklaScraper, SocialMediaScraper
from utils.url_safety import is_safe_public_url
from config.settings import DATA_DIR, SOCIAL_CONFIG, OOKLA_CONFIG

# Page configuration
st.set_page_config(
    page_title="Nokia Insights Scraper",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #124191;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .stButton>button {
        background-color: #124191;
        color: white;
        font-size: 1.1rem;
        padding: 0.5rem 2rem;
        border-radius: 8px;
        border: none;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #0d2f6e;
    }
    .json-container {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 1rem;
        margin-top: 1rem;
        max-height: 600px;
        overflow-y: auto;
    }
    .metric-card {
        background-color: #f1f3f5;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #124191;
    }
    .success-message {
        background-color: #d1e7dd;
        color: #0f5132;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    .keyword-badge {
        background-color: #e7f3ff;
        color: #124191;
        padding: 0.2rem 0.6rem;
        border-radius: 4px;
        margin: 0.2rem;
        display: inline-block;
        font-size: 0.85rem;
    }
    .progress-container {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'extraction_results' not in st.session_state:
    st.session_state.extraction_results = None
if 'extraction_metadata' not in st.session_state:
    st.session_state.extraction_metadata = None
if 'timeline_filter' not in st.session_state:
    st.session_state.timeline_filter = "Last 30 days"

def _missing_env(names):
    """Return the subset of environment variable names that are not set."""
    return [name for name in names if not os.getenv(name)]


_AZURE_ENV = ["AZURE_OPENAI_API_KEY", "AZURE_OPENAI_API_VERSION",
              "AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_DEPLOYMENT_NAME"]
_AI_NOT_CONFIGURED = (
    "AI features are not configured. Copy `.env.example` to `.env` and set "
    "the Azure OpenAI variables (or `OPENAI_API_KEY` where applicable), then "
    "restart the app. Extraction, sample data, and exports work without them."
)


def filter_data_by_timeline(data, timeline_filter, custom_start=None, custom_end=None):
    """Filter extracted data based on selected timeline."""
    if not data:
        return data
    
    # Calculate date range
    now = datetime.now()
    if timeline_filter == "Last 7 days":
        start_date = now - timedelta(days=7)
    elif timeline_filter == "Last 30 days":
        start_date = now - timedelta(days=30)
    elif timeline_filter == "Last 90 days":
        start_date = now - timedelta(days=90)
    elif timeline_filter == "Last 1 year":
        start_date = now - timedelta(days=365)
    elif timeline_filter == "Custom range":
        start_date = custom_start if custom_start else now - timedelta(days=30)
        end_date = custom_end if custom_end else now
    else:
        return data  # No filter
    
    filtered_data = {}
    
    # Filter social media posts
    if "social_media" in data:
        filtered_posts = []
        for post in data["social_media"].get("posts", []):
            try:
                post_date = datetime.fromisoformat(post.get("created_at", ""))
                if timeline_filter == "Custom range":
                    if start_date <= post_date <= end_date:
                        filtered_posts.append(post)
                else:
                    if post_date >= start_date:
                        filtered_posts.append(post)
            except (ValueError, TypeError):
                # Include posts without valid dates
                filtered_posts.append(post)
        
        # Recalculate summary
        if filtered_posts:
            by_severity = {"high": 0, "medium": 0, "low": 0}
            by_issue = {}
            total_sentiment = 0
            
            for post in filtered_posts:
                severity = post.get("severity", "medium")
                by_severity[severity] = by_severity.get(severity, 0) + 1
                
                issue_type = post.get("issue_type", "general")
                by_issue[issue_type] = by_issue.get(issue_type, 0) + 1
                
                total_sentiment += post.get("sentiment_score", 0)
            
            filtered_data["social_media"] = {
                "summary": {
                    "total_posts": len(filtered_posts),
                    "avg_sentiment": round(total_sentiment / len(filtered_posts), 2) if filtered_posts else 0,
                    "by_severity": by_severity,
                    "by_issue_type": by_issue
                },
                "posts": filtered_posts
            }
    
    # Ookla data (usually current, but keep for consistency)
    if "ookla_global" in data:
        filtered_data["ookla_global"] = data["ookla_global"]
    
    if "custom_urls" in data:
        filtered_data["custom_urls"] = data["custom_urls"]
    
    return filtered_data

def detect_report_type(user_question):
    """Detect the type of report requested based on user question keywords."""
    question_lower = user_question.lower()
    
    # Check for sentiment-related keywords
    sentiment_keywords = ["sentiment", "feeling", "emotion", "satisfaction", "happy", "unhappy", "positive", "negative", "feedback", "review"]
    if any(keyword in question_lower for keyword in sentiment_keywords):
        return "sentiment"
    
    # Check for issues/complaints keywords
    issues_keywords = ["issue", "problem", "complaint", "error", "bug", "failure", "trouble", "concern", "difficulty", "challenge"]
    if any(keyword in question_lower for keyword in issues_keywords):
        return "issues"
    
    # Check for performance keywords
    performance_keywords = ["performance", "speed", "latency", "download", "upload", "network", "connection", "bandwidth", "quality", "reliability"]
    if any(keyword in question_lower for keyword in performance_keywords):
        return "performance"
    
    # Default to comprehensive report
    return "comprehensive"

def query_openai(filtered_data, user_question):
    """Query Azure OpenAI with customer data context for general questions."""
    try:
        from openai import AzureOpenAI

        # Check if there's any data available
        if not filtered_data or len(filtered_data) == 0:
            return """🤖 **No Data Available**

I don't have any customer data to analyze yet! To ask me questions about your customer insights, please:

1. **Configure extraction settings** in the sidebar
2. **Click "▶️ Run Extraction"** to collect data from social media and network performance sources
3. **Then ask me questions** and I'll provide detailed analysis!

Try extracting some data first, then I can help you understand customer sentiment, network issues, and business insights! 📊"""

        if _missing_env(_AZURE_ENV):
            return _AI_NOT_CONFIGURED

        # Load Azure OpenAI credentials from environment
        client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
        )

        deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")

        # Prepare optimized context summary (much smaller for faster responses)
        context_summary = create_optimized_context(filtered_data, max_length=1500)

        system_prompt = """You are a customer insights analyst. Answer questions about customer data and performance metrics.
        Be concise, accurate, and helpful. Use the provided data context to inform your answers.
        Keep responses under 150 words unless specifically asked for details."""

        user_prompt = f"""Data Summary:
{context_summary}

Question: {user_question}

Answer concisely:"""

        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_completion_tokens=300,  # Reduced from 1000 for faster responses
            temperature=1  # Required for this model
        )

        return response.choices[0].message.content

    except Exception as e:
        return "❌ Error querying Azure OpenAI. Check your Azure OpenAI configuration in `.env` and try again."


def create_optimized_context(filtered_data, max_length=1500):
    """Create a concise, optimized context summary for faster AI responses."""
    context_parts = []

    # Social media summary
    if "social_media" in filtered_data:
        social = filtered_data["social_media"]
        if "summary" in social:
            summary = social["summary"]
            context_parts.append(f"Social Media: {summary.get('total_posts', 0)} posts, avg sentiment: {summary.get('avg_sentiment', 0):.2f}")

            # Add top issues if available
            if "by_issue_type" in summary:
                top_issues = sorted(summary["by_issue_type"].items(), key=lambda x: x[1], reverse=True)[:3]
                if top_issues:
                    issues_str = ", ".join([f"{issue}: {count}" for issue, count in top_issues])
                    context_parts.append(f"Top issues: {issues_str}")

    # Ookla performance summary
    if "ookla_global" in filtered_data:
        ookla = filtered_data["ookla_global"]
        if isinstance(ookla, list) and len(ookla) > 0:
            avg_download = sum(item.get("download_mbps", 0) for item in ookla) / len(ookla)
            avg_upload = sum(item.get("upload_mbps", 0) for item in ookla) / len(ookla)
            context_parts.append(f"Network Performance: {len(ookla)} countries, avg download: {avg_download:.1f} Mbps, avg upload: {avg_upload:.1f} Mbps")

    # Combine and limit length
    full_context = " | ".join(context_parts)

    # If still too long, truncate intelligently
    if len(full_context) > max_length:
        # Keep the most important parts
        words = full_context.split()
        truncated = []
        current_length = 0
        for word in words:
            if current_length + len(word) + 1 <= max_length:
                truncated.append(word)
                current_length += len(word) + 1
            else:
                break
        full_context = " ".join(truncated) + "..."

    return full_context

def generate_ai_report_preview(filtered_data):
    """Generate quick preview of AI report with high-level summary."""
    try:
        from openai import AzureOpenAI

        if _missing_env(_AZURE_ENV):
            return _AI_NOT_CONFIGURED

        # Load Azure OpenAI credentials from environment
        client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
        )

        deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")

        # Prepare context (shorter for preview)
        context_summary = json.dumps(filtered_data, indent=2)[:3000]  # Limit context

        system_prompt = """You are a business analyst. Generate a brief preview/summary of customer insights.
        Keep it concise - focus on the most critical highlights only.

        Structure:
        # Quick Summary
        - Key metrics overview
        - Top 3 issues identified
        - Overall sentiment snapshot
        - Quick recommendation

        Keep the entire response under 200 words."""

        user_prompt = f"""Based on this customer data, provide a quick preview summary:

{context_summary}

Be brief and highlight only the most critical insights."""

        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_completion_tokens=500
        )

        return response.choices[0].message.content

    except Exception as e:
        return "❌ Error generating preview. Check your Azure OpenAI configuration in `.env` and try again."

def generate_ai_report(filtered_data, metadata=None):
    """Generate comprehensive AI report with structured sections based on complete extracted JSON data."""
    try:
        from openai import AzureOpenAI
        
        if _missing_env(_AZURE_ENV):
            return _AI_NOT_CONFIGURED

        # Load Azure OpenAI credentials from environment
        client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
        )
        
        deployment_name = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")
        
        # Prepare complete context - include both data and metadata
        complete_data = {
            "metadata": metadata if metadata else {},
            "data": filtered_data
        }
        
        # Convert to JSON and limit size for API
        context_summary = json.dumps(complete_data, indent=2)[:8000]  # Increased limit
        
        system_prompt = """You are a senior business intelligence analyst specializing in customer experience insights and network performance analysis. 
        Generate a comprehensive, executive-ready report based on customer feedback data (including both POSITIVE and NEGATIVE experiences).
        
        Structure your response with these exact sections:
        # Executive Summary
        # Customer Experience Highlights (Positive Feedback)
        # Key Findings
        # Trends Analysis
        # Top Issues & Pain Points (Negative Feedback)
        # Sentiment Summary
        # Geographic & Source Highlights
        # Strategic Recommendations
        
        Use clear, business-friendly language. Include specific metrics and data points from customer feedback. 
        Balance analysis of both positive experiences (what customers love) and negative experiences (complaints and issues).
        Be actionable and data-driven."""
        
        user_prompt = f"""Based on the following COMPLETE customer experience data (containing both positive praise and negative complaints), generate a comprehensive business intelligence report:

{context_summary}

IMPORTANT: Analyze BOTH:
1. POSITIVE customer experiences - What are customers praising? What do they love?
2. NEGATIVE customer experiences - What are the complaints and pain points?

Extract insights from ALL available data including:
- Social media posts and feedback
- Performance metrics
- Sentiment scores
- Issue types and severity levels
- Geographic/source information

Provide a detailed, balanced analysis covering all required sections. Focus on actionable insights and strategic recommendations."""
        
        response = client.chat.completions.create(
            model=deployment_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_completion_tokens=3000
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"❌ Error in generate_ai_report: {str(e)}")
        print(error_details)
        return "❌ Error generating AI report. Check your Azure OpenAI configuration in `.env` and try again."

def generate_dynamic_report(data_context, user_question, report_type="comprehensive"):
    """Generate dynamic reports based on user questions and data analysis."""
    try:
        from openai import OpenAI
        
        if _missing_env(["OPENAI_API_KEY"]):
            return _AI_NOT_CONFIGURED

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Create data summary
        data_summary = create_data_summary(data_context)
        context_summary = json.dumps(data_summary, indent=2)[:3000]
        
        if report_type == "sentiment":
            system_prompt = """You are a customer experience analyst. Generate a detailed sentiment analysis report."""
            user_prompt = f"""Based on this customer data, create a comprehensive sentiment analysis report:

{context_summary}

User Question: {user_question}

Structure the report with:
1. Executive Summary
2. Overall Sentiment Trends
3. Positive Feedback Highlights
4. Negative Feedback Analysis
5. Key Insights & Recommendations
6. Data Sources & Methodology"""
            
        elif report_type == "issues":
            system_prompt = """You are a customer service analyst. Generate a detailed issues and complaints report."""
            user_prompt = f"""Based on this customer data, create a comprehensive issues analysis report:

{context_summary}

User Question: {user_question}

Structure the report with:
1. Executive Summary
2. Top Customer Issues
3. Issue Severity Analysis
4. Trends Over Time
5. Root Cause Analysis
6. Recommended Solutions
7. Data Sources & Methodology"""
            
        elif report_type == "performance":
            system_prompt = """You are a network performance analyst. Generate a detailed performance report."""
            user_prompt = f"""Based on this network performance data, create a comprehensive performance analysis report:

{context_summary}

User Question: {user_question}

Structure the report with:
1. Executive Summary
2. Network Performance Metrics
3. Geographic Performance Analysis
4. Performance Trends
5. Comparative Analysis
6. Recommendations for Improvement
7. Data Sources & Methodology"""
            
        else:  # comprehensive
            system_prompt = """You are a business intelligence analyst. Generate a comprehensive customer insights report."""
            user_prompt = f"""Based on this customer and performance data, create a comprehensive business intelligence report:

{context_summary}

User Question: {user_question}

Structure the report with:
1. Executive Summary
2. Customer Experience Analysis
3. Key Findings & Insights
4. Performance Metrics Review
5. Trends & Patterns
6. Issues & Challenges
7. Strategic Recommendations
8. Data Sources & Methodology"""
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_completion_tokens=3000
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        return "❌ Error generating report. Check your AI provider configuration in `.env` and try again."

def create_data_summary(data_context):
    """Create a structured summary of the data for reporting."""
    summary = {}
    
    if "social_media" in data_context and data_context["social_media"]:
        social = data_context["social_media"]
        summary["social_media"] = {
            "total_posts": social.get("summary", {}).get("total_posts", 0),
            "average_sentiment": social.get("summary", {}).get("avg_sentiment", 0),
            "sentiment_distribution": social.get("summary", {}).get("by_severity", {}),
            "top_issues": dict(list(social.get("summary", {}).get("by_issue", {}).items())[:10]) if social.get("summary", {}).get("by_issue") else {},
            "posts": [
                {
                    "content": post.get("content", "")[:200] + "..." if len(post.get("content", "")) > 200 else post.get("content", ""),
                    "sentiment_score": post.get("sentiment_score", 0),
                    "severity": post.get("severity", "unknown"),
                    "created_at": post.get("created_at", "unknown"),
                    "issue_type": post.get("issue_type", "unknown")
                } for post in social.get("posts", [])[:20]  # Include more posts for reports
            ] if social.get("posts") else []
        }
    
    if "ookla_global" in data_context and data_context["ookla_global"]:
        ookla = data_context["ookla_global"]
        summary["network_performance"] = {
            "total_countries": ookla.get("summary", {}).get("total_countries", 0),
            "performance_data": [
                {
                    "country": country.get("country", "Unknown"),
                    "avg_download": country.get("avg_download_speed", 0),
                    "avg_upload": country.get("avg_upload_speed", 0),
                    "avg_latency": country.get("avg_latency", 0)
                } for country in ookla.get("performance_data", [])[:20]
            ] if ookla.get("performance_data") else []
        }
    
    return summary

def create_excel_data(data_context, report_type):
    """Create Excel-compatible data structure for download."""
    try:
        if report_type == "sentiment" and "social_media" in data_context:
            social = data_context["social_media"]
            posts_data = []
            
            for post in social.get("posts", []):
                posts_data.append({
                    "Date": post.get("created_at", "Unknown"),
                    "Content": post.get("content", ""),
                    "Sentiment_Score": post.get("sentiment_score", 0),
                    "Severity": post.get("severity", "unknown"),
                    "Issue_Type": post.get("issue_type", "unknown")
                })
            
            return pd.DataFrame(posts_data)
            
        elif report_type == "issues" and "social_media" in data_context:
            social = data_context["social_media"]
            issues_data = []
            
            for issue, count in social.get("summary", {}).get("by_issue", {}).items():
                issues_data.append({
                    "Issue_Type": issue,
                    "Frequency": count,
                    "Percentage": f"{(count / social.get('summary', {}).get('total_posts', 1)) * 100:.1f}%"
                })
            
            return pd.DataFrame(issues_data)
            
        elif report_type == "performance" and "ookla_global" in data_context:
            ookla = data_context["ookla_global"]
            performance_data = []
            
            for country in ookla.get("performance_data", []):
                performance_data.append({
                    "Country": country.get("country", "Unknown"),
                    "Avg_Download_Speed": country.get("avg_download_speed", 0),
                    "Avg_Upload_Speed": country.get("avg_upload_speed", 0),
                    "Avg_Latency": country.get("avg_latency", 0)
                })
            
            return pd.DataFrame(performance_data)
            
        else:  # comprehensive - combine all data
            all_data = []
            
            # Add social media data
            if "social_media" in data_context:
                social = data_context["social_media"]
                for post in social.get("posts", [])[:50]:  # Limit to 50 posts
                    all_data.append({
                        "Data_Type": "Social_Media",
                        "Date": post.get("created_at", "Unknown"),
                        "Content": post.get("content", "")[:200],
                        "Sentiment_Score": post.get("sentiment_score", 0),
                        "Severity": post.get("severity", "unknown"),
                        "Issue_Type": post.get("issue_type", "unknown")
                    })
            
            # Add performance data
            if "ookla_global" in data_context:
                ookla = data_context["ookla_global"]
                for country in ookla.get("performance_data", [])[:50]:  # Limit to 50 countries
                    all_data.append({
                        "Data_Type": "Network_Performance",
                        "Date": "N/A",
                        "Content": f"Country: {country.get('country', 'Unknown')}",
                        "Sentiment_Score": "N/A",
                        "Severity": "N/A",
                        "Issue_Type": f"Download: {country.get('avg_download_speed', 0)} Mbps"
                    })
            
            return pd.DataFrame(all_data)
            
    except Exception as e:
        print(f"Error creating Excel data: {str(e)}")
        return None

def scrape_data(keywords, sources, custom_urls=None):
    """Execute scraping pipeline based on user selections."""
    results = {
        "metadata": {
            "extracted_at": datetime.now().isoformat(),
            "keywords": keywords,
            "sources": sources,
            "total_records": 0
        },
        "data": {}
    }
    
    # Progress tracking
    total_sources = len(sources)
    current_source = 0
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Update configuration with user keywords
    if keywords:
        SOCIAL_CONFIG["meta"]["keywords"] = keywords
    
    # Scrape Meta platforms
    if "Meta Platforms (Facebook, Instagram, Twitter)" in sources:
        current_source += 1
        progress_bar.progress(current_source / total_sources)
        status_text.text(f"🔍 Scraping Meta platforms... ({current_source}/{total_sources})")
        
        social_scraper = SocialMediaScraper()
        social_scraper.scrape_meta_platforms()
        
        if social_scraper.data:
            # Structure social data
            issue_types = {}
            severity_counts = {'high': 0, 'medium': 0, 'low': 0, 'high_positive': 0, 'medium_positive': 0, 'neutral': 0}
            sentiment_counts = {'positive': 0, 'negative': 0, 'neutral': 0}
            
            for post in social_scraper.data:
                issue_type = post.get('issue_type', 'general')
                issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
                severity_counts[post.get('severity', 'neutral')] += 1
                sentiment_counts[post.get('sentiment_type', 'neutral')] += 1
            
            results["data"]["social_media"] = {
                "summary": {
                    "total_posts": len(social_scraper.data),
                    "platforms": list(set(post['source'] for post in social_scraper.data)),
                    "avg_sentiment": round(sum(post['sentiment_score'] for post in social_scraper.data) / len(social_scraper.data), 3),
                    "by_issue_type": issue_types,
                    "by_severity": severity_counts,
                    "sentiment_breakdown": sentiment_counts
                },
                "posts": social_scraper.data
            }
            results["metadata"]["total_records"] += len(social_scraper.data)
    
    # Scrape Ookla
    if "Ookla Speedtest" in sources:
        current_source += 1
        progress_bar.progress(current_source / total_sources)
        status_text.text(f"🌐 Scraping Ookla data... ({current_source}/{total_sources})")
        
        ookla_scraper = OoklaScraper()
        ookla_scraper.scrape_global_index()
        ookla_scraper.scrape_isp_performance()
        
        if ookla_scraper.data:
            results["data"]["ookla_global"] = {
                "summary": {
                    "total_countries": len(ookla_scraper.data),
                    "data_type": "global_network_performance"
                },
                "performance_data": ookla_scraper.data
            }
            results["metadata"]["total_records"] += len(ookla_scraper.data)
    
    # Scrape Custom URLs
    if "Custom URLs" in sources and custom_urls:
        current_source += 1
        progress_bar.progress(current_source / total_sources)
        status_text.text(f"🔗 Scraping custom URLs... ({current_source}/{total_sources})")
        
        import requests
        from bs4 import BeautifulSoup
        
        custom_data = []
        for url in custom_urls[:20]:  # cap per run to limit load on target sites
            if not is_safe_public_url(url):
                custom_data.append({
                    "url": url,
                    "error": "Blocked: only public http/https URLs without embedded credentials are fetched.",
                    "scraped_at": datetime.now().isoformat()
                })
                continue
            try:
                response = requests.get(
                    url, timeout=10,
                    headers={"User-Agent": "customer-insights-AI-POC/0.2 (+https://github.com)"},
                )
                response.raise_for_status()
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract text content
                paragraphs = soup.find_all('p')
                text_content = ' '.join([p.get_text() for p in paragraphs[:10]])
                
                custom_data.append({
                    "url": url,
                    "title": soup.find('title').get_text() if soup.find('title') else "No title",
                    "content_preview": text_content[:500],
                    "scraped_at": datetime.now().isoformat()
                })
            except Exception as e:
                custom_data.append({
                    "url": url,
                    "error": str(e),
                    "scraped_at": datetime.now().isoformat()
                })
        
        if custom_data:
            results["data"]["custom_urls"] = {
                "summary": {
                    "total_urls": len(custom_data),
                    "successful": sum(1 for d in custom_data if 'error' not in d)
                },
                "urls": custom_data
            }
            results["metadata"]["total_records"] += len(custom_data)
    
    # Complete progress
    progress_bar.progress(1.0)
    status_text.text("✅ Extraction complete!")
    time.sleep(1)
    progress_bar.empty()
    status_text.empty()
    
    return results

def display_json_viewer(data):
    """Display JSON data with syntax highlighting and search functionality."""
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    
    # Add search functionality
    search_term = st.text_input("🔍 Search in JSON", placeholder="Enter search term...")
    
    if search_term:
        # Highlight search terms in JSON
        highlighted_json = json_str.replace(search_term, f"**{search_term}**")
        st.code(highlighted_json, language="json")
    else:
        st.json(data)
    
    return json_str

def export_to_csv(data):
    """Convert extraction data to CSV format."""
    output = io.StringIO()
    
    # Flatten the data structure for CSV
    rows = []
    
    if "social_media" in data.get("data", {}):
        for post in data["data"]["social_media"].get("posts", []):
            rows.append({
                "source": "Social Media",
                "platform": post.get("source", ""),
                "text": post.get("text", ""),
                "sentiment": post.get("sentiment_score", ""),
                "issue_type": post.get("issue_type", ""),
                "severity": post.get("severity", ""),
                "timestamp": post.get("timestamp", "")
            })
    
    if "ookla_global" in data.get("data", {}):
        for perf in data["data"]["ookla_global"].get("performance_data", []):
            rows.append({
                "source": "Ookla",
                "country": perf.get("country", ""),
                "download_mbps": perf.get("download_mbps", ""),
                "upload_mbps": perf.get("upload_mbps", ""),
                "latency_ms": perf.get("latency_ms", ""),
                "rank": perf.get("rank", ""),
                "timestamp": perf.get("timestamp", "")
            })
    
    if rows:
        df = pd.DataFrame(rows)
        df.to_csv(output, index=False)
        return output.getvalue()
    
    return None

def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<p class="main-header">🔍 Nokia Insights Web Scraper</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Extract customer feedback and performance data from public sources</p>', unsafe_allow_html=True)
    
    # Sidebar - Configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Keywords input
        st.subheader("🔑 Keywords")
        keywords_input = st.text_area(
            "Enter keywords (one per line or comma-separated)",
            value="Nokia router, Nokia WiFi, Nokia mesh, Nokia network, Nokia gateway",
            height=120,
            help="These keywords will guide the content extraction"
        )
        
        # Process keywords
        if ',' in keywords_input:
            keywords = [k.strip() for k in keywords_input.split(',') if k.strip()]
        else:
            keywords = [k.strip() for k in keywords_input.split('\n') if k.strip()]
        
        st.caption(f"✓ {len(keywords)} keywords configured")
        
        # Show keywords as badges
        if keywords:
            st.markdown("**Active Keywords:**")
            keywords_html = " ".join([f'<span class="keyword-badge">{kw}</span>' for kw in keywords[:5]])
            if len(keywords) > 5:
                keywords_html += f' <span class="keyword-badge">+{len(keywords)-5} more</span>'
            st.markdown(keywords_html, unsafe_allow_html=True)
        
        st.divider()
        
        # Timeline Filter
        st.subheader("📅 Timeline Filter")
        timeline_options = ["Last 7 days", "Last 30 days", "Last 90 days", "Last 1 year", "Custom range"]
        timeline_filter = st.selectbox(
            "Select time range",
            options=timeline_options,
            index=1,  # Default to Last 30 days
            help="Filter extracted data by time range"
        )
        
        # Custom date range picker
        custom_start = None
        custom_end = None
        if timeline_filter == "Custom range":
            col1, col2 = st.columns(2)
            with col1:
                custom_start = st.date_input("Start date", value=datetime.now() - timedelta(days=30))
            with col2:
                custom_end = st.date_input("End date", value=datetime.now())
            
            # Convert to datetime
            custom_start = datetime.combine(custom_start, datetime.min.time())
            custom_end = datetime.combine(custom_end, datetime.max.time())
        
        st.session_state.timeline_filter = timeline_filter
        
        st.divider()
        
        # Data sources
        st.subheader("📊 Data Sources")
        sources = []
        
        if st.checkbox("Meta Platforms (Facebook, Instagram, Twitter)", value=True):
            sources.append("Meta Platforms (Facebook, Instagram, Twitter)")
        
        if st.checkbox("Ookla Speedtest", value=True):
            sources.append("Ookla Speedtest")
        
        custom_url_enabled = st.checkbox("Custom URLs")
        if custom_url_enabled:
            sources.append("Custom URLs")
        
        # Custom URLs input
        custom_urls = []
        if custom_url_enabled:
            st.subheader("🔗 Custom URLs")
            custom_url_input = st.text_area(
                "Enter URLs (one per line)",
                height=100,
                placeholder="https://example.com\nhttps://another-site.com"
            )
            custom_urls = [url.strip() for url in custom_url_input.split('\n') if url.strip()]
            if custom_urls:
                st.caption(f"✓ {len(custom_urls)} URLs to scrape")
        
        st.divider()
        
        # About section
        with st.expander("ℹ️ About"):
            st.markdown("""
            **Nokia Insights Scraper**
            
            This tool extracts customer complaints and performance data about Nokia network equipment from:
            - Social media platforms
            - Network performance databases
            - Custom web pages
            
            All data is structured in JSON format for easy analysis.
            """)
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("🚀 Extraction Control")
    
    with col2:
        # Run extraction button
        if st.button("▶️ Run Extraction", width='stretch', type="primary"):
            if not sources:
                st.error("⚠️ Please select at least one data source")
            else:
                # Show extraction info
                with st.container():
                    st.info(f"Starting extraction with {len(keywords)} keywords from {len(sources)} source(s)...")
                
                # Execute scraping
                start_time = time.time()
                
                try:
                    results = scrape_data(keywords, sources, custom_urls if custom_url_enabled else None)
                    
                    # Calculate execution time
                    execution_time = time.time() - start_time
                    results["metadata"]["execution_time_seconds"] = round(execution_time, 2)
                    
                    # Store in session state
                    st.session_state.extraction_results = results
                    st.session_state.extraction_metadata = results["metadata"]
                    
                    # Success message
                    st.success(f"✅ Extraction completed in {execution_time:.2f} seconds!")
                    
                except Exception as e:
                    st.error(f"❌ Extraction failed: {str(e)}")
                    st.exception(e)
    
    # Display results if available
    if st.session_state.extraction_results:
        st.divider()
        
        # Apply timeline filter to data
        filtered_data = filter_data_by_timeline(
            st.session_state.extraction_results.get("data"),
            timeline_filter,
            custom_start,
            custom_end
        )
        
        # Metrics row
        st.subheader("📈 Extraction Summary")
        st.caption(f"Filtered by: {timeline_filter}")
        
        metadata = st.session_state.extraction_metadata
        
        # Calculate filtered stats
        filtered_total = 0
        if "social_media" in filtered_data:
            filtered_total += filtered_data["social_media"]["summary"]["total_posts"]
        if "ookla_global" in filtered_data:
            filtered_total += len(filtered_data["ookla_global"].get("performance_data", []))
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Filtered Records", filtered_total)
        
        with col2:
            st.metric("Data Sources", len(metadata.get("sources", [])))
        
        with col3:
            st.metric("Keywords Used", len(metadata.get("keywords", [])))
        
        with col4:
            st.metric("Execution Time", f"{metadata.get('execution_time_seconds', 0)}s")
        
        # Detailed summary
        st.subheader("📊 Insights & Analysis")
        
        tabs = st.tabs(["📊 Insights", "📡 Performance", "📄 Raw JSON", "🤖 AI Chatbot"])
        
        # Insights Tab (Social Media)
        with tabs[0]:
            if "social_media" in filtered_data:
                social_data = filtered_data["social_media"]
                summary = social_data["summary"]
                
                st.markdown("### Social Media Customer Insights")
                st.caption(f"Showing {summary['total_posts']} posts filtered by {timeline_filter}")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total Posts", summary["total_posts"])
                
                with col2:
                    st.metric("Avg Sentiment", f"{summary['avg_sentiment']:.2f}")
                    sentiment_color = "🟢" if summary['avg_sentiment'] > -0.3 else "🟡" if summary['avg_sentiment'] > -0.7 else "🔴"
                    st.caption(f"{sentiment_color} Sentiment Indicator")
                
                with col3:
                    high_severity = summary["by_severity"].get("high", 0)
                    st.metric("Critical Issues", high_severity, delta=f"{(high_severity/summary['total_posts']*100):.1f}%")
                
                st.markdown("---")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**📋 Issues by Type**")
                    if summary.get("by_issue_type"):
                        issue_df = pd.DataFrame([
                            {"Issue Type": k.replace("_", " ").title(), "Count": v}
                            for k, v in summary["by_issue_type"].items()
                        ]).sort_values("Count", ascending=False)
                        st.dataframe(issue_df, hide_index=True, width='stretch')
                
                with col2:
                    st.markdown("**⚠️ Severity Distribution**")
                    severity_df = pd.DataFrame([
                        {"Severity": k.capitalize(), "Count": v}
                        for k, v in summary["by_severity"].items()
                    ])
                    st.dataframe(severity_df, hide_index=True, width='stretch')
                
                # Display posts
                with st.expander(f"📱 View All {summary['total_posts']} Posts"):
                    st.json(social_data["posts"])
            else:
                st.info("No social media data extracted")
        
        # Performance Tab (Ookla)
        with tabs[1]:
            if "ookla_global" in filtered_data:
                ookla_data = filtered_data["ookla_global"]
                st.markdown("### 📡 Network Performance Metrics")
                
                perf_data = ookla_data.get("performance_data", [])
                if perf_data:
                    # Convert to DataFrame for better display
                    df = pd.DataFrame(perf_data)
                    
                    # Summary metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Countries Analyzed", len(df))
                    with col2:
                        avg_download = df["download_mbps"].mean() if "download_mbps" in df.columns else 0
                        st.metric("Avg Download", f"{avg_download:.1f} Mbps")
                    with col3:
                        avg_latency = df["latency_ms"].mean() if "latency_ms" in df.columns else 0
                        st.metric("Avg Latency", f"{avg_latency:.1f} ms")
                    
                    st.markdown("---")
                    
                    # Display data table
                    st.dataframe(
                        df[["country", "download_mbps", "upload_mbps", "latency_ms", "rank"]].head(20),
                        hide_index=True,
                        width='stretch'
                    )
                    
                    # Full data in expander
                    with st.expander("📊 View Complete Performance Data"):
                        st.json(perf_data)
                else:
                    st.info("No performance data available")
            else:
                st.info("No Ookla data extracted")
        
        # Raw JSON Tab
        with tabs[2]:
            st.markdown("### 📄 Complete Extraction Results")
            json_str = display_json_viewer({"metadata": metadata, "data": filtered_data})
            
        # AI Report Tab
        with tabs[3]:
            # AI Chatbot Section (always visible when data is available)
            st.markdown("---")
            st.markdown("### 🤖 AI Chatbot")
            st.caption("Ask questions about your customer data and get AI-powered insights")
            
            # Check if data is available
            if not filtered_data:
                st.warning("⚠️ No data available. Please extract data first using the sidebar.")
                
                # Show openpyxl installation option if not available
                if not OPENPYXL_AVAILABLE:
                    st.info("💡 **Excel downloads are not available.** To enable Excel report downloads:")
                    if st.button("🔧 Install Excel Support (openpyxl)"):
                        st.info("Installing openpyxl... Please wait.")
                        try:
                            import subprocess
                            result = subprocess.run([
                                "C:/Users/DeepakVemula(Quadran/Downloads/customer-insights-ai 2/.venv/Scripts/pip.exe", 
                                "install", "openpyxl", "--quiet"
                            ], capture_output=True, text=True, cwd="c:\\Users\\DeepakVemula(Quadran\\Downloads\\customer-insights-ai 2\\customer-insights-ai")
                            
                            if result.returncode == 0:
                                st.success("✅ openpyxl installed successfully! Please refresh the page.")
                                st.rerun()
                            else:
                                st.error(f"❌ Installation failed: {result.stderr}")
                        except Exception as e:
                            st.error(f"❌ Installation error: {str(e)}")
                            st.info("Alternatively, run this command in your terminal: pip install openpyxl")
            else:
                st.success(f"✅ Data ready for analysis ({filtered_total} records)")
                
                # Show Excel status
                if OPENPYXL_AVAILABLE:
                    st.info("📊 Excel downloads are available")
                else:
                    st.warning("⚠️ Excel downloads not available - install openpyxl to enable")
                
                # Show data availability status
                if filtered_data and len(filtered_data) > 0:
                    total_records = 0
                    if "social_media" in filtered_data:
                        total_records += filtered_data["social_media"]["summary"]["total_posts"]
                    if "ookla_global" in filtered_data:
                        total_records += len(filtered_data["ookla_global"])
                    st.success(f"✅ Data ready for analysis! ({total_records} records available)")
                else:
                    st.warning("⚠️ No data available. Please run extraction first to enable AI questions and reports.")
                
                # Initialize chat history
                if 'chat_history' not in st.session_state:
                    st.session_state.chat_history = []
                
                # Display chat history
                if st.session_state.chat_history:
                    st.info(f"💬 Chat history: {len(st.session_state.chat_history)} messages")
                    for i, message in enumerate(st.session_state.chat_history):
                        print(f"📜 History message {i}: {message['role']} - {message['content'][:50]}...")
                        with st.chat_message(message["role"]):
                            st.markdown(message["content"])
                else:
                    st.info("💭 No chat history yet. Ask a question to start the conversation!")
                    print("📜 No chat history")
                
                # Chat input using text input + button (more reliable than st.chat_input)
                st.markdown("---")
                col1, col2 = st.columns([4, 1])
                with col1:
                    user_question = st.text_input("Ask a question about your data:", key="chat_input", placeholder="e.g., What are the main customer issues?")
                with col2:
                    ask_button = st.button("🚀 Ask", width='stretch')
                
                if ask_button and user_question.strip():
                    print(f"🤖 Chat input received: {user_question}")
                    
                    # Check if user is asking for a report
                    is_report_request = any(word in user_question.lower() for word in ["report", "generate", "create", "download", "export", "analysis"])
                    report_type = detect_report_type(user_question) if is_report_request else None
                    
                    # Add user message to history
                    st.session_state.chat_history.append({"role": "user", "content": user_question})
                    print(f"📝 Added user message to history. History length: {len(st.session_state.chat_history)}")
                    
                    # Display user message
                    with st.chat_message("user"):
                        st.markdown(user_question)
                    
                    # Get AI response
                    with st.chat_message("assistant"):
                        with st.spinner("🤔 Analyzing your data..."):
                            try:
                                if is_report_request:
                                    # Check if there's data available for report generation
                                    if not filtered_data or len(filtered_data) == 0:
                                        response = """📊 **No Data Available for Report Generation**

I need customer data to generate reports! Please:

1. **Configure extraction settings** in the sidebar
2. **Click "▶️ Run Extraction"** to collect data
3. **Then request reports** and I'll generate comprehensive analysis!

Extract some data first, then I can create detailed reports for you! 📈"""
                                        print("⚠️ No data available for report generation")
                                        st.warning("No data available. Please run extraction first!")
                                        st.markdown(response)
                                    else:
                                        print(f"📊 Generating {report_type} report...")
                                        response = generate_dynamic_report(filtered_data, user_question, report_type)
                                        st.markdown(response)
                                    
                                    # Store the report for download
                                    st.session_state.last_generated_report = {
                                        "content": response,
                                        "type": report_type,
                                        "question": user_question,
                                        "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                                    }
                                    
                                    # Show download options
                                    st.success("✅ Report generated successfully!")
                                    
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        # PDF Download
                                        pdf_content = f"""# {report_type.title()} Report

**Generated:** {st.session_state.last_generated_report['timestamp']}
**Question:** {st.session_state.last_generated_report['question']}

---

{response}

---
*Generated by Nokia Customer Insights AI*
"""
                                        st.download_button(
                                            label="📄 Download PDF",
                                            data=pdf_content,
                                            file_name=f"{report_type}_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                                            mime="text/markdown",
                                            help="Download as Markdown (can be converted to PDF)"
                                        )
                                    
                                    with col2:
                                        # Excel Download - only if openpyxl is available
                                        if OPENPYXL_AVAILABLE:
                                            excel_data = create_excel_data(filtered_data, report_type)
                                            if excel_data is not None:
                                                import io
                                                buffer = io.BytesIO()
                                                excel_data.to_excel(buffer, index=False, engine='openpyxl')
                                                buffer.seek(0)
                                                st.download_button(
                                                    label="📊 Download Excel",
                                                    data=buffer,
                                                    file_name=f"{report_type}_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                                                )
                                            else:
                                                st.button("📊 Excel Unavailable", disabled=True, help="Excel data could not be generated")
                                        else:
                                            st.button("📊 Install Excel Support", disabled=True, help="Run: pip install openpyxl")
                                    
                                    with col3:
                                        # JSON Download
                                        json_data = json.dumps({
                                            "report_type": report_type,
                                            "question": user_question,
                                            "generated_at": st.session_state.last_generated_report['timestamp'],
                                            "data_summary": create_data_summary(filtered_data),
                                            "analysis": response
                                        }, indent=2)
                                        st.download_button(
                                            label="📋 Download JSON",
                                            data=json_data,
                                            file_name=f"{report_type}_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                                            mime="application/json"
                                        )
                                    
                                else:
                                    # Check if there's data available for questions
                                    if not filtered_data or len(filtered_data) == 0:
                                        response = """🤖 **No Data Available**

I need some data to answer your questions! Please follow these steps:

1. **Configure your extraction settings** in the sidebar above
2. **Click "▶️ Run Extraction"** to scrape customer data
3. **Wait for the extraction to complete**
4. **Then ask me questions** about your customer insights!

Try extracting some data first, then I can help you analyze it! 📊"""
                                        print("⚠️ No data available for chatbot questions")
                                        st.warning("No data available. Please run extraction first!")
                                        st.markdown(response)
                                    else:
                                        print(f"🔍 Calling query_openai with data keys: {list(filtered_data.keys())}")
                                        response = query_openai(filtered_data, user_question)
                                        print(f"✅ Got response from OpenAI, length: {len(response)}")
                                        st.markdown(response)
                                        print("📤 Response displayed successfully")
                                
                            except Exception as e:
                                error_msg = f"❌ Error: {str(e)}"
                                print(f"❌ Error in chatbot: {str(e)}")
                                st.error(error_msg)
                                response = error_msg
                    
                    # Add assistant response to history
                    st.session_state.chat_history.append({"role": "assistant", "content": response})
                    print(f"💾 Added assistant response to history. Total history: {len(st.session_state.chat_history)}")
                
                # Clear chat history button
                if st.button("🗑️ Clear Chat History"):
                    st.session_state.chat_history = []
                    st.success("Chat history cleared!")
            
            st.markdown("---")
            
            # Display report if generated
            if 'current_ai_report' in st.session_state:
                st.markdown("---")
                
                # Report content
                st.markdown(st.session_state['current_ai_report'])
                
                # Download button (prominent placement)
                st.markdown("---")
                
                report_content = f"""# Nokia Customer Insights Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Timeline:** {st.session_state.get('report_timeline', timeline_filter)}
**Total Records Analyzed:** {st.session_state.get('report_total', filtered_total)}

---

{st.session_state['current_ai_report']}

---
*Generated by Nokia Insights AI Platform*
"""
                
                col1, col2, col3 = st.columns([2, 1, 2])
                with col2:
                    st.download_button(
                        label="📥 Download Report",
                        data=report_content,
                        file_name=f"ai_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                        mime="text/markdown",
                        width='stretch',
                        type="primary"
                    )
    
    else:
        # Empty state
        st.info("👆 Configure your extraction settings in the sidebar and click 'Run Extraction' to begin")
        
        # Sample output preview
        with st.expander("📋 Sample Output Preview"):
            sample_output = {
                "metadata": {
                    "extracted_at": "2026-01-09T12:00:00",
                    "keywords": ["Nokia router", "Nokia WiFi"],
                    "sources": ["Meta Platforms", "Ookla Speedtest"],
                    "total_records": 27
                },
                "data": {
                    "social_media": {
                        "summary": {
                            "total_posts": 15,
                            "avg_sentiment": -0.78,
                            "by_severity": {"high": 7, "medium": 8}
                        },
                        "posts": "..."
                    },
                    "ookla_global": {
                        "summary": {"total_countries": 15},
                        "performance_data": "..."
                    }
                }
            }
            st.json(sample_output)

if __name__ == "__main__":
    main()
