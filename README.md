# SEM Campaign Planner

A comprehensive, AI-powered SEM (Search Engine Marketing) campaign planning tool that generates structured campaigns for Google Ads using FREE tools and open-source LLMs. No paid APIs required!

## Features

- **Website Scraping**: Automatically extracts keywords from brand and competitor websites
- **Free Keyword Research**: Uses Google Autocomplete, related searches, and other free sources
- **AI-Powered Analysis**: Local LLMs for keyword clustering, intent classification, and theme generation
- **Smart Bid Calculation**: Calculates optimal CPC bids based on budget and ROAS targets
- **Campaign Structure**: Generates complete campaign structure with:
  - Search campaign ad groups
  - Shopping campaign categories
  - Performance Max themes
- **Comprehensive Reporting**: Excel, CSV, JSON, and HTML reports with visualizations

## Installation

### Prerequisites

- Python 3.8 or higher
- Chrome browser (for Selenium web scraping)
- 4GB+ RAM recommended for local LLM models

### Setup Instructions

1. **Clone the repository**:
```bash
cd /Users/shipsy/Desktop/ai
cd sem-planner
```

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Install additional requirements**:
```bash
# Install Playwright browsers
playwright install chromium

# Download NLTK data (will auto-download on first run if needed)
python -c "import nltk; nltk.download('stopwords')"

# Download spaCy model (optional, for enhanced NLP)
python -m spacy download en_core_web_sm
```

4. **Configure the application**:
```bash
# Edit the configuration file with your details
nano config/config.yaml
```

Update these key sections in `config/config.yaml`:
- `brand.website`: Your brand's website URL
- `brand.name`: Your brand name
- `competitor.websites`: List of competitor URLs
- `locations`: Your target locations
- `budgets`: Your monthly ad budgets
- `seed_keywords`: Initial keywords for your business

## Usage

### Basic Usage

Run the planner with default configuration:

```bash
python src/main.py
```

### Configuration Options

Edit `config/config.yaml` to customize:

```yaml
brand:
  website: "https://your-website.com"
  name: "Your Brand"

competitor:
  websites:
    - "https://competitor1.com"
    - "https://competitor2.com"

budgets:
  shopping_ads: 5000  # Monthly budget in USD
  search_ads: 8000
  pmax_ads: 7000

campaign_settings:
  conversion_rate: 0.02  # 2% conversion rate
  target_roas: 4.0       # 4x return on ad spend
  min_search_volume: 500
```

### Output Files

The tool generates comprehensive reports in the `output/` directory:

1. **Excel Report** (`sem_campaign_plan_[timestamp].xlsx`):
   - Campaign Summary
   - All Keywords with metrics
   - Individual Ad Group sheets
   - Shopping Bids
   - PMax Themes
   - Bid Adjustments
   - Negative Keywords

2. **HTML Summary** (`sem_campaign_plan_[timestamp]_summary.html`):
   - Visual dashboard with all campaign details
   - Budget allocation
   - Performance projections

3. **Visualizations** (`sem_campaign_plan_[timestamp]_visualizations.html`):
   - Interactive charts for campaign analytics

## How It Works

### 1. Website Analysis
- Scrapes brand and competitor websites using Playwright
- Extracts keywords from content, meta tags, and headings
- Identifies key themes and product categories

### 2. Keyword Research (Free Methods)
- **Google Autocomplete**: Gets suggestions for seed keywords
- **Alphabet Soup Method**: Queries each letter combination
- **Related Searches**: Scrapes Google's "People also ask" and related searches
- **Question Generation**: Creates question-based keywords
- **Commercial Variants**: Generates transactional keyword variations

### 3. AI Processing (Local Models)
- **Clustering**: Groups similar keywords using sentence transformers
- **Intent Classification**: Categorizes keywords (informational, commercial, transactional)
- **Theme Generation**: Creates Performance Max campaign themes
- **Ad Copy Suggestions**: Generates headlines and descriptions

### 4. Bid Optimization
- Calculates optimal CPC based on:
  - Target ROAS
  - Conversion rate
  - Competition level
  - Search volume
  - Commercial intent

### 5. Campaign Structure
Creates structured campaigns with:
- **Search Campaigns**: Organized ad groups with match types
- **Shopping Campaigns**: Product category bidding strategies
- **Performance Max**: AI-optimized themes with audience signals

## Advanced Features

### Custom Keyword Sources
Add your own keyword sources by extending the `FreeKeywordResearch` class:

```python
def get_custom_source_keywords(self, keyword):
    # Your custom scraping logic
    return keywords
```

### LLM Customization
Configure different open-source models in the config:

```yaml
llm_settings:
  model_type: "local"
  model_name: "bert-base-uncased"
  embedding_model: "sentence-transformers/all-MiniLM-L6-v2"
```

### Budget Optimization
The tool automatically allocates budgets based on:
- Keyword performance potential
- Competition levels
- Historical conversion estimates

## Troubleshooting

### Common Issues

1. **Selenium/Chrome errors**:
   - Install Chrome browser
   - Update chromedriver: `pip install --upgrade selenium`

2. **Memory issues with LLMs**:
   - Reduce batch size in processing
   - Use smaller models
   - Process keywords in chunks

3. **Slow scraping**:
   - Reduce `max_pages_per_site` in config
   - Decrease `concurrent_requests`

4. **No keywords found**:
   - Check website URLs are accessible
   - Verify seed keywords are relevant
   - Increase scraping depth

## Best Practices

1. **Start with good seed keywords**: Use 10-20 highly relevant seed keywords
2. **Include multiple competitors**: 3-5 competitor sites provide better keyword insights
3. **Set realistic budgets**: The tool optimizes based on your actual budget constraints
4. **Review and refine**: The output is a starting point - refine based on your business knowledge
5. **Test and iterate**: Start with small budgets and scale based on performance

## Output Examples

### Ad Group Structure
```
Brand Terms (15 keywords)
├── Exact match brand keywords
├── High-intent brand combinations
└── Recommended CPC: $0.75-$1.25

High Intent - Purchase (20 keywords)
├── Transactional keywords
├── "Buy" + product terms
└── Recommended CPC: $1.50-$2.50
```

### Performance Max Themes
```
Theme: "Ready to Buy Customers"
├── Keywords: buy, purchase, shop, deal
├── Audience: Frequent online shoppers
├── Daily Budget: $150
└── Target CPA: $25
```

## License

MIT License - Free to use for commercial and non-commercial projects.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the example configuration
3. Ensure all dependencies are installed correctly

## Disclaimer

This tool provides keyword suggestions and bid recommendations based on estimates and publicly available data. Actual performance may vary. Always review and adjust recommendations based on your specific business needs and actual campaign performance data.