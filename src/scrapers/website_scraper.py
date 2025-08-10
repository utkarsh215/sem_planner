import asyncio
import re
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import requests
from playwright.async_api import async_playwright
import logging
from collections import Counter
from typing import List, Dict, Set
import nltk
from nltk.corpus import stopwords
from fake_useragent import UserAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebsiteScraper:
    def __init__(self, config: dict):
        self.config = config
        self.ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': self.ua.random})
        
        # Download NLTK data if not present
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
        
        self.stop_words = set(stopwords.words('english'))
        
    async def scrape_website(self, url: str, max_pages: int = 50) -> Dict:
        """Scrape website for content and extract keywords"""
        logger.info(f"Starting scrape of {url}")
        
        domain = urlparse(url).netloc
        visited_urls = set()
        to_visit = [url]
        page_contents = []
        all_text = []
        meta_keywords = []
        page_titles = []
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=self.ua.random)
            
            while to_visit and len(visited_urls) < max_pages:
                current_url = to_visit.pop(0)
                
                if current_url in visited_urls:
                    continue
                    
                visited_urls.add(current_url)
                
                try:
                    page = await context.new_page()
                    await page.goto(current_url, wait_until='networkidle', timeout=30000)
                    
                    # Get page content
                    content = await page.content()
                    soup = BeautifulSoup(content, 'html.parser')
                    
                    # Extract text
                    text = soup.get_text(separator=' ', strip=True)
                    all_text.append(text)
                    
                    # Extract meta information
                    meta_desc = soup.find('meta', attrs={'name': 'description'})
                    if meta_desc:
                        all_text.append(meta_desc.get('content', ''))
                    
                    meta_keys = soup.find('meta', attrs={'name': 'keywords'})
                    if meta_keys:
                        meta_keywords.extend(meta_keys.get('content', '').split(','))
                    
                    # Extract title
                    title = soup.find('title')
                    if title:
                        page_titles.append(title.text.strip())
                    
                    # Extract headings
                    for heading in soup.find_all(['h1', 'h2', 'h3']):
                        all_text.append(heading.text.strip())
                    
                    # Find internal links
                    for link in soup.find_all('a', href=True):
                        href = link['href']
                        full_url = urljoin(current_url, href)
                        
                        if urlparse(full_url).netloc == domain and full_url not in visited_urls:
                            to_visit.append(full_url)
                    
                    await page.close()
                    
                except Exception as e:
                    logger.error(f"Error scraping {current_url}: {str(e)}")
                    continue
            
            await browser.close()
        
        # Process and extract keywords
        keywords = self._extract_keywords(all_text, meta_keywords, page_titles)
        
        return {
            'url': url,
            'pages_scraped': len(visited_urls),
            'keywords': keywords,
            'page_titles': page_titles[:10],
            'meta_keywords': list(set(meta_keywords))[:20]
        }
    
    def _extract_keywords(self, texts: List[str], meta_keywords: List[str], titles: List[str]) -> List[Dict]:
        """Extract and rank keywords from scraped content"""
        
        # Combine all text
        full_text = ' '.join(texts).lower()
        
        # Clean and tokenize
        words = re.findall(r'\b[a-z]+\b', full_text)
        
        # Filter out stop words and short words
        meaningful_words = [w for w in words if w not in self.stop_words and len(w) > 3]
        
        # Count word frequency
        word_freq = Counter(meaningful_words)
        
        # Extract bigrams and trigrams
        bigrams = self._get_ngrams(meaningful_words, 2)
        trigrams = self._get_ngrams(meaningful_words, 3)
        
        # Combine all keywords
        all_keywords = []
        
        # Add single words
        for word, count in word_freq.most_common(100):
            all_keywords.append({
                'keyword': word,
                'type': 'single',
                'frequency': count,
                'score': count / len(meaningful_words)
            })
        
        # Add bigrams
        for bigram, count in bigrams.most_common(50):
            all_keywords.append({
                'keyword': bigram,
                'type': 'bigram',
                'frequency': count,
                'score': count / len(bigrams)
            })
        
        # Add trigrams
        for trigram, count in trigrams.most_common(30):
            all_keywords.append({
                'keyword': trigram,
                'type': 'trigram',
                'frequency': count,
                'score': count / len(trigrams)
            })
        
        # Add meta keywords with boost
        for keyword in meta_keywords:
            keyword_clean = keyword.strip().lower()
            if keyword_clean:
                all_keywords.append({
                    'keyword': keyword_clean,
                    'type': 'meta',
                    'frequency': 10,  # Boost meta keywords
                    'score': 0.8
                })
        
        # Sort by score
        all_keywords.sort(key=lambda x: x['score'], reverse=True)
        
        return all_keywords[:200]
    
    def _get_ngrams(self, words: List[str], n: int) -> Counter:
        """Generate n-grams from word list"""
        ngrams = []
        for i in range(len(words) - n + 1):
            ngram = ' '.join(words[i:i+n])
            ngrams.append(ngram)
        return Counter(ngrams)
    
    async def scrape_multiple_sites(self, urls: List[str]) -> List[Dict]:
        """Scrape multiple websites concurrently"""
        tasks = []
        for url in urls:
            tasks.append(self.scrape_website(url, self.config['scraping_settings']['max_pages_per_site']))
        
        results = await asyncio.gather(*tasks)
        return results