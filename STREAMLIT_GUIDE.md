# 🚀 SEM Campaign Planner - Streamlit UI Guide

## ✅ The Web UI is Now Running!

Access the application at: **http://localhost:8501**

## 📱 Features of the Streamlit UI

### 1. **Interactive Configuration Panel** (Left Sidebar)
- **Brand Information**: Enter your brand name, website, and description
- **Competitors**: Add competitor websites (one per line)
- **Budget Allocation**: Set budgets for Search, Shopping, and PMax campaigns
- **Campaign Settings**: Configure conversion rate, target ROAS, minimum search volume
- **Seed Keywords**: Add your main product/service keywords
- **Keyword Settings**: Toggle commercial variants, questions, long-tail keywords

### 2. **Main Dashboard** (5 Tabs)

#### 📊 **Overview Tab**
- Top 10 keywords by ROI score
- Budget allocation pie chart
- Keyword distribution by intent
- Key performance metrics

#### 🔍 **All Keywords Tab**
- Complete keyword list with filters
- Search by intent, competition level
- Filter by search volume and CPC
- Color-coded ROI scores

#### 📁 **Ad Groups Tab**
- Automatically organized ad groups:
  - Brand Terms
  - High Intent - Purchase
  - Questions & Information
  - Commercial Research
  - Long Tail Keywords
  - High Competition
- Metrics for each group (avg CPC, total volume, ROI)

#### 📈 **Analytics Tab**
- ROI vs CPC scatter plot
- Search volume distribution histogram
- CPC distribution by competition level
- Performance predictions (clicks, conversions, ROAS)

#### 💾 **Export Tab**
- Download Excel report (multiple sheets)
- Download CSV (keywords only)
- Download JSON (complete data)
- Negative keywords list

## 🎯 How to Use

### Step 1: Configure Your Campaign
1. Enter your **brand name** (e.g., "Nike")
2. Add your **website URL**
3. List **competitor websites** (one per line)
4. Set your **monthly budgets**
5. Enter **seed keywords** (your main products/services)

### Step 2: Generate Campaign
Click the **🚀 Generate Campaign** button

### Step 3: Review Results
- Check the **Overview** for top performing keywords
- Browse **All Keywords** with filters
- Review **Ad Groups** for campaign structure
- Analyze **Analytics** for insights

### Step 4: Export Your Data
- Download **Excel** for complete campaign data
- Get **CSV** for keyword lists
- Export **JSON** for programmatic use

## 📊 What You Get

### Keyword Metrics
- **Search Volume**: Estimated monthly searches
- **CPC**: Cost per click estimate
- **Competition**: Low/Medium/High
- **ROI Score**: Calculated return on investment
- **Intent**: Commercial/Transactional/Informational

### Campaign Structure
- **5-8 Ad Groups**: Automatically organized
- **200+ Keywords**: From your seed keywords
- **Negative Keywords**: To exclude irrelevant traffic
- **Match Types**: Recommendations for each keyword

### Performance Predictions
- **Estimated Clicks**: Based on 2% CTR
- **Estimated Conversions**: Using your conversion rate
- **Estimated Cost**: Total monthly spend
- **Predicted ROAS**: Return on ad spend

## 🛠️ Advanced Features

### Filters & Customization
- Filter by intent type
- Set minimum search volume
- Maximum CPC limits
- Competition level selection

### Keyword Settings
- ✅ **Commercial Variants**: "buy", "best", "cheap"
- ✅ **Question Keywords**: "what is", "how to"
- ✅ **Long-tail Keywords**: More specific phrases
- ❌ **Competitor Terms**: Optional (trademark concerns)

### Export Options
- **Excel**: Complete report with multiple sheets
- **CSV**: Simple keyword list
- **JSON**: Structured data for APIs

## 🚦 Quick Start Example

1. **Brand**: "FitLife Pro"
2. **Website**: "https://fitlifepro.com"
3. **Competitors**: 
   - https://competitor1.com
   - https://competitor2.com
4. **Budgets**: 
   - Search: $15,000
   - Shopping: $10,000
   - PMax: $12,000
5. **Seed Keywords**:
   - running shoes
   - gym equipment
   - protein powder
   - yoga mats
   - fitness trackers

Click **Generate Campaign** and get 200+ optimized keywords in seconds!

## 📈 Performance Indicators

The UI shows real-time metrics:
- **Total Keywords Generated**
- **Number of Ad Groups**
- **Average CPC**
- **Total Search Volume**
- **Average ROI Score**

## 💡 Tips for Best Results

1. **Use 10-20 seed keywords** for comprehensive coverage
2. **Include competitor URLs** for gap analysis
3. **Set realistic conversion rates** (1-5%)
4. **Review ROI scores** to prioritize keywords
5. **Export to Excel** for detailed analysis

## 🔧 Troubleshooting

If the app doesn't load:
1. Check the URL: http://localhost:8501
2. Ensure port 8501 is not in use
3. Restart with: `streamlit run app.py`

## 🎉 Ready to Use!

The Streamlit UI is fully functional and ready for production use. Simply:
1. Open http://localhost:8501
2. Configure your campaign
3. Generate keywords
4. Export your results

The entire process takes less than 2 minutes!