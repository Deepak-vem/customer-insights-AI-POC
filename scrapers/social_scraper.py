"""Social media scraper for customer sentiment and feedback."""

import time
import json
from datetime import datetime, timedelta
from pathlib import Path
import sys
import random

sys.path.append(str(Path(__file__).parent.parent))
from config.settings import SCRAPING_CONFIG, SOCIAL_CONFIG, DATA_DIR


class SocialMediaScraper:
    """Scrapes customer feedback from Meta platforms (Facebook, Instagram)."""
    
    def __init__(self):
        self.headers = {"User-Agent": SCRAPING_CONFIG["user_agent"]}
        self.data = []
        
    def scrape_meta_platforms(self):
        """
        Scrape Meta platforms (Facebook, Instagram) for customer feedback.
        Note: For production, use Meta Graph API with proper credentials.
        """
        print("📱 Scraping Meta platforms (Facebook, Instagram)...")
        
        # Generate sample Meta-style data for demonstration
        # In production, use: Meta Graph API with access tokens
        
        platforms = SOCIAL_CONFIG["meta"]["platforms"]
        keywords = SOCIAL_CONFIG["meta"]["keywords"]
        
        sample_posts = self._generate_meta_sample_data()
        self.data.extend(sample_posts)
        
        print(f"✓ Generated {len(sample_posts)} sample posts (synthetic demo data, not live Meta data)")
        time.sleep(SCRAPING_CONFIG["delay_between_requests"])
        
    def _generate_meta_sample_data(self):
        """Generate realistic sample Meta (Facebook/Instagram) posts about Nokia customer feedback (both positive and negative)."""
        feedback_posts = [
            # Positive feedback
            {
                "platform": "facebook",
                "text": "Upgraded to Nokia WiFi 6 router and WOW! Blazing fast speeds, zero dead zones. Best router I've ever owned! 🚀⭐",
                "sentiment": 0.92,
                "reactions": 892,
                "comments": 234,
                "shares": 156,
                "isp_mentioned": "Nokia",
                "issue_type": "performance_praise"
            },
            {
                "platform": "instagram",
                "text": "Nokia mesh system covering my entire 3-story house perfectly! Easy setup, great app, incredible range 📶✨",
                "sentiment": 0.88,
                "reactions": 745,
                "comments": 198,
                "shares": 123,
                "isp_mentioned": "Nokia",
                "issue_type": "coverage_praise"
            },
            {
                "platform": "facebook",
                "text": "Nokia customer support was AMAZING! Fixed my issue in 10 minutes. Knowledgeable and friendly. Five stars! ⭐⭐⭐⭐⭐",
                "sentiment": 0.95,
                "reactions": 1023,
                "comments": 287,
                "shares": 189,
                "isp_mentioned": "Nokia",
                "issue_type": "customer_service_praise"
            },
            {
                "platform": "twitter",
                "text": "Been using Nokia router for 6 months. ZERO issues. Rock solid connection, consistent speeds. Worth every penny! @Nokia 💯",
                "sentiment": 0.90,
                "reactions": 678,
                "comments": 145,
                "shares": 98,
                "isp_mentioned": "Nokia",
                "issue_type": "reliability_praise"
            },
            {
                "platform": "instagram",
                "text": "Nokia WiFi Beacon design is sleek and modern. Actually looks good in my living room, unlike other bulky routers! 😍",
                "sentiment": 0.82,
                "reactions": 534,
                "comments": 112,
                "shares": 67,
                "isp_mentioned": "Nokia",
                "issue_type": "design_praise"
            },
            {
                "platform": "facebook",
                "text": "Nokia firmware updates are smooth and actually improve performance. Auto-updates overnight - no hassle! 👌",
                "sentiment": 0.85,
                "reactions": 612,
                "comments": 156,
                "shares": 89,
                "isp_mentioned": "Nokia",
                "issue_type": "firmware_praise"
            },
            {
                "platform": "facebook",
                "text": "Nokia parental controls are excellent! Easy to set up, kids can't bypass them, and I get detailed usage reports 👨‍👩‍👧‍👦✅",
                "sentiment": 0.87,
                "reactions": 789,
                "comments": 201,
                "shares": 134,
                "isp_mentioned": "Nokia",
                "issue_type": "features_praise"
            },
            {
                "platform": "instagram",
                "text": "Nokia app is intuitive and powerful. Network optimization, device management, speed tests - all in one place! 📱🎯",
                "sentiment": 0.84,
                "reactions": 567,
                "comments": 134,
                "shares": 78,
                "isp_mentioned": "Nokia",
                "issue_type": "software_praise"
            },
            # Negative feedback (complaints)
            {
                "platform": "facebook",
                "text": "Nokia WiFi Beacon keeps dropping connection every 30 minutes! This is unacceptable for $200 router 😤",
                "sentiment": -0.85,
                "reactions": 423,
                "comments": 156,
                "shares": 67,
                "isp_mentioned": "Nokia",
                "issue_type": "connectivity"
            },
            {
                "platform": "facebook",
                "text": "Anyone else having WiFi coverage issues with their Nokia router? Drops in the bedroom. Dead zones everywhere!",
                "sentiment": -0.65,
                "reactions": 289,
                "comments": 98,
                "shares": 34,
                "isp_mentioned": "Nokia",
                "issue_type": "coverage"
            },
            {
                "platform": "instagram",
                "text": "Nokia router randomly rebooting 4-5 times a day. Third router replacement and SAME ISSUE! 🤬",
                "sentiment": -0.90,
                "reactions": 534,
                "comments": 203,
                "shares": 89,
                "isp_mentioned": "Nokia",
                "issue_type": "hardware_failure"
            },
            {
                "platform": "facebook",
                "text": "Nokia firmware updates keep breaking my settings. Getting tired of reconfiguring everything from scratch!",
                "sentiment": -0.70,
                "reactions": 345,
                "comments": 134,
                "shares": 45,
                "isp_mentioned": "Nokia",
                "issue_type": "firmware"
            },
            {
                "platform": "twitter",
                "text": "@Nokia Support has been USELESS. 3 weeks waiting for callback. Router still not working properly!",
                "sentiment": -0.88,
                "reactions": 567,
                "comments": 201,
                "shares": 123,
                "isp_mentioned": "Nokia",
                "issue_type": "customer_service"
            },
            {
                "platform": "instagram",
                "text": "Nokia mesh system claimed 3000 sq ft coverage. Reality? Can't even reach my garage 50 feet away 📡❌",
                "sentiment": -0.75,
                "reactions": 412,
                "comments": 167,
                "shares": 56,
                "isp_mentioned": "Nokia",
                "issue_type": "false_advertising"
            },
            {
                "platform": "facebook",
                "text": "Nokia router overheating issues. Device gets too hot to touch! Fire hazard? 🔥",
                "sentiment": -0.92,
                "reactions": 678,
                "comments": 245,
                "shares": 189,
                "isp_mentioned": "Nokia",
                "issue_type": "overheating"
            },
            {
                "platform": "facebook",
                "text": "Speed drops to 10mbps on Nokia WiFi 6 router despite 500mbps plan. Ethernet works fine. Router is the problem!",
                "sentiment": -0.68,
                "reactions": 398,
                "comments": 176,
                "shares": 67,
                "isp_mentioned": "Nokia",
                "issue_type": "performance"
            },
            {
                "platform": "instagram",
                "text": "Nokia app crashes constantly. Can't even change basic settings without force quit. Terrible UX! 📱💔",
                "sentiment": -0.72,
                "reactions": 312,
                "comments": 98,
                "shares": 43,
                "isp_mentioned": "Nokia",
                "issue_type": "software"
            },
            {
                "platform": "facebook",
                "text": "Nokia router loses 5GHz band randomly. Have to reboot daily. Paying $250 for this garbage?",
                "sentiment": -0.80,
                "reactions": 456,
                "comments": 189,
                "shares": 78,
                "isp_mentioned": "Nokia",
                "issue_type": "connectivity"
            },
            {
                "platform": "twitter",
                "text": "Nokia parental controls don't work. Kids bypass in 5 minutes. What's the point? @Nokia #disappointed",
                "sentiment": -0.65,
                "reactions": 267,
                "comments": 87,
                "shares": 34,
                "isp_mentioned": "Nokia",
                "issue_type": "features"
            },
            {
                "platform": "facebook",
                "text": "Spent 4 hours on phone with Nokia support. They had NO CLUE how to fix my issue. Ended up returning it.",
                "sentiment": -0.87,
                "reactions": 589,
                "comments": 234,
                "shares": 145,
                "isp_mentioned": "Nokia",
                "issue_type": "customer_service"
            },
            {
                "platform": "instagram",
                "text": "Nokia WiFi Beacon 3 advertised WiFi 6E. Turns out it's WiFi 6 only. Misleading marketing! 😠",
                "sentiment": -0.78,
                "reactions": 423,
                "comments": 156,
                "shares": 89,
                "isp_mentioned": "Nokia",
                "issue_type": "false_advertising"
            },
            {
                "platform": "facebook",
                "text": "Nokia router GUI from 2010. Can't believe they charge premium prices for this outdated interface.",
                "sentiment": -0.60,
                "reactions": 298,
                "comments": 112,
                "shares": 45,
                "isp_mentioned": "Nokia",
                "issue_type": "user_interface"
            },
            {
                "platform": "facebook",
                "text": "Security vulnerabilities STILL not patched after 6 months. Nokia doesn't care about customer safety!",
                "sentiment": -0.95,
                "reactions": 789,
                "comments": 312,
                "shares": 234,
                "isp_mentioned": "Nokia",
                "issue_type": "security"
            },
        ]
        
        posts = []
        for i, post_data in enumerate(feedback_posts):
            created_time = datetime.now() - timedelta(days=random.randint(1, 30))
            sentiment = post_data['sentiment']
            
            # Determine sentiment type and severity
            if sentiment >= 0.7:
                sentiment_type = 'positive'
                severity = 'high_positive' if sentiment >= 0.85 else 'medium_positive'
            elif sentiment >= 0.3:
                sentiment_type = 'neutral'
                severity = 'neutral'
            else:
                sentiment_type = 'negative'
                severity = 'high' if sentiment <= -0.8 else 'medium' if sentiment <= -0.6 else 'low'
            
            posts.append({
                'source': post_data['platform'],
                'post_id': f'meta_{post_data["platform"]}_{i}',
                'title': None,
                'text': post_data['text'],
                'sentiment_score': sentiment,
                'sentiment_type': sentiment_type,
                'engagement': post_data['reactions'] + post_data['comments'] + post_data['shares'],
                'upvotes': post_data['reactions'],
                'comments_count': post_data['comments'],
                'shares_count': post_data.get('shares', 0),
                'isp_mentioned': post_data['isp_mentioned'],
                'created_at': created_time.isoformat(),
                'scraped_at': datetime.now().isoformat(),
                'category': self._categorize_issue(post_data['text']),
                'issue_type': post_data.get('issue_type', 'general'),
                'severity': severity
            })
        
        return posts
    
    def _categorize_issue(self, text):
        """Categorize the type of issue based on keywords."""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['down', 'outage', 'not working', 'no internet']):
            return 'outage'
        elif any(word in text_lower for word in ['slow', 'speed', 'buffering', 'lag']):
            return 'performance'
        elif any(word in text_lower for word in ['customer service', 'support', 'hold', 'wait']):
            return 'customer_service'
        elif any(word in text_lower for word in ['price', 'cost', 'expensive', 'fee']):
            return 'pricing'
        elif any(word in text_lower for word in ['throttl', 'cap', 'limit']):
            return 'policy'
        else:
            return 'general'
    
    def save_data(self):
        """Save scraped social media data to JSON."""
        if not self.data:
            print("⚠️  No data to save")
            return None
        
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        filename = DATA_DIR / f"nokia_feedback_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        # Analyze feedback by type and sentiment
        issue_types = {}
        severity_counts = {'high': 0, 'medium': 0, 'low': 0, 'high_positive': 0, 'medium_positive': 0, 'neutral': 0}
        sentiment_counts = {'positive': 0, 'negative': 0, 'neutral': 0}
        total_engagement = 0
        
        for post in self.data:
            issue_type = post.get('issue_type', 'general')
            issue_types[issue_type] = issue_types.get(issue_type, 0) + 1
            severity_counts[post.get('severity', 'neutral')] += 1
            sentiment_counts[post.get('sentiment_type', 'neutral')] += 1
            total_engagement += post.get('engagement', 0)
        
        # Structure the output with metadata and feedback analysis
        output = {
            "metadata": {
                "source": "Synthetic sample data modelled on Meta platforms (not live-scraped)",
                "is_sample_data": True,
                "scraped_at": datetime.now().isoformat(),
                "total_posts": len(self.data),
                "platforms": list(set(post['source'] for post in self.data)),
                "keyword": "Nokia",
                "focus": "Customer Feedback (Positive & Negative)",
                "avg_sentiment": round(sum(post['sentiment_score'] for post in self.data) / len(self.data), 3),
                "total_engagement": total_engagement,
                "sentiment_breakdown": sentiment_counts
            },
            "feedback_summary": {
                "by_issue_type": issue_types,
                "by_severity": severity_counts,
                "top_topics": sorted(issue_types.items(), key=lambda x: x[1], reverse=True)[:5],
                "positive_highlights": [p for p in self.data if p.get('sentiment_type') == 'positive'][:5],
                "negative_issues": [p for p in self.data if p.get('sentiment_type') == 'negative'][:5]
            },
            "posts": self.data
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Customer feedback data saved to {filename}")
        print(f"  - Total posts: {len(self.data)}")
        print(f"  - Average sentiment: {output['metadata']['avg_sentiment']}")
        print(f"  - Positive: {sentiment_counts['positive']}, Negative: {sentiment_counts['negative']}, Neutral: {sentiment_counts['neutral']}")
        print(f"  - High severity issues: {severity_counts.get('high', 0)}, High positive: {severity_counts.get('high_positive', 0)}")
        
        return filename
    
    def run(self):
        """Execute full scraping pipeline."""
        print("\n" + "="*50)
        print("META PLATFORMS SCRAPER - Customer Feedback")
        print("="*50 + "\n")
        
        self.scrape_meta_platforms()
        return self.save_data()


if __name__ == "__main__":
    scraper = SocialMediaScraper()
    scraper.run()
