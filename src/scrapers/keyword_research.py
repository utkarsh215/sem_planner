import asyncio
import json
import re
import time
from typing import List, Dict
from urllib.parse import quote
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging
from fake_useragent import UserAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FreeKeywordResearch:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        self.setup_selenium()
        
    def setup_selenium(self):
        """Setup headless Chrome for scraping"""
        self.chrome_options = Options()
        self.chrome_options.add_argument("--headless")
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")
        self.chrome_options.add_argument(f"user-agent={self.ua.random}")
        
    def get_google_suggestions(self, keyword: str) -> List[Dict]:
        """Get keyword suggestions from Google Autocomplete"""
        suggestions = []
        
        try:
            # Google Autocomplete API endpoint
            url = f"http://suggestqueries.google.com/complete/search"
            params = {
                'client': 'firefox',
                'q': keyword,
                'hl': 'en'
            }
            
            response = self.session.get(url, params=params, headers={'User-Agent': self.ua.random})
            
            if response.status_code == 200:
                data = response.json()
                if len(data) > 1:
                    for suggestion in data[1]:
                        suggestions.append({
                            'keyword': suggestion,
                            'source': 'google_autocomplete',
                            'search_volume': 'N/A',
                            'competition': 'N/A',
                            'cpc': 'N/A'
                        })
                        
            # Get alphabet soup suggestions
            alphabet = 'abcdefghijklmnopqrstuvwxyz'
            for letter in alphabet:
                query = f"{keyword} {letter}"
                params['q'] = query
                
                try:
                    response = self.session.get(url, params=params, headers={'User-Agent': self.ua.random})
                    if response.status_code == 200:
                        data = response.json()
                        if len(data) > 1:
                            for suggestion in data[1][:3]:  # Top 3 per letter
                                suggestions.append({
                                    'keyword': suggestion,
                                    'source': 'google_alphabet',
                                    'search_volume': 'N/A',
                                    'competition': 'N/A',
                                    'cpc': 'N/A'
                                })
                    time.sleep(0.1)  # Rate limiting
                except:
                    continue
                    
        except Exception as e:
            logger.error(f"Error getting Google suggestions: {str(e)}")
            
        return suggestions
    
    def get_related_searches(self, keyword: str) -> List[Dict]:
        """Scrape Google's related searches"""
        related = []
        
        try:
            driver = webdriver.Chrome(options=self.chrome_options)
            
            # Search Google
            search_url = f"https://www.google.com/search?q={quote(keyword)}"
            driver.get(search_url)
            
            # Wait for page to load
            time.sleep(2)
            
            # Find related searches
            related_elements = driver.find_elements(By.CSS_SELECTOR, "div[data-async-context] a")
            
            for element in related_elements:
                text = element.text.strip()
                if text and text.lower() != keyword.lower():
                    related.append({
                        'keyword': text,
                        'source': 'google_related',
                        'search_volume': 'N/A',
                        'competition': 'N/A',
                        'cpc': 'N/A'
                    })
            
            # Also check "People also ask" section
            paa_elements = driver.find_elements(By.CSS_SELECTOR, "div[jsname='yEVEwb']")
            for element in paa_elements[:5]:
                text = element.text.strip()
                if text:
                    related.append({
                        'keyword': text,
                        'source': 'people_also_ask',
                        'search_volume': 'N/A',
                        'competition': 'N/A',
                        'cpc': 'N/A'
                    })
            
            driver.quit()
            
        except Exception as e:
            logger.error(f"Error getting related searches: {str(e)}")
            
        return related
    
    def scrape_keyword_surfer(self, keyword: str) -> Dict:
        """Simulate Keyword Surfer data extraction"""
        # This would normally integrate with browser extension data
        # For now, we'll estimate based on keyword characteristics
        
        keyword_data = {
            'keyword': keyword,
            'source': 'estimated',
            'search_volume': self._estimate_search_volume(keyword),
            'competition': self._estimate_competition(keyword),
            'cpc': self._estimate_cpc(keyword)
        }
        
        return keyword_data
    
    def _estimate_search_volume(self, keyword: str) -> int:
        """Estimate search volume based on keyword characteristics"""
        word_count = len(keyword.split())
        
        # Base volume estimates
        if word_count == 1:
            base_volume = 10000
        elif word_count == 2:
            base_volume = 5000
        elif word_count == 3:
            base_volume = 2000
        else:
            base_volume = 1000
        
        # Adjust for keyword length
        length_factor = max(0.5, min(1.5, 20 / len(keyword)))
        
        # Add some variance
        import random
        variance = random.uniform(0.5, 1.5)
        
        estimated_volume = int(base_volume * length_factor * variance)
        
        # Round to realistic numbers
        if estimated_volume > 5000:
            estimated_volume = round(estimated_volume, -3)
        elif estimated_volume > 500:
            estimated_volume = round(estimated_volume, -2)
        else:
            estimated_volume = round(estimated_volume, -1)
            
        return max(10, estimated_volume)
    
    def _estimate_competition(self, keyword: str) -> str:
        """Estimate competition level"""
        commercial_terms = ['buy', 'purchase', 'price', 'cost', 'cheap', 'best', 'top', 'review']
        
        keyword_lower = keyword.lower()
        
        if any(term in keyword_lower for term in commercial_terms):
            return 'High'
        elif len(keyword.split()) > 3:
            return 'Low'
        else:
            return 'Medium'
    
    def _estimate_cpc(self, keyword: str) -> float:
        """Estimate CPC based on keyword characteristics"""
        competition = self._estimate_competition(keyword)
        
        if competition == 'High':
            base_cpc = 2.50
        elif competition == 'Medium':
            base_cpc = 1.50
        else:
            base_cpc = 0.75
        
        # Add variance
        import random
        variance = random.uniform(0.7, 1.3)
        
        return round(base_cpc * variance, 2)
    
    def get_question_keywords(self, seed_keyword: str) -> List[Dict]:
        """Generate question-based keywords"""
        questions = []
        
        question_words = ['what', 'how', 'why', 'when', 'where', 'who', 'which', 'can', 'does', 'is']
        modifiers = ['best', 'top', 'most', 'least', 'fastest', 'easiest', 'cheapest']
        
        for q_word in question_words:
            # Basic questions
            questions.append({
                'keyword': f"{q_word} {seed_keyword}",
                'source': 'question_generated',
                'search_volume': self._estimate_search_volume(f"{q_word} {seed_keyword}"),
                'competition': 'Low',
                'cpc': self._estimate_cpc(f"{q_word} {seed_keyword}")
            })
            
            # Questions with modifiers
            for modifier in modifiers[:3]:
                keyword = f"{q_word} is the {modifier} {seed_keyword}"
                questions.append({
                    'keyword': keyword,
                    'source': 'question_generated',
                    'search_volume': self._estimate_search_volume(keyword),
                    'competition': 'Low',
                    'cpc': self._estimate_cpc(keyword)
                })
        
        return questions
    
    def get_commercial_variants(self, keyword: str) -> List[Dict]:
        """Generate commercial intent variations"""
        variants = []
        
        prefixes = ['buy', 'best', 'cheap', 'top', 'affordable', 'premium', 'professional']
        suffixes = ['for sale', 'reviews', 'pricing', 'cost', 'near me', 'online', 'discount']
        
        for prefix in prefixes:
            variant = f"{prefix} {keyword}"
            variants.append({
                'keyword': variant,
                'source': 'commercial_variant',
                'search_volume': self._estimate_search_volume(variant),
                'competition': 'High',
                'cpc': self._estimate_cpc(variant)
            })
        
        for suffix in suffixes:
            variant = f"{keyword} {suffix}"
            variants.append({
                'keyword': variant,
                'source': 'commercial_variant',
                'search_volume': self._estimate_search_volume(variant),
                'competition': 'High',
                'cpc': self._estimate_cpc(variant)
            })
        
        return variants
    
    def research_keywords(self, seed_keywords: List[str]) -> List[Dict]:
        """Main method to research keywords from seed list"""
        all_keywords = []
        
        for seed in seed_keywords:
            logger.info(f"Researching keyword: {seed}")
            
            # Get Google suggestions
            suggestions = self.get_google_suggestions(seed)
            all_keywords.extend(suggestions)
            
            # Get related searches
            related = self.get_related_searches(seed)
            all_keywords.extend(related)
            
            # Get base keyword data
            base_data = self.scrape_keyword_surfer(seed)
            all_keywords.append(base_data)
            
            # Generate questions
            questions = self.get_question_keywords(seed)
            all_keywords.extend(questions)
            
            # Generate commercial variants
            commercial = self.get_commercial_variants(seed)
            all_keywords.extend(commercial)
            
            time.sleep(1)  # Rate limiting
        
        # Remove duplicates
        seen = set()
        unique_keywords = []
        for kw in all_keywords:
            if kw['keyword'].lower() not in seen:
                seen.add(kw['keyword'].lower())
                unique_keywords.append(kw)
        
        return unique_keywords