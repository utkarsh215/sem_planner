import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import yaml
import json
from pathlib import Path
import sys
import io
import base64

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

# Page configuration
st.set_page_config(
    page_title="SEM Campaign Planner",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1e88e5;
        text-align: center;
        padding: 1rem 0;
        border-bottom: 3px solid #1e88e5;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stButton>button {
        background-color: #1e88e5;
        color: white;
        font-weight: bold;
        border-radius: 5px;
        border: none;
        padding: 0.5rem 2rem;
        font-size: 1rem;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #1565c0;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    .success-message {
        padding: 1rem;
        background-color: #4caf50;
        color: white;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #1e88e5;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'keywords_df' not in st.session_state:
    st.session_state.keywords_df = None
if 'ad_groups' not in st.session_state:
    st.session_state.ad_groups = None
if 'campaign_generated' not in st.session_state:
    st.session_state.campaign_generated = False

def generate_keywords(config):
    """Generate keywords based on configuration"""
    seed_keywords = config['seed_keywords']
    all_keywords = []
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for idx, seed in enumerate(seed_keywords):
        status_text.text(f"Processing: {seed}")
        progress_bar.progress((idx + 1) / len(seed_keywords))
        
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
        if config['keyword_settings']['include_commercial']:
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
        if config['keyword_settings']['include_questions']:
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
        if config['keyword_settings']['include_long_tail']:
            for modifier in ['for beginners', 'professional', 'on sale', 'reviews', 'near me']:
                all_keywords.append({
                    'keyword': f"{seed} {modifier}",
                    'search_volume': np.random.randint(50, 1500),
                    'competition': 'Medium',
                    'cpc': round(np.random.uniform(0.5, 3.0), 2),
                    'intent': 'commercial',
                    'source': 'long_tail'
                })
    
    progress_bar.progress(1.0)
    status_text.text("✅ Keyword generation complete!")
    
    # Create DataFrame
    df = pd.DataFrame(all_keywords)
    
    # Calculate metrics
    df['estimated_clicks'] = (df['search_volume'] * 0.02).astype(int)
    df['estimated_conversions'] = df['estimated_clicks'] * config['campaign_settings']['conversion_rate']
    df['estimated_cost'] = df['estimated_clicks'] * df['cpc']
    df['roi_score'] = (df['estimated_conversions'] * 100) / (df['estimated_cost'] + 0.01)
    
    # Filter by minimum search volume
    df = df[df['search_volume'] >= config['campaign_settings']['min_search_volume']]
    
    # Sort by ROI
    df = df.sort_values('roi_score', ascending=False)
    
    return df

def create_ad_groups(df, brand_name):
    """Create ad groups from keywords"""
    ad_groups = {
        'Brand Terms': df[df['keyword'].str.contains(brand_name.lower(), case=False)],
        'High Intent - Purchase': df[(df['intent'] == 'transactional') & (df['search_volume'] > 500)],
        'Questions & Information': df[df['intent'] == 'informational'],
        'Commercial Research': df[(df['intent'] == 'commercial') & (df['competition'] != 'High')],
        'Long Tail Keywords': df[df['source'] == 'long_tail'],
        'High Competition': df[df['competition'] == 'High']
    }
    
    # Remove empty groups
    ad_groups = {k: v for k, v in ad_groups.items() if not v.empty}
    
    return ad_groups

def get_download_link(df, filename="keywords.csv"):
    """Generate download link for dataframe"""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}" class="download-link">📥 Download {filename}</a>'
    return href

# Main UI
st.markdown('<h1 class="main-header">🚀 SEM Campaign Planner</h1>', unsafe_allow_html=True)

# Sidebar for configuration
with st.sidebar:
    st.header("📋 Campaign Configuration")
    
    with st.form("campaign_form"):
        st.subheader("🏢 Brand Information")
        brand_name = st.text_input("Brand Name", value="Nike", help="Your brand or company name")
        brand_website = st.text_input("Website URL", value="https://www.nike.com", help="Your main website")
        brand_description = st.text_area("Description", value="Athletic footwear and apparel", height=60)
        
        st.subheader("🎯 Competitors")
        competitors = st.text_area(
            "Competitor Websites (one per line)",
            value="https://www.adidas.com\nhttps://www.puma.com\nhttps://www.underarmour.com",
            height=100
        )
        
        st.subheader("💰 Budget Allocation")
        col1, col2 = st.columns(2)
        with col1:
            budget_search = st.number_input("Search Ads Budget ($)", min_value=100, value=15000, step=1000)
            budget_shopping = st.number_input("Shopping Ads Budget ($)", min_value=100, value=10000, step=1000)
        with col2:
            budget_pmax = st.number_input("PMax Ads Budget ($)", min_value=100, value=12000, step=1000)
            total_budget = budget_search + budget_shopping + budget_pmax
            st.metric("Total Monthly Budget", f"${total_budget:,}")
        
        st.subheader("🎨 Campaign Settings")
        conversion_rate = st.slider("Conversion Rate (%)", 0.5, 10.0, 2.5, 0.1) / 100
        target_roas = st.slider("Target ROAS", 1.0, 10.0, 4.5, 0.5)
        min_search_volume = st.number_input("Min Search Volume", min_value=10, value=100, step=10)
        
        st.subheader("🔍 Seed Keywords")
        seed_keywords_text = st.text_area(
            "Enter seed keywords (one per line)",
            value="""running shoes
basketball shoes
athletic wear
sports equipment
training shoes
workout clothes
tennis shoes
football cleats
gym accessories
fitness apparel""",
            height=200,
            help="These are your main product/service keywords"
        )
        
        st.subheader("⚙️ Keyword Settings")
        include_commercial = st.checkbox("Include Commercial Variants", value=True)
        include_questions = st.checkbox("Include Question Keywords", value=True)
        include_long_tail = st.checkbox("Include Long-tail Keywords", value=True)
        include_competitor_terms = st.checkbox("Include Competitor Terms", value=False)
        
        generate_button = st.form_submit_button("🚀 Generate Campaign", use_container_width=True)

# Main content area
if generate_button:
    # Prepare configuration
    config = {
        'brand': {
            'name': brand_name,
            'website': brand_website,
            'description': brand_description
        },
        'competitors': competitors.strip().split('\n'),
        'budgets': {
            'search_ads': budget_search,
            'shopping_ads': budget_shopping,
            'pmax_ads': budget_pmax
        },
        'campaign_settings': {
            'conversion_rate': conversion_rate,
            'target_roas': target_roas,
            'min_search_volume': min_search_volume
        },
        'seed_keywords': [kw.strip() for kw in seed_keywords_text.strip().split('\n') if kw.strip()],
        'keyword_settings': {
            'include_commercial': include_commercial,
            'include_questions': include_questions,
            'include_long_tail': include_long_tail,
            'include_competitor_terms': include_competitor_terms
        }
    }
    
    with st.spinner("🔄 Generating keywords and campaign structure..."):
        # Generate keywords
        st.session_state.keywords_df = generate_keywords(config)
        st.session_state.ad_groups = create_ad_groups(st.session_state.keywords_df, brand_name)
        st.session_state.campaign_generated = True
        st.session_state.config = config

# Display results if campaign is generated
if st.session_state.campaign_generated:
    # Success message
    st.markdown('<div class="success-message">✅ Campaign successfully generated!</div>', unsafe_allow_html=True)
    
    # Metrics row
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Keywords", len(st.session_state.keywords_df))
    with col2:
        st.metric("Ad Groups", len(st.session_state.ad_groups))
    with col3:
        st.metric("Avg. CPC", f"${st.session_state.keywords_df['cpc'].mean():.2f}")
    with col4:
        total_volume = st.session_state.keywords_df['search_volume'].sum()
        st.metric("Total Search Volume", f"{total_volume:,}")
    with col5:
        avg_roi = st.session_state.keywords_df['roi_score'].mean()
        st.metric("Avg. ROI Score", f"{avg_roi:.1f}")
    
    # Tabs for different views
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "🔍 All Keywords", "📁 Ad Groups", "📈 Analytics", "💾 Export"])
    
    with tab1:
        st.header("Campaign Overview")
        
        # Top keywords
        st.subheader("🏆 Top 10 Keywords by ROI")
        top_keywords = st.session_state.keywords_df.head(10)[['keyword', 'search_volume', 'cpc', 'roi_score', 'competition']]
        # Display with formatting
        formatted_df = top_keywords.copy()
        formatted_df['search_volume'] = formatted_df['search_volume'].apply(lambda x: f'{x:,.0f}')
        formatted_df['cpc'] = formatted_df['cpc'].apply(lambda x: f'${x:.2f}')
        formatted_df['roi_score'] = formatted_df['roi_score'].apply(lambda x: f'{x:.1f}')
        st.dataframe(formatted_df, use_container_width=True)
        
        # Budget allocation pie chart
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("💰 Budget Allocation")
            budget_data = pd.DataFrame({
                'Campaign Type': ['Search Ads', 'Shopping Ads', 'PMax Ads'],
                'Budget': [
                    st.session_state.config['budgets']['search_ads'],
                    st.session_state.config['budgets']['shopping_ads'],
                    st.session_state.config['budgets']['pmax_ads']
                ]
            })
            fig_budget = px.pie(budget_data, values='Budget', names='Campaign Type', 
                               color_discrete_sequence=['#1e88e5', '#43a047', '#fb8c00'])
            st.plotly_chart(fig_budget, use_container_width=True)
        
        with col2:
            st.subheader("🎯 Keyword Distribution by Intent")
            intent_data = st.session_state.keywords_df['intent'].value_counts().reset_index()
            intent_data.columns = ['Intent', 'Count']
            fig_intent = px.bar(intent_data, x='Intent', y='Count', 
                               color='Intent', color_discrete_sequence=['#e53935', '#8e24aa', '#00acc1'])
            st.plotly_chart(fig_intent, use_container_width=True)
    
    with tab2:
        st.header("All Keywords")
        
        # Filters
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            intent_filter = st.multiselect("Intent", 
                                          options=st.session_state.keywords_df['intent'].unique(),
                                          default=st.session_state.keywords_df['intent'].unique())
        with col2:
            competition_filter = st.multiselect("Competition", 
                                               options=st.session_state.keywords_df['competition'].unique(),
                                               default=st.session_state.keywords_df['competition'].unique())
        with col3:
            min_volume = st.number_input("Min Volume", value=0, step=100)
        with col4:
            max_cpc = st.number_input("Max CPC", value=float(st.session_state.keywords_df['cpc'].max()), step=0.5)
        
        # Filter dataframe
        filtered_df = st.session_state.keywords_df[
            (st.session_state.keywords_df['intent'].isin(intent_filter)) &
            (st.session_state.keywords_df['competition'].isin(competition_filter)) &
            (st.session_state.keywords_df['search_volume'] >= min_volume) &
            (st.session_state.keywords_df['cpc'] <= max_cpc)
        ]
        
        # Display filtered dataframe with formatting
        display_df = filtered_df.copy()
        for col in ['search_volume', 'estimated_clicks']:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: f'{x:,.0f}')
        if 'cpc' in display_df.columns:
            display_df['cpc'] = display_df['cpc'].apply(lambda x: f'${x:.2f}')
        if 'estimated_cost' in display_df.columns:
            display_df['estimated_cost'] = display_df['estimated_cost'].apply(lambda x: f'${x:,.2f}')
        for col in ['estimated_conversions', 'roi_score']:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: f'{x:.1f}')
        
        st.dataframe(display_df, use_container_width=True, height=600)
        
        st.info(f"Showing {len(filtered_df)} of {len(st.session_state.keywords_df)} keywords")
    
    with tab3:
        st.header("Ad Groups")
        
        for group_name, group_df in st.session_state.ad_groups.items():
            with st.expander(f"📁 {group_name} ({len(group_df)} keywords)", expanded=False):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Keywords", len(group_df))
                with col2:
                    st.metric("Avg CPC", f"${group_df['cpc'].mean():.2f}")
                with col3:
                    st.metric("Total Volume", f"{group_df['search_volume'].sum():,}")
                with col4:
                    st.metric("Avg ROI", f"{group_df['roi_score'].mean():.1f}")
                
                # Display group dataframe with formatting
                group_display = group_df[['keyword', 'search_volume', 'cpc', 'roi_score']].head(20).copy()
                group_display['search_volume'] = group_display['search_volume'].apply(lambda x: f'{x:,.0f}')
                group_display['cpc'] = group_display['cpc'].apply(lambda x: f'${x:.2f}')
                group_display['roi_score'] = group_display['roi_score'].apply(lambda x: f'{x:.1f}')
                st.dataframe(group_display, use_container_width=True)
    
    with tab4:
        st.header("Campaign Analytics")
        
        # ROI vs CPC scatter plot
        st.subheader("ROI Score vs CPC Analysis")
        fig_scatter = px.scatter(st.session_state.keywords_df, 
                                x='cpc', y='roi_score', 
                                size='search_volume', 
                                color='competition',
                                hover_data=['keyword'],
                                color_discrete_map={'Low': '#4caf50', 'Medium': '#ff9800', 'High': '#f44336'})
        fig_scatter.update_layout(height=500)
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        # Search volume distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Search Volume Distribution")
            fig_hist = px.histogram(st.session_state.keywords_df, 
                                   x='search_volume', 
                                   nbins=30,
                                   color_discrete_sequence=['#1e88e5'])
            st.plotly_chart(fig_hist, use_container_width=True)
        
        with col2:
            st.subheader("CPC Distribution")
            fig_box = px.box(st.session_state.keywords_df, 
                           y='cpc', 
                           x='competition',
                           color='competition',
                           color_discrete_map={'Low': '#4caf50', 'Medium': '#ff9800', 'High': '#f44336'})
            st.plotly_chart(fig_box, use_container_width=True)
        
        # Performance predictions
        st.subheader("📊 Performance Predictions")
        
        total_clicks = st.session_state.keywords_df['estimated_clicks'].sum()
        total_conversions = st.session_state.keywords_df['estimated_conversions'].sum()
        total_cost = st.session_state.keywords_df['estimated_cost'].sum()
        total_revenue = total_conversions * 100  # Assuming $100 AOV
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Est. Monthly Clicks", f"{total_clicks:,.0f}")
        with col2:
            st.metric("Est. Conversions", f"{total_conversions:.0f}")
        with col3:
            st.metric("Est. Cost", f"${total_cost:,.2f}")
        with col4:
            st.metric("Est. ROAS", f"{(total_revenue/total_cost):.1f}x")
    
    with tab5:
        st.header("Export Campaign Data")
        
        st.markdown('<div class="info-box">📥 Download your campaign data in various formats</div>', unsafe_allow_html=True)
        
        # Prepare Excel file in memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # Summary sheet
            summary_data = {
                'Metric': [
                    'Total Keywords',
                    'Ad Groups',
                    'Total Monthly Budget',
                    'Average CPC',
                    'Total Search Volume',
                    'Target ROAS'
                ],
                'Value': [
                    len(st.session_state.keywords_df),
                    len(st.session_state.ad_groups),
                    f"${sum(st.session_state.config['budgets'].values()):,}",
                    f"${st.session_state.keywords_df['cpc'].mean():.2f}",
                    f"{st.session_state.keywords_df['search_volume'].sum():,}",
                    f"{st.session_state.config['campaign_settings']['target_roas']}x"
                ]
            }
            pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
            
            # All keywords
            st.session_state.keywords_df.to_excel(writer, sheet_name='All Keywords', index=False)
            
            # Ad groups
            for group_name, group_df in st.session_state.ad_groups.items():
                sheet_name = group_name[:31]
                group_df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        excel_data = output.getvalue()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.download_button(
                label="📊 Download Excel Report",
                data=excel_data,
                file_name=f"sem_campaign_{brand_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        
        with col2:
            csv_data = st.session_state.keywords_df.to_csv(index=False)
            st.download_button(
                label="📄 Download Keywords (CSV)",
                data=csv_data,
                file_name=f"keywords_{brand_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col3:
            json_data = json.dumps({
                'config': st.session_state.config,
                'keywords': st.session_state.keywords_df.to_dict('records'),
                'ad_groups': {name: df.to_dict('records') for name, df in st.session_state.ad_groups.items()}
            }, default=str, indent=2)
            st.download_button(
                label="📋 Download JSON",
                data=json_data,
                file_name=f"campaign_{brand_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        st.success("✅ Your campaign data is ready for download!")
        
        # Display negative keywords
        st.subheader("🚫 Suggested Negative Keywords")
        negative_keywords = [
            'free', 'torrent', 'crack', 'download', 'pirated',
            'lawsuit', 'complaint', 'scam', 'fake', 'counterfeit',
            'used', 'second hand', 'broken', 'repair', 'fix'
        ]
        
        neg_df = pd.DataFrame({'Negative Keyword': negative_keywords})
        st.dataframe(neg_df, use_container_width=True)
        
        csv_neg = neg_df.to_csv(index=False)
        st.download_button(
            label="📝 Download Negative Keywords",
            data=csv_neg,
            file_name=f"negative_keywords_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

else:
    # Welcome screen
    st.markdown("""
    <div class="info-box">
    <h2>Welcome to the SEM Campaign Planner! 👋</h2>
    <p>This tool helps you create comprehensive Search Engine Marketing campaigns with:</p>
    <ul>
        <li>🎯 Keyword research and generation</li>
        <li>📊 ROI-based keyword prioritization</li>
        <li>📁 Automatic ad group creation</li>
        <li>💰 Budget optimization</li>
        <li>📈 Performance predictions</li>
        <li>💾 Export to Excel, CSV, and JSON</li>
    </ul>
    <p><strong>Get started by configuring your campaign in the sidebar →</strong></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Demo metrics
    st.subheader("📊 What You'll Get")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Keywords Generated", "200+", "From seed keywords")
    with col2:
        st.metric("Ad Groups", "5-8", "Auto-organized")
    with col3:
        st.metric("Time Saved", "10+ hours", "vs manual research")
    with col4:
        st.metric("Export Formats", "3", "Excel, CSV, JSON")
    
    # Feature highlights
    st.subheader("✨ Key Features")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **🔍 Smart Keyword Generation**
        - Commercial variations
        - Question-based keywords
        - Long-tail keywords
        - Competitor terms
        """)
    
    with col2:
        st.markdown("""
        **📊 Advanced Analytics**
        - ROI scoring
        - CPC estimation
        - Search volume analysis
        - Competition assessment
        """)
    
    with col3:
        st.markdown("""
        **🎯 Campaign Optimization**
        - Ad group clustering
        - Budget allocation
        - Negative keywords
        - Performance predictions
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>SEM Campaign Planner v1.0 | Built with Streamlit 🚀</p>
    <p>Generate professional Google Ads campaigns in minutes</p>
</div>
""", unsafe_allow_html=True)