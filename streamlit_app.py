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
import os
import tempfile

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
    }
    .stButton>button {
        background-color: #1e88e5;
        color: white;
        font-weight: bold;
        border-radius: 5px;
        border: none;
        padding: 0.5rem 2rem;
        font-size: 1rem;
    }
    .stButton>button:hover {
        background-color: #1565c0;
    }
    .success-message {
        padding: 1rem;
        background-color: #4caf50;
        color: white;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .config-box {
        background-color: #e3f2fd;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #1e88e5;
        margin: 1rem 0;
    }
    .file-info {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 5px;
        font-family: monospace;
        font-size: 0.9rem;
    }
    .validation-success {
        background-color: #c8e6c9;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #4caf50;
        margin: 1rem 0;
    }
    .validation-error {
        background-color: #ffcdd2;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #f44336;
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
if 'config' not in st.session_state:
    st.session_state.config = None
if 'config_source' not in st.session_state:
    st.session_state.config_source = None

def validate_yaml_config(config):
    """Validate YAML configuration structure"""
    errors = []
    warnings = []
    
    # Required fields
    required_fields = {
        'brand': ['name'],
        'budgets': ['search_ads', 'shopping_ads', 'pmax_ads'],
        'campaign_settings': ['conversion_rate', 'target_roas'],
        'seed_keywords': None  # Just needs to exist
    }
    
    # Check required fields
    for key, subkeys in required_fields.items():
        if key not in config:
            errors.append(f"Missing required field: '{key}'")
        elif subkeys:
            for subkey in subkeys:
                if subkey not in config[key]:
                    errors.append(f"Missing required field: '{key}.{subkey}'")
    
    # Validate data types and values
    if 'budgets' in config:
        for budget_type, value in config['budgets'].items():
            if not isinstance(value, (int, float)) or value < 0:
                errors.append(f"Invalid budget value for '{budget_type}': must be a positive number")
    
    if 'campaign_settings' in config:
        if 'conversion_rate' in config['campaign_settings']:
            cr = config['campaign_settings']['conversion_rate']
            if not isinstance(cr, (int, float)) or cr < 0 or cr > 1:
                errors.append("Conversion rate must be between 0 and 1")
        
        if 'target_roas' in config['campaign_settings']:
            roas = config['campaign_settings']['target_roas']
            if not isinstance(roas, (int, float)) or roas <= 0:
                errors.append("Target ROAS must be a positive number")
    
    if 'seed_keywords' in config:
        if not isinstance(config['seed_keywords'], list):
            errors.append("Seed keywords must be a list")
        elif len(config['seed_keywords']) == 0:
            errors.append("At least one seed keyword is required")
        elif len(config['seed_keywords']) < 5:
            warnings.append("Recommendation: Use at least 5 seed keywords for better results")
    
    # Optional but recommended fields
    if 'brand' in config and 'website' not in config['brand']:
        warnings.append("Consider adding 'brand.website' for better context")
    
    if 'competitor' not in config:
        warnings.append("Consider adding competitor websites for competitive analysis")
    
    return errors, warnings

def load_yaml_config(file_content):
    """Load and parse YAML configuration from file content"""
    try:
        config = yaml.safe_load(file_content)
        if config is None:
            return None, "Empty YAML file"
        return config, None
    except yaml.YAMLError as e:
        return None, f"YAML parsing error: {str(e)}"
    except Exception as e:
        return None, f"Error loading configuration: {str(e)}"

def generate_keywords(config):
    """Generate keywords based on configuration"""
    seed_keywords = config.get('seed_keywords', [])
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
        if config.get('keyword_settings', {}).get('include_commercial_intent_scoring', True):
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
        if config.get('advanced_settings', {}).get('enable_question_keywords', True):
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
        if config.get('keyword_settings', {}).get('include_long_tail', True):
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
    conversion_rate = config.get('campaign_settings', {}).get('conversion_rate', 0.02)
    df['estimated_clicks'] = (df['search_volume'] * 0.02).astype(int)
    df['estimated_conversions'] = df['estimated_clicks'] * conversion_rate
    df['estimated_cost'] = df['estimated_clicks'] * df['cpc']
    df['roi_score'] = (df['estimated_conversions'] * 100) / (df['estimated_cost'] + 0.01)
    
    # Filter by minimum search volume
    min_volume = config.get('campaign_settings', {}).get('min_search_volume', 100)
    df = df[df['search_volume'] >= min_volume]
    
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

# Main UI
st.markdown('<h1 class="main-header">🚀 SEM Campaign Planner</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Generate professional Google Ads campaigns from YAML configuration</p>', unsafe_allow_html=True)

# Sidebar for configuration
with st.sidebar:
    st.header("📋 Configuration")
    
    # Configuration source selection
    config_source = st.radio(
        "Choose configuration source:",
        ["📁 Upload YAML File", "📂 Select from Directory"],
        help="Upload your own YAML file or select from existing configurations"
    )
    
    config = None
    config_name = None
    
    if config_source == "📁 Upload YAML File":
        st.subheader("Upload Configuration File")
        
        uploaded_file = st.file_uploader(
            "Choose a YAML file",
            type=['yaml', 'yml'],
            help="Upload your campaign configuration in YAML format"
        )
        
        if uploaded_file is not None:
            # Read and validate file
            file_content = uploaded_file.read().decode('utf-8')
            config, error = load_yaml_config(file_content)
            config_name = uploaded_file.name
            
            if config:
                # Validate configuration
                errors, warnings = validate_yaml_config(config)
                
                if errors:
                    st.error("❌ Configuration Validation Failed")
                    for error in errors:
                        st.error(f"• {error}")
                else:
                    st.success(f"✅ Valid configuration: {uploaded_file.name}")
                    
                    # Show warnings if any
                    if warnings:
                        with st.expander("⚠️ Recommendations", expanded=False):
                            for warning in warnings:
                                st.warning(f"• {warning}")
                    
                    # Display configuration preview
                    with st.expander("📄 Configuration Preview", expanded=False):
                        st.code(yaml.dump(config, default_flow_style=False), language='yaml')
                    
                    # Display configuration summary
                    st.markdown("---")
                    st.subheader("Configuration Summary")
                    st.metric("Brand", config.get('brand', {}).get('name', 'N/A'))
                    
                    budgets = config.get('budgets', {})
                    total_budget = sum(budgets.values())
                    st.metric("Total Budget", f"${total_budget:,}/month")
                    st.metric("Seed Keywords", len(config.get('seed_keywords', [])))
                    st.metric("Target ROAS", f"{config.get('campaign_settings', {}).get('target_roas', 0)}x")
            else:
                st.error(f"❌ Error loading file: {error}")
    
    else:  # Select from Directory
        st.subheader("Select from Directory")
        
        # List available YAML files
        config_dir = Path('config')
        yaml_files = list(config_dir.glob('*.yaml')) + list(config_dir.glob('*.yml'))
        yaml_files = [f for f in yaml_files if f.exists()]
        
        if yaml_files:
            file_options = {f.name: str(f) for f in yaml_files}
            selected_file = st.selectbox(
                "Choose a config file:",
                options=list(file_options.keys()),
                help="Select from existing configuration files"
            )
            
            config_path = file_options[selected_file]
            
            # Load the selected file
            with open(config_path, 'r') as file:
                file_content = file.read()
                config, error = load_yaml_config(file_content)
                config_name = selected_file
            
            if config:
                # Validate configuration
                errors, warnings = validate_yaml_config(config)
                
                if errors:
                    st.error("❌ Configuration Issues")
                    for error in errors:
                        st.error(f"• {error}")
                    config = None  # Don't allow generation
                else:
                    st.success(f"✅ Valid configuration: {selected_file}")
                    
                    if warnings:
                        with st.expander("⚠️ Recommendations"):
                            for warning in warnings:
                                st.warning(f"• {warning}")
                    
                    # Configuration preview
                    if st.button("👁️ View Configuration"):
                        with st.expander("Configuration Content", expanded=True):
                            st.code(file_content, language='yaml')
        else:
            st.error("No YAML files found in /config directory")
            st.info("Upload a file using the option above")
    
    # Generate button
    st.markdown("---")
    if config:
        if st.button("🚀 Generate Campaign", type="primary", use_container_width=True):
            st.session_state.config = config
            st.session_state.config_source = config_name
            with st.spinner("🔄 Generating keywords and campaign structure..."):
                # Generate keywords
                st.session_state.keywords_df = generate_keywords(config)
                brand_name = config.get('brand', {}).get('name', 'Brand')
                st.session_state.ad_groups = create_ad_groups(st.session_state.keywords_df, brand_name)
                st.session_state.campaign_generated = True

# Main content area
if st.session_state.campaign_generated and st.session_state.config:
    config = st.session_state.config
    
    # Configuration summary
    st.markdown('<div class="config-box">', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"**📁 Source:** {st.session_state.config_source}")
    with col2:
        st.markdown(f"**🏢 Brand:** {config.get('brand', {}).get('name', 'N/A')}")
    with col3:
        st.markdown(f"**💰 Budget:** ${sum(config.get('budgets', {}).values()):,}/month")
    with col4:
        st.markdown(f"**🎯 ROAS Target:** {config.get('campaign_settings', {}).get('target_roas', 0)}x")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Success message
    st.success("✅ Campaign successfully generated from YAML configuration!")
    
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
        st.metric("Total Volume", f"{total_volume:,}")
    with col5:
        avg_roi = st.session_state.keywords_df['roi_score'].mean()
        st.metric("Avg. ROI", f"{avg_roi:.1f}")
    
    # Tabs for different views
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "🔍 Keywords", "📁 Ad Groups", "📈 Analytics", "💾 Export"])
    
    with tab1:
        st.header("Campaign Overview")
        
        # Top keywords
        st.subheader("🏆 Top 10 Keywords by ROI")
        top_keywords = st.session_state.keywords_df.head(10)[['keyword', 'search_volume', 'cpc', 'roi_score', 'competition']]
        st.dataframe(top_keywords, use_container_width=True)
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("💰 Budget Allocation")
            budgets = config.get('budgets', {})
            budget_data = pd.DataFrame({
                'Campaign': list(budgets.keys()),
                'Budget': list(budgets.values())
            })
            fig_budget = px.pie(budget_data, values='Budget', names='Campaign', 
                               color_discrete_sequence=['#1e88e5', '#43a047', '#fb8c00'])
            st.plotly_chart(fig_budget, use_container_width=True)
        
        with col2:
            st.subheader("🎯 Intent Distribution")
            intent_data = st.session_state.keywords_df['intent'].value_counts().reset_index()
            intent_data.columns = ['Intent', 'Count']
            fig_intent = px.bar(intent_data, x='Intent', y='Count', 
                               color='Intent', color_discrete_sequence=['#e53935', '#8e24aa', '#00acc1'])
            st.plotly_chart(fig_intent, use_container_width=True)
    
    with tab2:
        st.header("All Keywords")
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            intent_filter = st.multiselect("Intent", 
                                          options=st.session_state.keywords_df['intent'].unique(),
                                          default=st.session_state.keywords_df['intent'].unique())
        with col2:
            competition_filter = st.multiselect("Competition", 
                                               options=st.session_state.keywords_df['competition'].unique(),
                                               default=st.session_state.keywords_df['competition'].unique())
        with col3:
            min_roi = st.slider("Min ROI Score", 0.0, float(st.session_state.keywords_df['roi_score'].max()), 0.0)
        
        # Filter dataframe
        filtered_df = st.session_state.keywords_df[
            (st.session_state.keywords_df['intent'].isin(intent_filter)) &
            (st.session_state.keywords_df['competition'].isin(competition_filter)) &
            (st.session_state.keywords_df['roi_score'] >= min_roi)
        ]
        
        st.dataframe(filtered_df, use_container_width=True, height=600)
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
                
                st.dataframe(group_df[['keyword', 'search_volume', 'cpc', 'roi_score']].head(20), 
                           use_container_width=True)
    
    with tab4:
        st.header("Campaign Analytics")
        
        # ROI vs CPC scatter
        st.subheader("ROI vs CPC Analysis")
        fig_scatter = px.scatter(st.session_state.keywords_df, 
                                x='cpc', y='roi_score', 
                                size='search_volume', 
                                color='competition',
                                hover_data=['keyword'],
                                title="Keyword Performance Matrix")
        st.plotly_chart(fig_scatter, use_container_width=True)
        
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
            st.metric("Est. ROAS", f"{(total_revenue/total_cost if total_cost > 0 else 0):.1f}x")
    
    with tab5:
        st.header("Export Campaign Data")
        
        # Prepare Excel file
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # Summary
            summary_data = {
                'Metric': ['Config Source', 'Brand', 'Total Keywords', 'Ad Groups', 'Total Budget', 'Target ROAS'],
                'Value': [
                    st.session_state.config_source,
                    config.get('brand', {}).get('name', 'N/A'),
                    len(st.session_state.keywords_df),
                    len(st.session_state.ad_groups),
                    f"${sum(config.get('budgets', {}).values()):,}",
                    f"{config.get('campaign_settings', {}).get('target_roas', 0)}x"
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
                file_name=f"sem_campaign_{config.get('brand', {}).get('name', 'campaign')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        
        with col2:
            csv_data = st.session_state.keywords_df.to_csv(index=False)
            st.download_button(
                label="📄 Download CSV",
                data=csv_data,
                file_name=f"keywords_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col3:
            json_data = json.dumps({
                'config_source': st.session_state.config_source,
                'keywords': st.session_state.keywords_df.to_dict('records'),
                'ad_groups': {name: df.to_dict('records') for name, df in st.session_state.ad_groups.items()}
            }, default=str, indent=2)
            st.download_button(
                label="📋 Download JSON",
                data=json_data,
                file_name=f"campaign_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

else:
    # Welcome screen
    st.markdown("""
    <div class="config-box">
    <h2>📁 YAML Configuration Based SEM Planner</h2>
    <p>Generate comprehensive SEM campaigns from YAML configuration files.</p>
    
    <h3>How to use:</h3>
    <ol>
        <li><strong>Option 1:</strong> Upload your YAML file using the sidebar</li>
        <li><strong>Option 2:</strong> Select from existing files in /config directory</li>
        <li>The system will validate your configuration</li>
        <li>Click "Generate Campaign" to create keywords and ad groups</li>
        <li>Export results in Excel, CSV, or JSON format</li>
    </ol>
    </div>
    """, unsafe_allow_html=True)
    
    # Sample configuration
    st.subheader("📝 Sample YAML Configuration")
    sample_config = """brand:
  name: "Your Brand Name"
  website: "https://yourbrand.com"
  description: "Brief description of your business"

budgets:
  search_ads: 15000    # Monthly budget in USD
  shopping_ads: 10000
  pmax_ads: 12000

campaign_settings:
  conversion_rate: 0.025  # 2.5% conversion rate
  target_roas: 4.5        # Target 4.5x return
  min_search_volume: 100  # Minimum monthly searches

seed_keywords:
  - "product keyword 1"
  - "service keyword 2"
  - "category keyword 3"
  - "solution keyword 4"
  - "feature keyword 5"

# Optional settings
keyword_settings:
  include_long_tail: true
  include_brand_terms: true
  include_competitor_terms: false

advanced_settings:
  enable_question_keywords: true
  enable_commercial_intent_scoring: true"""
    
    st.code(sample_config, language='yaml')
    
    # Validation info
    st.subheader("✅ Configuration Validation")
    st.markdown("""
    The system automatically validates your YAML configuration for:
    - **Required fields**: brand name, budgets, conversion rate, ROAS, seed keywords
    - **Data types**: Ensures numbers are valid, rates are between 0-1
    - **Minimum requirements**: At least 1 seed keyword
    - **Recommendations**: Suggests improvements for better results
    """)
    
    # Download sample config
    st.subheader("📥 Download Sample Configuration")
    st.download_button(
        label="Download sample_config.yaml",
        data=sample_config,
        file_name="sample_config.yaml",
        mime="text/yaml"
    )

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>SEM Campaign Planner - YAML Configuration Mode</p>
    <p>Upload your config → Generate keywords → Export to Google Ads</p>
</div>
""", unsafe_allow_html=True)