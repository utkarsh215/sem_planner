#!/usr/bin/env python3
"""
Test script to verify the SEM planner setup and run a demo
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def check_dependencies():
    """Check if required dependencies are available"""
    required = {
        'yaml': 'PyYAML',
        'pandas': 'pandas',
        'numpy': 'numpy',
        'bs4': 'beautifulsoup4',
        'requests': 'requests'
    }
    
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
            print(f"[OK] {package} installed")
        except ImportError:
            missing.append(package)
            print(f"[MISSING] {package} missing")
    
    return missing

def create_demo_config():
    """Create a demo configuration file"""
    demo_config = """# Demo SEM Campaign Configuration
brand:
  website: "https://www.example-fitness-brand.com"
  name: "FitLife Pro"
  description: "Premium fitness equipment and supplements"

competitor:
  websites:
    - "https://www.example-competitor1.com"
    - "https://www.example-competitor2.com"

locations:
  primary:
    - "New York, NY"
    - "Los Angeles, CA"
  secondary:
    - "Chicago, IL"
    - "Houston, TX"

budgets:
  shopping_ads: 3000
  search_ads: 5000
  pmax_ads: 4000

campaign_settings:
  conversion_rate: 0.02
  target_roas: 3.5
  min_search_volume: 100

keyword_settings:
  max_keywords_per_ad_group: 15
  include_brand_terms: true
  include_competitor_terms: true
  include_long_tail: true

seed_keywords:
  - "home gym equipment"
  - "protein powder"
  - "workout supplements"
  - "fitness tracker"
  - "resistance bands"
  - "yoga mat"
  - "dumbbells"
  - "treadmill"
  - "exercise bike"
  - "whey protein"

scraping_settings:
  max_pages_per_site: 10
  timeout: 30
  concurrent_requests: 2
  user_agent_rotation: true
  respect_robots_txt: true
  extraction_depth: 1

keyword_research_sources:
  - google_autocomplete
  - google_related_searches

llm_settings:
  model_type: "local"
  model_name: "bert-base-uncased"
  embedding_model: "sentence-transformers/all-MiniLM-L6-v2"
  clustering_threshold: 0.7
  min_cluster_size: 3

output_settings:
  format: "excel"
  include_visualizations: true
  output_directory: "./output"
  timestamp_outputs: true
  generate_report: true

advanced_settings:
  enable_competitor_gap_analysis: true
  enable_serp_feature_analysis: false
  enable_seasonal_trends: false
  enable_question_keywords: true
  enable_commercial_intent_scoring: true
"""
    
    config_path = Path('config/demo_config.yaml')
    config_path.parent.mkdir(exist_ok=True)
    
    with open(config_path, 'w') as f:
        f.write(demo_config)
    
    print(f"[OK] Demo config created at {config_path}")
    return str(config_path)

def run_simplified_demo():
    """Run a simplified demo without all dependencies"""
    print("\n=== Running Simplified SEM Planner Demo ===\n")
    
    import yaml
    import pandas as pd
    import numpy as np
    from datetime import datetime
    
    # Load config
    with open('config/demo_config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    print(f"Brand: {config['brand']['name']}")
    print(f"Total Budget: ${sum(config['budgets'].values()):,}/month")
    print(f"Target ROAS: {config['campaign_settings']['target_roas']}x\n")
    
    # Simulate keyword research
    seed_keywords = config['seed_keywords']
    
    # Generate keyword variations
    keywords_data = []
    
    for seed in seed_keywords:
        # Base keyword
        keywords_data.append({
            'keyword': seed,
            'search_volume': np.random.randint(500, 5000),
            'competition': np.random.choice(['Low', 'Medium', 'High']),
            'cpc': round(np.random.uniform(0.5, 3.0), 2),
            'intent': 'commercial'
        })
        
        # Add variations
        prefixes = ['buy', 'best', 'cheap', 'top']
        for prefix in prefixes[:2]:
            keywords_data.append({
                'keyword': f"{prefix} {seed}",
                'search_volume': np.random.randint(100, 2000),
                'competition': 'High',
                'cpc': round(np.random.uniform(1.0, 4.0), 2),
                'intent': 'transactional'
            })
        
        # Add questions
        questions = ['what is', 'how to use', 'where to buy']
        for q in questions[:1]:
            keywords_data.append({
                'keyword': f"{q} {seed}",
                'search_volume': np.random.randint(50, 1000),
                'competition': 'Low',
                'cpc': round(np.random.uniform(0.3, 1.5), 2),
                'intent': 'informational'
            })
    
    # Create DataFrame
    df = pd.DataFrame(keywords_data)
    
    print(f"Generated {len(df)} keyword variations from {len(seed_keywords)} seed keywords\n")
    
    # Calculate metrics
    df['estimated_clicks'] = (df['search_volume'] * 0.02).astype(int)
    df['estimated_conversions'] = df['estimated_clicks'] * config['campaign_settings']['conversion_rate']
    df['estimated_cost'] = df['estimated_clicks'] * df['cpc']
    df['roi_score'] = (df['estimated_conversions'] * 100) / df['estimated_cost']  # Assuming $100 AOV
    
    # Create ad groups
    ad_groups = {
        'Brand Terms': df[df['keyword'].str.contains(config['brand']['name'].lower())],
        'High Intent': df[(df['intent'] == 'transactional') & (df['competition'] == 'High')],
        'Questions': df[df['intent'] == 'informational'],
        'Commercial': df[df['intent'] == 'commercial']
    }
    
    print("Ad Groups Created:")
    for group_name, group_df in ad_groups.items():
        if not group_df.empty:
            print(f"  - {group_name}: {len(group_df)} keywords")
    
    # Create output directory
    output_dir = Path('output')
    output_dir.mkdir(exist_ok=True)
    
    # Save to Excel
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = output_dir / f"sem_demo_{timestamp}.xlsx"
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        # Summary sheet
        summary_data = {
            'Metric': ['Total Keywords', 'Total Budget', 'Avg CPC', 'Target ROAS'],
            'Value': [len(df), f"${sum(config['budgets'].values()):,}", f"${df['cpc'].mean():.2f}", config['campaign_settings']['target_roas']]
        }
        pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
        
        # Keywords sheet
        df.to_excel(writer, sheet_name='All Keywords', index=False)
        
        # Ad groups
        for group_name, group_df in ad_groups.items():
            if not group_df.empty:
                sheet_name = group_name[:31]
                group_df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    print(f"\n[OK] Report saved to: {output_file}")
    
    # Display top keywords
    print("\nTop 5 Keywords by ROI Score:")
    top_keywords = df.nlargest(5, 'roi_score')[['keyword', 'search_volume', 'cpc', 'roi_score']]
    for _, row in top_keywords.iterrows():
        print(f"  - {row['keyword']:<30} Vol: {row['search_volume']:>5} CPC: ${row['cpc']:.2f} ROI: {row['roi_score']:.1f}")
    
    return output_file

def main():
    print("SEM Campaign Planner - Test Run\n")
    print("=" * 50)
    
    # Check dependencies
    print("\nChecking dependencies...")
    missing = check_dependencies()
    
    if missing:
        print(f"\n[WARNING] Missing packages: {', '.join(missing)}")
        print("Installing basic requirements...")
        os.system(f"pip install -q {' '.join(missing)}")
    
    # Create demo config
    print("\nCreating demo configuration...")
    config_path = create_demo_config()
    
    # Run simplified demo
    try:
        output_file = run_simplified_demo()
        print("\n" + "=" * 50)
        print("[SUCCESS] Demo completed successfully!")
        print(f"Check the output file: {output_file}")
    except Exception as e:
        print(f"\n[ERROR] Error during demo: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()