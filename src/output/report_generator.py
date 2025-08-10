import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
from datetime import datetime
from typing import Dict, List
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ReportGenerator:
    def __init__(self, config: dict):
        self.config = config
        self.output_dir = Path(config['output_settings']['output_directory'])
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        if config['output_settings']['timestamp_outputs']:
            self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        else:
            self.timestamp = ""
    
    def generate_full_report(self, 
                            keywords_df: pd.DataFrame,
                            ad_groups: Dict[str, pd.DataFrame],
                            themes: Dict,
                            shopping_bids: Dict,
                            pmax_bids: Dict,
                            bid_adjustments: Dict,
                            negative_keywords: List[str]) -> str:
        """Generate comprehensive SEM campaign report"""
        
        logger.info("Generating comprehensive SEM report...")
        
        # Generate file names
        base_name = f"sem_campaign_plan_{self.timestamp}" if self.timestamp else "sem_campaign_plan"
        
        # Generate different output formats
        if self.config['output_settings']['format'] == 'excel':
            output_file = self._generate_excel_report(
                keywords_df, ad_groups, themes, shopping_bids, 
                pmax_bids, bid_adjustments, negative_keywords, base_name
            )
        elif self.config['output_settings']['format'] == 'csv':
            output_file = self._generate_csv_report(
                keywords_df, ad_groups, themes, shopping_bids,
                pmax_bids, bid_adjustments, negative_keywords, base_name
            )
        else:  # JSON
            output_file = self._generate_json_report(
                keywords_df, ad_groups, themes, shopping_bids,
                pmax_bids, bid_adjustments, negative_keywords, base_name
            )
        
        # Generate visualizations if enabled
        if self.config['output_settings']['include_visualizations']:
            self._generate_visualizations(keywords_df, ad_groups, base_name)
        
        # Generate HTML summary
        summary_file = self._generate_html_summary(
            keywords_df, ad_groups, themes, shopping_bids,
            pmax_bids, bid_adjustments, negative_keywords, base_name
        )
        
        logger.info(f"Report generated successfully: {output_file}")
        return str(output_file)
    
    def _generate_excel_report(self, keywords_df, ad_groups, themes, shopping_bids, 
                              pmax_bids, bid_adjustments, negative_keywords, base_name):
        """Generate Excel report with multiple sheets"""
        
        output_file = self.output_dir / f"{base_name}.xlsx"
        
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Summary sheet
            summary_df = self._create_summary_dataframe(
                keywords_df, ad_groups, themes, shopping_bids, pmax_bids
            )
            summary_df.to_excel(writer, sheet_name='Campaign Summary', index=False)
            
            # Keywords sheet
            keywords_df.to_excel(writer, sheet_name='All Keywords', index=False)
            
            # Ad Groups sheets
            for group_name, group_df in ad_groups.items():
                sheet_name = group_name[:31]  # Excel sheet name limit
                group_df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # Shopping Bids sheet
            shopping_df = pd.DataFrame.from_dict(shopping_bids, orient='index')
            shopping_df.to_excel(writer, sheet_name='Shopping Bids')
            
            # PMax Themes sheet
            pmax_df = self._themes_to_dataframe(themes, pmax_bids)
            pmax_df.to_excel(writer, sheet_name='PMax Themes', index=False)
            
            # Bid Adjustments sheet
            adjustments_df = self._adjustments_to_dataframe(bid_adjustments)
            adjustments_df.to_excel(writer, sheet_name='Bid Adjustments', index=False)
            
            # Negative Keywords sheet
            neg_df = pd.DataFrame({'negative_keywords': negative_keywords})
            neg_df.to_excel(writer, sheet_name='Negative Keywords', index=False)
        
        return output_file
    
    def _generate_csv_report(self, keywords_df, ad_groups, themes, shopping_bids,
                           pmax_bids, bid_adjustments, negative_keywords, base_name):
        """Generate CSV reports"""
        
        # Main keywords file
        keywords_file = self.output_dir / f"{base_name}_keywords.csv"
        keywords_df.to_csv(keywords_file, index=False)
        
        # Ad groups files
        for group_name, group_df in ad_groups.items():
            group_file = self.output_dir / f"{base_name}_adgroup_{group_name.replace(' ', '_')}.csv"
            group_df.to_csv(group_file, index=False)
        
        # Shopping bids
        shopping_df = pd.DataFrame.from_dict(shopping_bids, orient='index')
        shopping_file = self.output_dir / f"{base_name}_shopping_bids.csv"
        shopping_df.to_csv(shopping_file)
        
        # Negative keywords
        neg_file = self.output_dir / f"{base_name}_negative_keywords.csv"
        pd.DataFrame({'negative_keywords': negative_keywords}).to_csv(neg_file, index=False)
        
        return keywords_file
    
    def _generate_json_report(self, keywords_df, ad_groups, themes, shopping_bids,
                            pmax_bids, bid_adjustments, negative_keywords, base_name):
        """Generate JSON report"""
        
        output_file = self.output_dir / f"{base_name}.json"
        
        report_data = {
            'generated_at': datetime.now().isoformat(),
            'config': {
                'brand': self.config['brand']['name'],
                'budgets': self.config['budgets'],
                'target_roas': self.config['campaign_settings']['target_roas'],
                'conversion_rate': self.config['campaign_settings']['conversion_rate']
            },
            'summary': {
                'total_keywords': len(keywords_df),
                'total_ad_groups': len(ad_groups),
                'total_themes': len(themes),
                'estimated_monthly_spend': sum(self.config['budgets'].values())
            },
            'keywords': keywords_df.to_dict('records'),
            'ad_groups': {name: df.to_dict('records') for name, df in ad_groups.items()},
            'themes': themes,
            'shopping_bids': shopping_bids,
            'pmax_bids': pmax_bids,
            'bid_adjustments': bid_adjustments,
            'negative_keywords': negative_keywords
        }
        
        with open(output_file, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        return output_file
    
    def _generate_visualizations(self, keywords_df, ad_groups, base_name):
        """Generate visualization charts"""
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Keyword Distribution by Intent', 
                          'Ad Groups by Size',
                          'Budget Allocation',
                          'Expected Performance'),
            specs=[[{'type': 'pie'}, {'type': 'bar'}],
                  [{'type': 'pie'}, {'type': 'bar'}]]
        )
        
        # 1. Keyword Intent Distribution
        if 'search_intent' in keywords_df.columns:
            intent_counts = keywords_df['search_intent'].value_counts()
            fig.add_trace(
                go.Pie(labels=intent_counts.index, values=intent_counts.values, name='Intent'),
                row=1, col=1
            )
        
        # 2. Ad Groups by Size
        group_sizes = {name: len(df) for name, df in ad_groups.items()}
        fig.add_trace(
            go.Bar(x=list(group_sizes.keys()), y=list(group_sizes.values()), name='Keywords'),
            row=1, col=2
        )
        
        # 3. Budget Allocation
        budgets = self.config['budgets']
        fig.add_trace(
            go.Pie(labels=list(budgets.keys()), values=list(budgets.values()), name='Budget'),
            row=2, col=1
        )
        
        # 4. Expected Performance (if ROI data available)
        if 'roi_score' in keywords_df.columns:
            top_keywords = keywords_df.nlargest(10, 'roi_score')
            fig.add_trace(
                go.Bar(x=top_keywords['keyword'].str[:20], y=top_keywords['roi_score'], name='ROI'),
                row=2, col=2
            )
        
        # Update layout
        fig.update_layout(height=800, showlegend=True, title_text="SEM Campaign Analytics")
        
        # Save figure
        viz_file = self.output_dir / f"{base_name}_visualizations.html"
        fig.write_html(str(viz_file))
        
        return viz_file
    
    def _generate_html_summary(self, keywords_df, ad_groups, themes, shopping_bids,
                              pmax_bids, bid_adjustments, negative_keywords, base_name):
        """Generate HTML summary report"""
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>SEM Campaign Plan - {self.config['brand']['name']}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                h1 {{ color: #2c3e50; }}
                h2 {{ color: #34495e; border-bottom: 2px solid #ecf0f1; padding-bottom: 10px; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #3498db; color: white; }}
                tr:nth-child(even) {{ background-color: #f2f2f2; }}
                .metric-box {{ background: #ecf0f1; padding: 15px; margin: 10px 0; border-radius: 5px; }}
                .budget-info {{ background: #e8f5e9; padding: 10px; border-left: 4px solid #4caf50; }}
            </style>
        </head>
        <body>
            <h1>SEM Campaign Plan - {self.config['brand']['name']}</h1>
            <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            
            <div class="budget-info">
                <h2>Budget Allocation</h2>
                <ul>
                    <li>Search Ads: ${self.config['budgets']['search_ads']:,}/month</li>
                    <li>Shopping Ads: ${self.config['budgets']['shopping_ads']:,}/month</li>
                    <li>Performance Max: ${self.config['budgets']['pmax_ads']:,}/month</li>
                    <li><strong>Total: ${sum(self.config['budgets'].values()):,}/month</strong></li>
                </ul>
            </div>
            
            <h2>Campaign Overview</h2>
            <div class="metric-box">
                <p><strong>Total Keywords Discovered:</strong> {len(keywords_df)}</p>
                <p><strong>Ad Groups Created:</strong> {len(ad_groups)}</p>
                <p><strong>PMax Themes:</strong> {len(themes)}</p>
                <p><strong>Target ROAS:</strong> {self.config['campaign_settings']['target_roas']}x</p>
                <p><strong>Expected Conversion Rate:</strong> {self.config['campaign_settings']['conversion_rate']*100:.1f}%</p>
            </div>
            
            <h2>Search Campaign - Ad Groups</h2>
            <table>
                <tr>
                    <th>Ad Group</th>
                    <th>Keywords</th>
                    <th>Avg. CPC</th>
                    <th>Daily Budget</th>
                </tr>
        """
        
        for group_name, group_df in ad_groups.items():
            avg_cpc = group_df['recommended_cpc'].mean() if 'recommended_cpc' in group_df.columns else 0
            daily_budget = group_df['daily_budget_allocation'].sum() if 'daily_budget_allocation' in group_df.columns else 0
            
            html_content += f"""
                <tr>
                    <td>{group_name}</td>
                    <td>{len(group_df)}</td>
                    <td>${avg_cpc:.2f}</td>
                    <td>${daily_budget:.2f}</td>
                </tr>
            """
        
        html_content += """
            </table>
            
            <h2>Performance Max Themes</h2>
            <table>
                <tr>
                    <th>Theme</th>
                    <th>Description</th>
                    <th>Daily Budget</th>
                    <th>Target CPA</th>
                </tr>
        """
        
        for theme_name, theme_data in themes.items():
            pmax_data = pmax_bids.get(theme_name, {})
            html_content += f"""
                <tr>
                    <td>{theme_data['name']}</td>
                    <td>{theme_data['description']}</td>
                    <td>${pmax_data.get('daily_budget', 0):.2f}</td>
                    <td>${pmax_data.get('target_cpa', 0):.2f}</td>
                </tr>
            """
        
        html_content += f"""
            </table>
            
            <h2>Shopping Campaign Categories</h2>
            <table>
                <tr>
                    <th>Category</th>
                    <th>Recommended CPC</th>
                    <th>Max CPC</th>
                    <th>Expected ROAS</th>
                </tr>
        """
        
        for category, data in shopping_bids.items():
            html_content += f"""
                <tr>
                    <td>{category}</td>
                    <td>${data['recommended_cpc']:.2f}</td>
                    <td>${data['max_cpc']:.2f}</td>
                    <td>{data.get('expected_roas', 0):.1f}x</td>
                </tr>
            """
        
        html_content += f"""
            </table>
            
            <h2>Negative Keywords</h2>
            <p>{len(negative_keywords)} negative keywords identified to prevent irrelevant traffic.</p>
            
            <h2>Next Steps</h2>
            <ol>
                <li>Review and refine keyword selections based on business priorities</li>
                <li>Set up campaigns in Google Ads with recommended structure</li>
                <li>Implement conversion tracking</li>
                <li>Monitor performance daily for the first week</li>
                <li>Optimize bids based on actual conversion data</li>
            </ol>
        </body>
        </html>
        """
        
        summary_file = self.output_dir / f"{base_name}_summary.html"
        with open(summary_file, 'w') as f:
            f.write(html_content)
        
        return summary_file
    
    def _create_summary_dataframe(self, keywords_df, ad_groups, themes, shopping_bids, pmax_bids):
        """Create summary dataframe for Excel"""
        
        summary_data = {
            'Metric': [
                'Total Keywords',
                'Total Ad Groups',
                'Total PMax Themes',
                'Average CPC',
                'Total Monthly Budget',
                'Expected Monthly Clicks',
                'Expected Monthly Conversions',
                'Target ROAS'
            ],
            'Value': [
                len(keywords_df),
                len(ad_groups),
                len(themes),
                f"${keywords_df['recommended_cpc'].mean():.2f}" if 'recommended_cpc' in keywords_df.columns else 'N/A',
                f"${sum(self.config['budgets'].values()):,}",
                int(sum(self.config['budgets'].values()) / (keywords_df['recommended_cpc'].mean() if 'recommended_cpc' in keywords_df.columns and keywords_df['recommended_cpc'].mean() > 0 else 1)),
                int(sum(self.config['budgets'].values()) / (keywords_df['recommended_cpc'].mean() if 'recommended_cpc' in keywords_df.columns and keywords_df['recommended_cpc'].mean() > 0 else 1) * self.config['campaign_settings']['conversion_rate']),
                self.config['campaign_settings']['target_roas']
            ]
        }
        
        return pd.DataFrame(summary_data)
    
    def _themes_to_dataframe(self, themes, pmax_bids):
        """Convert themes to dataframe"""
        
        theme_data = []
        for theme_name, theme_info in themes.items():
            pmax_info = pmax_bids.get(theme_name, {})
            theme_data.append({
                'Theme Name': theme_info['name'],
                'Description': theme_info['description'],
                'Keywords': ', '.join(theme_info['keywords'][:5]),
                'Daily Budget': pmax_info.get('daily_budget', 0),
                'Target CPA': pmax_info.get('target_cpa', 0),
                'Expected Conversions': pmax_info.get('expected_conversions', 0)
            })
        
        return pd.DataFrame(theme_data)
    
    def _adjustments_to_dataframe(self, bid_adjustments):
        """Convert bid adjustments to dataframe"""
        
        adjustment_data = []
        for category, adjustments in bid_adjustments.items():
            for name, value in adjustments.items():
                adjustment_data.append({
                    'Category': category,
                    'Target': name,
                    'Adjustment': value
                })
        
        return pd.DataFrame(adjustment_data)