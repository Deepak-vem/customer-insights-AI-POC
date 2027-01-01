"""Ookla Speedtest data scraper for network performance insights."""

import os
import time
import json
import random
from datetime import datetime
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))
from config.settings import SCRAPING_CONFIG, OOKLA_CONFIG, DATA_DIR


class OoklaScraper:
    """Scrapes network performance data from Ookla Speedtest."""
    
    def __init__(self):
        self.base_url = OOKLA_CONFIG["base_url"]
        self.headers = {"User-Agent": SCRAPING_CONFIG["user_agent"]}
        self.data = []
        self.used_sample_data = False
        
    def scrape_global_index(self):
        """Scrape global speedtest index data."""
        print("🌐 Scraping Ookla Global Index data...")

        if os.getenv("OFFLINE_SAMPLE_MODE", "").lower() in {"1", "true", "yes"}:
            print("Offline sample mode: skipping network request, using sample data.")
            self.used_sample_data = True
            self.data.extend(self._generate_sample_data())
            return

        try:
            import requests
            from bs4 import BeautifulSoup

            # Ookla Global Index URL
            url = "https://www.speedtest.net/global-index"
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract data from tables or JSON embedded in page
            # Note: Ookla often embeds data in script tags as JSON
            scripts = soup.find_all('script', type='application/json')
            
            country_data = []
            
            for script in scripts:
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict) and 'ranks' in data:
                        for country in data.get('ranks', []):
                            country_data.append({
                                'country': country.get('name'),
                                'download_mbps': country.get('download', {}).get('speed'),
                                'upload_mbps': country.get('upload', {}).get('speed'),
                                'latency_ms': country.get('latency'),
                                'rank': country.get('rank'),
                                'timestamp': datetime.now().isoformat()
                            })
                except json.JSONDecodeError:
                    continue
            
            if country_data:
                self.data.extend(country_data)
                print(f"✓ Scraped data for {len(country_data)} countries")
            else:
                # Fallback: Generate sample data for demonstration
                print("⚠️  Live data unavailable, generating sample data...")
                self.used_sample_data = True
                self.data.extend(self._generate_sample_data())
                
        except Exception as e:
            print(f"❌ Error scraping Ookla: {e}")
            print("Generating sample data for demonstration...")
            self.used_sample_data = True
            self.data.extend(self._generate_sample_data())
        
        time.sleep(SCRAPING_CONFIG["delay_between_requests"])
        
    def _generate_sample_data(self):
        """Generate sample network performance data."""
        import random
        
        countries = [
            "United States", "Canada", "United Kingdom", "Germany", "France",
            "Japan", "South Korea", "Australia", "Brazil", "India",
            "Singapore", "Netherlands", "Sweden", "Spain", "Italy"
        ]
        
        sample_data = []
        for i, country in enumerate(countries):
            sample_data.append({
                'country': country,
                'download_mbps': round(random.uniform(50, 250), 2),
                'upload_mbps': round(random.uniform(20, 100), 2),
                'latency_ms': round(random.uniform(5, 50), 2),
                'rank': i + 1,
                'timestamp': datetime.now().isoformat(),
                'jitter_ms': round(random.uniform(1, 10), 2),
                'packet_loss_pct': round(random.uniform(0, 3), 2)
            })
        
        return sample_data
    
    def scrape_isp_performance(self):
        """Scrape Nokia network equipment performance comparisons."""
        print("📡 Scraping Nokia network performance data...")
        
        # Generate sample Nokia network equipment data
        isp_data = []
        isps = [
            ("Nokia WiFi Beacon 1", 0.90, "Excellent mesh performance"),
            ("Nokia FastMile 5G", 0.88, "Great for fixed wireless"),
            ("Nokia WiFi Beacon 3", 0.92, "WiFi 6 support"),
            ("Nokia Home Gateway", 0.85, "Solid basic router"),
            ("Nokia Mesh System", 0.91, "Best whole-home coverage"),
            ("Nokia 5G Gateway", 0.87, "5G connectivity leader"),
            ("Nokia WiFi 6E Router", 0.94, "Top tier performance"),
        ]
        
        for isp_name, satisfaction, issues in isps:
            isp_data.append({
                'product_name': isp_name,
                'avg_download_mbps': round(random.uniform(50, 200), 2),
                'avg_upload_mbps': round(random.uniform(10, 50), 2),
                'avg_latency_ms': round(random.uniform(10, 60), 2),
                'consistency_score': satisfaction,
                'customer_satisfaction': satisfaction,
                'known_issues': issues,
                'complaints_count': int((1 - satisfaction) * 100),
                'timestamp': datetime.now().isoformat()
            })
        
        # Save Nokia equipment data separately in JSON (synthetic sample data)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        isp_file = DATA_DIR / f"nokia_performance_{datetime.now().strftime('%Y%m%d')}.json"
        
        output = {
            "metadata": {
                "source": "Synthetic sample data (Nokia network equipment performance)",
                "is_sample_data": True,
                "scraped_at": datetime.now().isoformat(),
                "total_products": len(isp_data),
                "vendor": "Nokia"
            },
            "products": isp_data
        }
        
        with open(isp_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Nokia equipment data saved to {isp_file}")
        
        return isp_data
    
    def save_data(self):
        """Save scraped data to JSON."""
        if not self.data:
            print("⚠️  No data to save")
            return None
        
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        filename = DATA_DIR / f"ookla_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        # Structure the output with metadata
        output = {
            "metadata": {
                "source": "Sample data (live Ookla data unavailable or offline mode)" if self.used_sample_data else "Ookla Speedtest Global Index",
                "is_sample_data": self.used_sample_data,
                "scraped_at": datetime.now().isoformat(),
                "total_records": len(self.data),
                "data_type": "global_network_performance"
            },
            "performance_data": self.data
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        print(f"✓ Data saved to {filename}")
        
        return filename
    
    def run(self):
        """Execute full scraping pipeline."""
        print("\n" + "="*50)
        print("OOKLA SPEEDTEST SCRAPER")
        print("="*50 + "\n")
        
        self.scrape_global_index()
        self.scrape_isp_performance()
        return self.save_data()


if __name__ == "__main__":
    scraper = OoklaScraper()
    scraper.run()
