import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
import re
from collections import Counter
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class KeywordProcessor:
    def __init__(self, config: dict):
        self.config = config
        self.min_volume = config['campaign_settings']['min_search_volume']
        self.conversion_rate = config['campaign_settings']['conversion_rate']
        self.target_roas = config['campaign_settings']['target_roas']
        
    def consolidate_keywords(self, website_keywords: List[Dict], research_keywords: List[Dict]) -> pd.DataFrame:
        """Consolidate keywords from multiple sources"""
        
        all_keywords = []
        
        # Process website keywords
        for kw_data in website_keywords:
            if 'keywords' in kw_data:
                for kw in kw_data['keywords']:
                    all_keywords.append({
                        'keyword': kw['keyword'],
                        'source': 'website_scrape',
                        'frequency': kw.get('frequency', 0),
                        'search_volume': 0,  # Will be updated
                        'competition': 'Unknown',
                        'cpc': 0.0
                    })
        
        # Add research keywords
        for kw in research_keywords:
            all_keywords.append({
                'keyword': kw['keyword'],
                'source': kw['source'],
                'frequency': 0,
                'search_volume': kw.get('search_volume', 0) if kw.get('search_volume') != 'N/A' else 0,
                'competition': kw.get('competition', 'Unknown'),
                'cpc': float(kw.get('cpc', 0)) if kw.get('cpc') != 'N/A' else 0.0
            })
        
        # Create DataFrame
        df = pd.DataFrame(all_keywords)
        
        # Clean and deduplicate
        df['keyword'] = df['keyword'].str.lower().str.strip()
        df = df.drop_duplicates(subset=['keyword'])
        
        # Calculate keyword metrics
        df = self._calculate_metrics(df)
        
        return df
    
    def _calculate_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate additional keyword metrics"""
        
        # Word count
        df['word_count'] = df['keyword'].str.split().str.len()
        
        # Keyword length
        df['keyword_length'] = df['keyword'].str.len()
        
        # Commercial intent score
        df['commercial_intent'] = df['keyword'].apply(self._score_commercial_intent)
        
        # Question indicator
        df['is_question'] = df['keyword'].str.contains('^(what|how|why|when|where|who|which|can|does|is)', case=False, regex=True)
        
        # Brand/competitor indicator
        brand_name = self.config['brand']['name'].lower()
        df['is_brand'] = df['keyword'].str.contains(brand_name, case=False)
        
        # Estimated clicks
        df['estimated_clicks'] = (df['search_volume'] * 0.02).astype(int)  # Assuming 2% CTR
        
        # Estimated conversions
        df['estimated_conversions'] = df['estimated_clicks'] * self.conversion_rate
        
        # Estimated revenue (assuming average order value)
        avg_order_value = 100  # Default, should be configurable
        df['estimated_revenue'] = df['estimated_conversions'] * avg_order_value
        
        # ROI Score
        df['roi_score'] = np.where(df['cpc'] > 0, 
                                   df['estimated_revenue'] / (df['estimated_clicks'] * df['cpc']), 
                                   0)
        
        return df
    
    def _score_commercial_intent(self, keyword: str) -> float:
        """Score commercial intent of a keyword"""
        
        high_intent_words = ['buy', 'purchase', 'price', 'cost', 'sale', 'deal', 'discount', 
                            'coupon', 'promo', 'cheap', 'affordable', 'best', 'top', 'review']
        medium_intent_words = ['compare', 'vs', 'versus', 'alternative', 'near me', 'local']
        
        keyword_lower = keyword.lower()
        score = 0.0
        
        for word in high_intent_words:
            if word in keyword_lower:
                score += 1.0
        
        for word in medium_intent_words:
            if word in keyword_lower:
                score += 0.5
        
        return min(score, 3.0) / 3.0  # Normalize to 0-1
    
    def filter_keywords(self, df: pd.DataFrame) -> pd.DataFrame:
        """Filter keywords based on criteria"""
        
        # Filter by minimum search volume
        if 'search_volume' in df.columns:
            df = df[df['search_volume'] >= self.min_volume]
        
        # Remove keywords that are too long
        df = df[df['keyword_length'] <= 60]
        
        # Remove keywords with too many words (unless they're questions)
        df = df[(df['word_count'] <= 5) | (df['is_question'] == True)]
        
        # Sort by ROI score
        df = df.sort_values('roi_score', ascending=False)
        
        return df
    
    def group_keywords(self, df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """Group keywords into ad groups"""
        
        ad_groups = {}
        
        # Brand terms
        if self.config['keyword_settings']['include_brand_terms']:
            brand_df = df[df['is_brand'] == True].copy()
            if not brand_df.empty:
                ad_groups['Brand Terms'] = brand_df
        
        # High commercial intent
        high_commercial = df[(df['commercial_intent'] >= 0.7) & (df['is_brand'] == False)].copy()
        if not high_commercial.empty:
            ad_groups['High Intent - Purchase'] = high_commercial.head(
                self.config['keyword_settings']['max_keywords_per_ad_group']
            )
        
        # Questions
        questions = df[df['is_question'] == True].copy()
        if not questions.empty:
            ad_groups['Informational - Questions'] = questions.head(
                self.config['keyword_settings']['max_keywords_per_ad_group']
            )
        
        # Product categories (based on word patterns)
        category_keywords = self._identify_categories(df)
        for category, keywords_df in category_keywords.items():
            if not keywords_df.empty:
                ad_groups[f'Category - {category}'] = keywords_df.head(
                    self.config['keyword_settings']['max_keywords_per_ad_group']
                )
        
        # Long-tail keywords
        if self.config['keyword_settings']['include_long_tail']:
            long_tail = df[df['word_count'] >= 4].copy()
            if not long_tail.empty:
                ad_groups['Long Tail'] = long_tail.head(
                    self.config['keyword_settings']['max_keywords_per_ad_group']
                )
        
        # Location-based
        location_keywords = df[df['keyword'].str.contains('near me|local|in |at ', case=False, regex=True)].copy()
        if not location_keywords.empty:
            ad_groups['Location Based'] = location_keywords.head(
                self.config['keyword_settings']['max_keywords_per_ad_group']
            )
        
        return ad_groups
    
    def _identify_categories(self, df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """Identify product/service categories from keywords"""
        
        categories = {}
        
        # Find common terms that might indicate categories
        all_keywords = ' '.join(df['keyword'].tolist()).lower()
        words = all_keywords.split()
        word_freq = Counter(words)
        
        # Get most common words (potential categories)
        common_words = [word for word, count in word_freq.most_common(20) 
                       if len(word) > 4 and count > 5]
        
        for category_word in common_words[:5]:  # Top 5 categories
            category_df = df[df['keyword'].str.contains(category_word, case=False)].copy()
            if len(category_df) >= 3:  # Minimum 3 keywords for a category
                categories[category_word.title()] = category_df
        
        return categories
    
    def calculate_match_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Assign match types to keywords"""
        
        df['match_type'] = 'broad'
        
        # Exact match for brand terms
        df.loc[df['is_brand'] == True, 'match_type'] = 'exact'
        
        # Exact match for high-value, high-competition keywords
        df.loc[(df['competition'] == 'High') & (df['roi_score'] > df['roi_score'].median()), 'match_type'] = 'exact'
        
        # Phrase match for questions and long-tail
        df.loc[df['is_question'] == True, 'match_type'] = 'phrase'
        df.loc[df['word_count'] >= 4, 'match_type'] = 'phrase'
        
        # Broad match modifier for others with good volume
        df.loc[(df['match_type'] == 'broad') & (df['search_volume'] > 1000), 'match_type'] = 'broad_modifier'
        
        return df
    
    def generate_negative_keywords(self, df: pd.DataFrame) -> List[str]:
        """Generate negative keyword list"""
        
        negative_keywords = [
            'free', 'gratis', 'torrent', 'crack', 'hack', 'pirate',
            'lawsuit', 'complaint', 'scam', 'fraud', 'illegal',
            'job', 'jobs', 'career', 'careers', 'hiring', 'employment',
            'diy', 'homemade', 'make your own', 'tutorial',
            'used', 'second hand', 'refurbished'
        ]
        
        # Add competitor names as negatives if specified
        if 'competitor' in self.config:
            for competitor_url in self.config['competitor'].get('websites', []):
                domain = competitor_url.replace('https://', '').replace('http://', '').replace('www.', '').split('/')[0]
                brand = domain.split('.')[0]
                negative_keywords.append(brand)
        
        return negative_keywords