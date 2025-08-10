# 📚 SEM Campaign Planner - Complete Usage Guide

## 🎯 System Overview

This SEM Campaign Planner generates professional Google Ads campaigns using:
- **YAML configuration files** for input
- **Web-based UI** for visualization and export
- **100% free tools** (no paid APIs)

## 🚀 Quick Start

### Step 1: Configure Your Campaign (YAML)

Edit or create a YAML file in the `/config` directory:

```bash
nano config/my_campaign.yaml
```

### Step 2: Run the Web Interface

```bash
source venv/bin/activate
streamlit run streamlit_app.py
```

### Step 3: Generate Campaign

1. Open browser: **http://localhost:8501**
2. Select your YAML file from dropdown
3. Click "🚀 Generate Campaign"
4. Export results (Excel/CSV/JSON)

## 📝 YAML Configuration Structure

### Complete Example:

```yaml
# Brand Information
brand:
  name: "Nike"
  website: "https://www.nike.com"
  description: "Athletic footwear and apparel"

# Competitor Analysis
competitor:
  websites:
    - "https://www.adidas.com"
    - "https://www.puma.com"
    - "https://www.underarmour.com"

# Budget Allocation (Monthly in USD)
budgets:
  search_ads: 15000
  shopping_ads: 10000
  pmax_ads: 12000

# Campaign Settings
campaign_settings:
  conversion_rate: 0.025  # 2.5% conversion rate
  target_roas: 4.5        # Target 4.5x return
  min_search_volume: 100  # Minimum monthly searches

# Seed Keywords (Your main products/services)
seed_keywords:
  - "running shoes"
  - "basketball shoes"
  - "athletic wear"
  - "sports equipment"
  - "training shoes"
  - "workout clothes"
  - "tennis shoes"
  - "football cleats"
  - "gym accessories"
  - "fitness apparel"

# Advanced Settings
keyword_settings:
  max_keywords_per_ad_group: 25
  include_brand_terms: true
  include_competitor_terms: false
  include_long_tail: true

advanced_settings:
  enable_competitor_gap_analysis: true
  enable_question_keywords: true
  enable_commercial_intent_scoring: true
```

## 🎨 Using the Streamlit Interface

### Features:

1. **YAML File Selection**
   - Dropdown shows all config files
   - Preview button to view configuration
   - Real-time validation

2. **Campaign Generation**
   - Processes seed keywords
   - Creates variations (commercial, questions, long-tail)
   - Calculates ROI scores
   - Groups into ad campaigns

3. **5 Interactive Tabs**
   - **📊 Overview**: Summary metrics and top keywords
   - **🔍 Keywords**: Full keyword list with filters
   - **📁 Ad Groups**: Organized campaign structure
   - **📈 Analytics**: ROI analysis and predictions
   - **💾 Export**: Download in multiple formats

## 📊 Output Deliverables

### 1. Keyword List
- 200+ keywords from seed inputs
- Search volume estimates
- CPC recommendations
- Competition levels
- ROI scores

### 2. Ad Groups
- Brand Terms
- High Intent Purchase
- Questions & Information
- Commercial Research
- Long Tail Keywords
- High Competition

### 3. Metrics & Analytics
- Estimated monthly clicks
- Conversion predictions
- Budget allocation
- ROAS projections

### 4. Export Formats
- **Excel**: Complete multi-sheet workbook
- **CSV**: Simple keyword list
- **JSON**: Structured data for APIs

## 🔧 Command Line Usage

### Option 1: Streamlit UI (Recommended)
```bash
# With YAML configuration
source venv/bin/activate
streamlit run streamlit_app.py
```

### Option 2: Direct Python Script
```bash
# Run with specific config
python run_campaign.py --config config/my_campaign.yaml
```

### Option 3: Full Pipeline (Advanced)
```bash
# Using the main orchestrator
python src/main.py
```

## 📁 File Structure

```
sem-planner/
├── config/
│   ├── config.yaml           # Default configuration
│   ├── my_campaign.yaml      # Your custom config
│   └── demo_config.yaml      # Example configuration
├── output/
│   └── *.xlsx                # Generated reports
├── streamlit_app.py          # Web UI (YAML-based)
├── run_campaign.py           # CLI runner
└── src/                      # Core modules
```

## ⚙️ Configuration Parameters

### Essential Settings:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `brand.name` | Your brand name | "Nike" |
| `brand.website` | Main website URL | "https://nike.com" |
| `budgets.search_ads` | Monthly search budget | 15000 |
| `budgets.shopping_ads` | Monthly shopping budget | 10000 |
| `budgets.pmax_ads` | Monthly PMax budget | 12000 |
| `conversion_rate` | Expected conversion rate | 0.025 (2.5%) |
| `target_roas` | Target return on ad spend | 4.5 |
| `seed_keywords` | List of main keywords | ["shoes", "apparel"] |

### Optional Settings:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `min_search_volume` | Filter low-volume keywords | 100 |
| `max_keywords_per_ad_group` | Limit per group | 25 |
| `include_long_tail` | Generate long-tail variants | true |
| `enable_question_keywords` | Create question keywords | true |

## 📈 Workflow Example

### 1. Create Your Config
```yaml
# config/fitness_brand.yaml
brand:
  name: "FitLife Pro"
  website: "https://fitlifepro.com"

budgets:
  search_ads: 8000
  shopping_ads: 5000
  pmax_ads: 7000

seed_keywords:
  - "home gym equipment"
  - "resistance bands"
  - "yoga mats"
  - "dumbbells"
  - "protein powder"
```

### 2. Generate Campaign
```bash
# Start UI
streamlit run streamlit_app.py

# Or use CLI
python run_campaign.py --config config/fitness_brand.yaml
```

### 3. Review Results
- Open http://localhost:8501
- Select `fitness_brand.yaml`
- Click Generate Campaign
- Review 5 tabs of data
- Export Excel report

### 4. Import to Google Ads
- Use Excel file for bulk upload
- Copy ad groups structure
- Apply negative keywords
- Set bid adjustments

## 🚨 Troubleshooting

### Issue: "No config files found"
**Solution**: Create a `.yaml` file in `/config` directory

### Issue: "Port 8501 in use"
**Solution**: Kill existing process
```bash
pkill -f streamlit
```

### Issue: "Module not found"
**Solution**: Activate virtual environment
```bash
source venv/bin/activate
pip install -r requirements.txt
```

## ✅ Best Practices

1. **Seed Keywords**: Use 10-20 specific product/service keywords
2. **Budgets**: Set realistic monthly budgets for each campaign type
3. **Conversion Rate**: Use your historical data (1-5% typical)
4. **Target ROAS**: Aim for 3-5x for most industries
5. **Review Output**: Always review generated keywords before importing

## 🎯 Ready to Generate Campaigns!

1. Edit YAML configuration with your data
2. Run `streamlit run streamlit_app.py`
3. Select your config file
4. Generate campaign
5. Export and import to Google Ads

The system is fully operational and ready to generate professional SEM campaigns from your YAML configurations!