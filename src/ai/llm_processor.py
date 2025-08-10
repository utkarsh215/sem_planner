import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics.pairwise import cosine_similarity
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMProcessor:
    def __init__(self, config: dict):
        self.config = config
        logger.info("Initializing LLM processor with local models...")
        
        # Initialize sentence transformer for embeddings
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize zero-shot classifier for intent classification
        self.classifier = pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli",
            device=0 if torch.cuda.is_available() else -1
        )
        
        # Initialize text generation for theme creation
        try:
            self.text_generator = pipeline(
                "text2text-generation",
                model="google/flan-t5-base",
                device=0 if torch.cuda.is_available() else -1
            )
        except:
            logger.warning("Could not load text generation model, using rule-based approach")
            self.text_generator = None
    
    def cluster_keywords(self, keywords_df: pd.DataFrame) -> pd.DataFrame:
        """Cluster keywords using semantic similarity"""
        
        logger.info(f"Clustering {len(keywords_df)} keywords...")
        
        # Get keyword embeddings
        keywords = keywords_df['keyword'].tolist()
        embeddings = self.embedding_model.encode(keywords)
        
        # Determine optimal number of clusters
        n_clusters = min(20, max(5, len(keywords) // 20))
        
        # Perform clustering
        if len(keywords) > 10:
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            clusters = kmeans.fit_predict(embeddings)
        else:
            # For small datasets, use DBSCAN
            dbscan = DBSCAN(eps=0.5, min_samples=2, metric='cosine')
            clusters = dbscan.fit_predict(embeddings)
        
        keywords_df['cluster_id'] = clusters
        
        # Name clusters based on common terms
        keywords_df['cluster_name'] = keywords_df.groupby('cluster_id')['keyword'].transform(
            lambda x: self._generate_cluster_name(x.tolist())
        )
        
        return keywords_df
    
    def _generate_cluster_name(self, keywords: List[str]) -> str:
        """Generate a descriptive name for a keyword cluster"""
        
        if not keywords:
            return "General"
        
        # Find common terms
        all_words = ' '.join(keywords).lower().split()
        word_freq = {}
        
        for word in all_words:
            if len(word) > 3:  # Skip short words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Get most common word
        if word_freq:
            most_common = max(word_freq, key=word_freq.get)
            return most_common.title()
        
        return "General"
    
    def classify_intent(self, keywords_df: pd.DataFrame) -> pd.DataFrame:
        """Classify search intent for keywords"""
        
        logger.info("Classifying keyword intent...")
        
        intent_labels = [
            "informational",
            "commercial",
            "transactional",
            "navigational"
        ]
        
        intents = []
        intent_scores = []
        
        # Process in batches for efficiency
        batch_size = 10
        keywords = keywords_df['keyword'].tolist()
        
        for i in range(0, len(keywords), batch_size):
            batch = keywords[i:i+batch_size]
            
            try:
                results = self.classifier(batch, candidate_labels=intent_labels)
                
                for result in results:
                    intents.append(result['labels'][0])
                    intent_scores.append(result['scores'][0])
            except:
                # Fallback to rule-based classification
                for keyword in batch:
                    intent, score = self._rule_based_intent(keyword)
                    intents.append(intent)
                    intent_scores.append(score)
        
        keywords_df['search_intent'] = intents
        keywords_df['intent_confidence'] = intent_scores
        
        return keywords_df
    
    def _rule_based_intent(self, keyword: str) -> Tuple[str, float]:
        """Rule-based intent classification as fallback"""
        
        keyword_lower = keyword.lower()
        
        # Transactional keywords
        if any(word in keyword_lower for word in ['buy', 'purchase', 'order', 'shop', 'price', 'cost', 'deal']):
            return 'transactional', 0.8
        
        # Commercial keywords
        if any(word in keyword_lower for word in ['best', 'top', 'review', 'compare', 'vs', 'alternative']):
            return 'commercial', 0.7
        
        # Informational keywords
        if any(word in keyword_lower for word in ['how', 'what', 'why', 'when', 'guide', 'tutorial', 'learn']):
            return 'informational', 0.7
        
        # Navigational keywords
        if any(word in keyword_lower for word in ['login', 'sign in', 'website', '.com', 'official']):
            return 'navigational', 0.6
        
        # Default to informational
        return 'informational', 0.5
    
    def generate_ad_themes(self, ad_groups: Dict[str, pd.DataFrame]) -> Dict[str, Dict]:
        """Generate Performance Max themes from ad groups"""
        
        logger.info("Generating Performance Max themes...")
        
        themes = {}
        
        for group_name, group_df in ad_groups.items():
            # Get top keywords by ROI score
            top_keywords = group_df.nlargest(10, 'roi_score')['keyword'].tolist() if 'roi_score' in group_df.columns else group_df.head(10)['keyword'].tolist()
            
            # Generate theme
            theme = {
                'name': self._create_theme_name(group_name, top_keywords),
                'description': self._create_theme_description(top_keywords),
                'keywords': top_keywords,
                'audience_signals': self._generate_audience_signals(group_df),
                'ad_suggestions': self._generate_ad_suggestions(group_name, top_keywords)
            }
            
            themes[group_name] = theme
        
        return themes
    
    def _create_theme_name(self, group_name: str, keywords: List[str]) -> str:
        """Create a descriptive theme name"""
        
        if self.text_generator:
            try:
                prompt = f"Create a short marketing theme name for these keywords: {', '.join(keywords[:5])}"
                result = self.text_generator(prompt, max_length=20, num_return_sequences=1)
                return result[0]['generated_text'].strip()
            except:
                pass
        
        # Fallback to rule-based
        if 'Brand' in group_name:
            return "Brand Awareness & Recognition"
        elif 'High Intent' in group_name:
            return "Ready to Buy Customers"
        elif 'Question' in group_name:
            return "Information Seekers"
        elif 'Location' in group_name:
            return "Local Market Focus"
        elif 'Long Tail' in group_name:
            return "Specific Solutions"
        else:
            return f"{group_name} Theme"
    
    def _create_theme_description(self, keywords: List[str]) -> str:
        """Create theme description"""
        
        if self.text_generator and len(keywords) > 0:
            try:
                prompt = f"Write a brief marketing description for a campaign targeting these keywords: {', '.join(keywords[:5])}"
                result = self.text_generator(prompt, max_length=100, num_return_sequences=1)
                return result[0]['generated_text'].strip()
            except:
                pass
        
        # Fallback
        return f"Target users searching for {', '.join(keywords[:3])} and related terms"
    
    def _generate_audience_signals(self, group_df: pd.DataFrame) -> Dict:
        """Generate audience signals for Performance Max"""
        
        signals = {
            'interests': [],
            'demographics': {},
            'behaviors': []
        }
        
        # Analyze keywords for signals
        keywords_text = ' '.join(group_df['keyword'].tolist()).lower()
        
        # Interest signals
        if 'professional' in keywords_text or 'business' in keywords_text:
            signals['interests'].append('Business Professionals')
        if 'student' in keywords_text or 'learn' in keywords_text:
            signals['interests'].append('Students & Learners')
        if 'family' in keywords_text or 'kids' in keywords_text:
            signals['interests'].append('Parents & Families')
        
        # Demographic signals based on intent
        if group_df['search_intent'].mode().values[0] == 'transactional' if 'search_intent' in group_df.columns else False:
            signals['demographics']['income'] = 'Medium to High'
            signals['behaviors'].append('Frequent Online Shoppers')
        
        if group_df['search_intent'].mode().values[0] == 'informational' if 'search_intent' in group_df.columns else False:
            signals['behaviors'].append('Research-Oriented')
            signals['behaviors'].append('Content Consumers')
        
        return signals
    
    def _generate_ad_suggestions(self, group_name: str, keywords: List[str]) -> Dict:
        """Generate ad copy suggestions"""
        
        suggestions = {
            'headlines': [],
            'descriptions': [],
            'cta': []
        }
        
        # Generate headlines
        if 'Brand' in group_name:
            suggestions['headlines'] = [
                f"Official {self.config['brand']['name']} Store",
                f"Trusted by Thousands - {self.config['brand']['name']}",
                f"{self.config['brand']['name']} - Quality You Can Trust"
            ]
            suggestions['cta'] = ["Shop Now", "Learn More", "Get Started"]
            
        elif 'High Intent' in group_name:
            suggestions['headlines'] = [
                "Limited Time Offer - Save Today",
                "Best Deals Available Now",
                "Free Shipping on All Orders"
            ]
            suggestions['cta'] = ["Buy Now", "Shop Today", "Claim Offer"]
            
        else:
            # Generic suggestions based on keywords
            suggestions['headlines'] = [
                f"Find the Best {keywords[0].title() if keywords else 'Solutions'}",
                f"Expert {keywords[0].title() if keywords else 'Services'} Available",
                "Trusted by Industry Leaders"
            ]
            suggestions['cta'] = ["Learn More", "Get Quote", "Contact Us"]
        
        # Generate descriptions
        suggestions['descriptions'] = [
            f"Discover our range of {keywords[0] if keywords else 'products'} and solutions",
            "Quality service with competitive pricing and expert support",
            "Join thousands of satisfied customers. Start today!"
        ]
        
        return suggestions
    
    def optimize_keyword_grouping(self, keywords_df: pd.DataFrame, ad_groups: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
        """Use AI to optimize keyword groupings"""
        
        logger.info("Optimizing keyword groupings with AI...")
        
        optimized_groups = {}
        
        for group_name, group_df in ad_groups.items():
            if len(group_df) < 5:
                optimized_groups[group_name] = group_df
                continue
            
            # Calculate semantic similarity within group
            keywords = group_df['keyword'].tolist()
            embeddings = self.embedding_model.encode(keywords)
            similarity_matrix = cosine_similarity(embeddings)
            
            # Find keywords that don't fit well (low average similarity)
            avg_similarities = similarity_matrix.mean(axis=1)
            threshold = avg_similarities.mean() - avg_similarities.std()
            
            # Keep only well-fitting keywords
            good_fit_mask = avg_similarities >= threshold
            optimized_df = group_df[good_fit_mask].copy()
            
            # Add similarity score
            optimized_df['group_relevance'] = avg_similarities[good_fit_mask]
            
            optimized_groups[group_name] = optimized_df.sort_values('group_relevance', ascending=False)
        
        return optimized_groups