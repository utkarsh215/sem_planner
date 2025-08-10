import pandas as pd
import numpy as np
from typing import Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BidCalculator:
    def __init__(self, config: dict):
        self.config = config
        self.budgets = config['budgets']
        self.conversion_rate = config['campaign_settings']['conversion_rate']
        self.target_roas = config['campaign_settings']['target_roas']
        
    def calculate_optimal_bids(self, keywords_df: pd.DataFrame, campaign_type: str) -> pd.DataFrame:
        """Calculate optimal CPC bids based on budget and goals"""
        
        logger.info(f"Calculating optimal bids for {campaign_type} campaign...")
        
        # Get budget for campaign type
        budget_map = {
            'search': self.budgets['search_ads'],
            'shopping': self.budgets['shopping_ads'],
            'pmax': self.budgets['pmax_ads']
        }
        
        monthly_budget = budget_map.get(campaign_type, self.budgets['search_ads'])
        daily_budget = monthly_budget / 30
        
        # Calculate target CPA based on ROAS
        avg_order_value = 100  # Default AOV
        target_cpa = avg_order_value / self.target_roas
        
        # Calculate max CPC based on conversion rate
        max_cpc = target_cpa * self.conversion_rate
        
        # Add bid recommendations to dataframe
        keywords_df = self._add_bid_recommendations(keywords_df, max_cpc, daily_budget)
        
        return keywords_df
    
    def _add_bid_recommendations(self, df: pd.DataFrame, max_cpc: float, daily_budget: float) -> pd.DataFrame:
        """Add bid recommendations to keyword dataframe"""
        
        # Initialize bid columns
        df['recommended_cpc'] = 0.0
        df['min_bid'] = 0.0
        df['max_bid'] = 0.0
        df['daily_budget_allocation'] = 0.0
        
        # Calculate total potential clicks
        if 'search_volume' in df.columns:
            df['daily_searches'] = df['search_volume'] / 30
            total_daily_searches = df['daily_searches'].sum()
        else:
            total_daily_searches = 1000  # Default estimate
            df['daily_searches'] = 10
        
        # For each keyword, calculate recommended bid
        for idx, row in df.iterrows():
            # Base bid on competition and commercial intent
            base_bid = self._calculate_base_bid(row, max_cpc)
            
            # Adjust for search volume
            volume_adjusted_bid = self._adjust_for_volume(base_bid, row)
            
            # Ensure bid doesn't exceed max CPC
            recommended_bid = min(volume_adjusted_bid, max_cpc)
            
            # Set bid range
            min_bid = recommended_bid * 0.7
            max_bid = recommended_bid * 1.3
            
            # Calculate budget allocation
            keyword_weight = row['daily_searches'] / total_daily_searches if total_daily_searches > 0 else 0.01
            budget_allocation = daily_budget * keyword_weight
            
            # Update dataframe
            df.at[idx, 'recommended_cpc'] = round(recommended_bid, 2)
            df.at[idx, 'min_bid'] = round(min_bid, 2)
            df.at[idx, 'max_bid'] = round(max_bid, 2)
            df.at[idx, 'daily_budget_allocation'] = round(budget_allocation, 2)
        
        return df
    
    def _calculate_base_bid(self, row: pd.Series, max_cpc: float) -> float:
        """Calculate base bid based on keyword attributes"""
        
        base_bid = max_cpc * 0.5  # Start at 50% of max
        
        # Adjust for competition
        if 'competition' in row:
            if row['competition'] == 'High':
                base_bid *= 1.3
            elif row['competition'] == 'Medium':
                base_bid *= 1.0
            else:  # Low
                base_bid *= 0.7
        
        # Adjust for commercial intent
        if 'commercial_intent' in row:
            base_bid *= (1 + row['commercial_intent'] * 0.5)
        
        # Adjust for search intent
        if 'search_intent' in row:
            if row['search_intent'] == 'transactional':
                base_bid *= 1.4
            elif row['search_intent'] == 'commercial':
                base_bid *= 1.2
            elif row['search_intent'] == 'informational':
                base_bid *= 0.6
        
        # Boost brand terms
        if 'is_brand' in row and row['is_brand']:
            base_bid *= 1.5
        
        return base_bid
    
    def _adjust_for_volume(self, base_bid: float, row: pd.Series) -> float:
        """Adjust bid based on search volume"""
        
        if 'search_volume' not in row:
            return base_bid
        
        volume = row['search_volume']
        
        # Higher bids for moderate volume (sweet spot)
        if 1000 <= volume <= 10000:
            return base_bid * 1.1
        elif volume > 10000:
            return base_bid * 0.9  # Slightly lower for high volume (more competition)
        elif volume < 500:
            return base_bid * 0.8  # Lower for very low volume
        
        return base_bid
    
    def calculate_shopping_bids(self, product_data: Dict = None) -> Dict:
        """Calculate Shopping campaign bids"""
        
        shopping_budget = self.budgets['shopping_ads']
        daily_budget = shopping_budget / 30
        
        # Default product categories if none provided
        if not product_data:
            product_data = {
                'High Value Products': {'avg_price': 150, 'margin': 0.4},
                'Mid Value Products': {'avg_price': 75, 'margin': 0.35},
                'Low Value Products': {'avg_price': 25, 'margin': 0.3},
                'Accessories': {'avg_price': 15, 'margin': 0.5},
                'Bundles': {'avg_price': 200, 'margin': 0.45}
            }
        
        shopping_bids = {}
        
        for category, data in product_data.items():
            avg_price = data['avg_price']
            margin = data['margin']
            
            # Calculate profit per sale
            profit = avg_price * margin
            
            # Target CPA should be less than profit
            target_cpa = profit / self.target_roas
            
            # Calculate max CPC
            max_cpc = target_cpa * self.conversion_rate
            
            shopping_bids[category] = {
                'recommended_cpc': round(max_cpc * 0.7, 2),  # Start conservative
                'max_cpc': round(max_cpc, 2),
                'min_cpc': round(max_cpc * 0.4, 2),
                'daily_budget': round(daily_budget / len(product_data), 2),
                'expected_conversions': round(daily_budget / max_cpc * self.conversion_rate, 1),
                'expected_revenue': round(daily_budget / max_cpc * self.conversion_rate * avg_price, 2),
                'expected_roas': round((daily_budget / max_cpc * self.conversion_rate * avg_price) / daily_budget, 2)
            }
        
        return shopping_bids
    
    def calculate_pmax_bids(self, themes: Dict) -> Dict:
        """Calculate Performance Max campaign bids"""
        
        pmax_budget = self.budgets['pmax_ads']
        daily_budget = pmax_budget / 30
        
        pmax_bids = {}
        num_themes = len(themes)
        
        for theme_name, theme_data in themes.items():
            # Allocate budget based on theme priority
            theme_weight = self._calculate_theme_weight(theme_name, theme_data)
            theme_daily_budget = daily_budget * theme_weight
            
            # Calculate target CPA
            avg_order_value = 100  # Default
            target_cpa = avg_order_value / self.target_roas
            
            pmax_bids[theme_name] = {
                'daily_budget': round(theme_daily_budget, 2),
                'target_cpa': round(target_cpa, 2),
                'target_roas': self.target_roas,
                'bid_strategy': 'Maximize Conversion Value',
                'expected_conversions': round(theme_daily_budget / target_cpa, 1),
                'expected_revenue': round(theme_daily_budget * self.target_roas, 2)
            }
        
        return pmax_bids
    
    def _calculate_theme_weight(self, theme_name: str, theme_data: Dict) -> float:
        """Calculate weight for theme budget allocation"""
        
        # Prioritize transactional themes
        if 'Ready to Buy' in theme_name or 'High Intent' in theme_name:
            return 0.3
        elif 'Brand' in theme_name:
            return 0.25
        elif 'Local' in theme_name:
            return 0.2
        else:
            return 0.25 / max(1, len(theme_data.get('keywords', [])) / 10)
    
    def generate_bid_adjustments(self, keywords_df: pd.DataFrame) -> Dict:
        """Generate bid adjustment recommendations"""
        
        adjustments = {
            'device': {},
            'location': {},
            'schedule': {},
            'audience': {}
        }
        
        # Device adjustments
        adjustments['device'] = {
            'mobile': '+20%',  # Mobile typically needs higher bids
            'tablet': '0%',
            'desktop': '-10%'  # Desktop often converts better
        }
        
        # Location adjustments (based on config)
        if 'locations' in self.config:
            primary_locations = self.config['locations'].get('primary', [])
            secondary_locations = self.config['locations'].get('secondary', [])
            
            for loc in primary_locations:
                adjustments['location'][loc] = '+15%'
            
            for loc in secondary_locations:
                adjustments['location'][loc] = '0%'
        
        # Schedule adjustments (typical patterns)
        adjustments['schedule'] = {
            'weekday_business_hours': '+25%',  # 9 AM - 5 PM weekdays
            'weekday_evening': '+10%',  # 5 PM - 10 PM weekdays
            'weekend': '+5%',
            'late_night': '-30%'  # 10 PM - 6 AM
        }
        
        # Audience adjustments
        adjustments['audience'] = {
            'remarketing_all_visitors': '+30%',
            'remarketing_cart_abandoners': '+50%',
            'similar_audiences': '+10%',
            'in_market_audiences': '+20%',
            'custom_intent': '+15%'
        }
        
        return adjustments