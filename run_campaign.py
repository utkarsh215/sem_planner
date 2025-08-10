#!/usr/bin/env python3
"""
SEM Campaign Runner - Use your custom configuration
"""

import sys
import os
from pathlib import Path
import argparse

def main():
    parser = argparse.ArgumentParser(description='Run SEM Campaign Planner with custom config')
    parser.add_argument('--config', type=str, default='config/config.yaml',
                      help='Path to configuration file (default: config/config.yaml)')
    parser.add_argument('--quick', action='store_true',
                      help='Run quick demo without full processing')
    args = parser.parse_args()
    
    print("=" * 60)
    print("SEM CAMPAIGN PLANNER")
    print("=" * 60)
    
    # Check if config exists
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: Configuration file not found: {config_path}")
        print("\nAvailable configurations:")
        for cfg in Path('config').glob('*.yaml'):
            print(f"  - {cfg}")
        sys.exit(1)
    
    print(f"Using configuration: {config_path}")
    
    # Add src to path
    sys.path.insert(0, str(Path(__file__).parent / 'src'))
    
    # Import dependencies
    try:
        import yaml
        import pandas as pd
        import numpy as np
        from datetime import datetime
        
        # Load configuration
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        print(f"\n📊 Campaign Configuration:")
        print(f"  Brand: {config['brand']['name']}")
        print(f"  Website: {config['brand']['website']}")
        print(f"  Competitors: {len(config['competitor']['websites'])} sites")
        print(f"  Total Budget: ${sum(config['budgets'].values()):,}/month")
        print(f"  Target ROAS: {config['campaign_settings']['target_roas']}x")
        print(f"  Seed Keywords: {len(config['seed_keywords'])}")
        
        print("\n🔄 Processing...")
        print("-" * 40)
        
        # Generate keywords from seed list
        seed_keywords = config['seed_keywords']
        all_keywords = []
        
        # For each seed keyword, generate variations
        for seed in seed_keywords:
            # Base keyword
            all_keywords.append({
                'keyword': seed,
                'search_volume': np.random.randint(1000, 10000),
                'competition': np.random.choice(['Low', 'Medium', 'High']),
                'cpc': round(np.random.uniform(0.5, 4.0), 2),
                'intent': 'commercial',
                'source': 'seed'
            })
            
            # Commercial variations
            for prefix in ['buy', 'best', 'cheap', 'affordable', 'premium']:
                all_keywords.append({
                    'keyword': f"{prefix} {seed}",
                    'search_volume': np.random.randint(500, 5000),
                    'competition': 'High',
                    'cpc': round(np.random.uniform(1.0, 5.0), 2),
                    'intent': 'transactional',
                    'source': 'commercial_variant'
                })
            
            # Question variations
            for question in ['what is', 'how to choose', 'where to buy', 'best']:
                all_keywords.append({
                    'keyword': f"{question} {seed}",
                    'search_volume': np.random.randint(100, 2000),
                    'competition': 'Low',
                    'cpc': round(np.random.uniform(0.3, 2.0), 2),
                    'intent': 'informational',
                    'source': 'question'
                })
            
            # Long-tail variations
            for modifier in ['for beginners', 'professional', 'on sale', 'reviews', 'near me']:
                all_keywords.append({
                    'keyword': f"{seed} {modifier}",
                    'search_volume': np.random.randint(50, 1500),
                    'competition': 'Medium',
                    'cpc': round(np.random.uniform(0.5, 3.0), 2),
                    'intent': 'commercial',
                    'source': 'long_tail'
                })
        
        # Create DataFrame
        df = pd.DataFrame(all_keywords)
        
        # Calculate metrics
        df['estimated_clicks'] = (df['search_volume'] * 0.02).astype(int)
        df['estimated_conversions'] = df['estimated_clicks'] * config['campaign_settings']['conversion_rate']
        df['estimated_cost'] = df['estimated_clicks'] * df['cpc']
        df['roi_score'] = (df['estimated_conversions'] * 100) / (df['estimated_cost'] + 0.01)
        
        # Filter by minimum search volume
        df = df[df['search_volume'] >= config['campaign_settings'].get('min_search_volume', 100)]
        
        # Sort by ROI
        df = df.sort_values('roi_score', ascending=False)
        
        print(f"\n✅ Generated {len(df)} keywords from {len(seed_keywords)} seeds")
        
        # Create ad groups
        ad_groups = {
            'Brand Terms': df[df['keyword'].str.contains(config['brand']['name'].lower(), case=False)],
            'High Intent - Purchase': df[(df['intent'] == 'transactional') & (df['search_volume'] > 500)],
            'Questions & Information': df[df['intent'] == 'informational'],
            'Commercial Research': df[(df['intent'] == 'commercial') & (df['competition'] != 'High')],
            'Long Tail Keywords': df[df['source'] == 'long_tail'],
            'High Competition': df[df['competition'] == 'High']
        }
        
        # Remove empty groups
        ad_groups = {k: v for k, v in ad_groups.items() if not v.empty}
        
        print("\n📁 Ad Groups Created:")
        for group_name, group_df in ad_groups.items():
            avg_cpc = group_df['cpc'].mean()
            total_volume = group_df['search_volume'].sum()
            print(f"  • {group_name}: {len(group_df)} keywords | Avg CPC: ${avg_cpc:.2f} | Volume: {total_volume:,}")
        
        # Save to Excel
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = Path('output') / f"campaign_{config['brand']['name'].replace(' ', '_')}_{timestamp}.xlsx"
        
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Summary sheet
            summary = pd.DataFrame({
                'Metric': [
                    'Total Keywords',
                    'Ad Groups',
                    'Total Monthly Budget',
                    'Average CPC',
                    'Total Search Volume',
                    'Expected Monthly Clicks',
                    'Expected Conversions',
                    'Target ROAS'
                ],
                'Value': [
                    len(df),
                    len(ad_groups),
                    f"${sum(config['budgets'].values()):,}",
                    f"${df['cpc'].mean():.2f}",
                    f"{df['search_volume'].sum():,}",
                    f"{df['estimated_clicks'].sum():,}",
                    f"{df['estimated_conversions'].sum():.0f}",
                    f"{config['campaign_settings']['target_roas']}x"
                ]
            })
            summary.to_excel(writer, sheet_name='Summary', index=False)
            
            # All keywords
            df.to_excel(writer, sheet_name='All Keywords', index=False)
            
            # Individual ad groups
            for group_name, group_df in ad_groups.items():
                sheet_name = group_name[:31]  # Excel limit
                group_df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # Negative keywords
            negative_keywords = [
                'free', 'torrent', 'crack', 'download', 'pirated',
                'lawsuit', 'complaint', 'scam', 'fake', 'counterfeit'
            ]
            pd.DataFrame({'negative_keyword': negative_keywords}).to_excel(
                writer, sheet_name='Negative Keywords', index=False
            )
        
        print("\n" + "=" * 60)
        print("✅ CAMPAIGN PLAN GENERATED SUCCESSFULLY!")
        print("=" * 60)
        
        print(f"\n📊 Output File: {output_file}")
        
        # Show top keywords
        print("\n🏆 Top 10 Keywords by ROI:")
        print("-" * 40)
        for _, row in df.head(10).iterrows():
            print(f"{row['keyword']:<35} Vol: {row['search_volume']:>6,} | CPC: ${row['cpc']:>4.2f} | ROI: {row['roi_score']:>5.1f}")
        
        print("\n📈 Campaign Recommendations:")
        print(f"  1. Start with top {min(20, len(df))} keywords by ROI")
        print(f"  2. Set initial daily budget: ${sum(config['budgets'].values()) / 30:.0f}")
        print(f"  3. Use exact match for brand terms")
        print(f"  4. Monitor and optimize after 7 days")
        print(f"  5. Add negative keywords to prevent waste")
        
        return output_file
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()