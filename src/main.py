#!/usr/bin/env python3

import asyncio
import yaml
import logging
from pathlib import Path
import sys
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

# Add src to path
sys.path.append(str(Path(__file__).parent))

from scrapers.website_scraper import WebsiteScraper
from scrapers.keyword_research import FreeKeywordResearch
from processors.keyword_processor import KeywordProcessor
from ai.llm_processor import LLMProcessor
from calculators.bid_calculator import BidCalculator
from output.report_generator import ReportGenerator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

console = Console()

class SEMPlanner:
    def __init__(self, config_path='config/config.yaml'):
        """Initialize SEM Planner with configuration"""
        self.config = self.load_config(config_path)
        self.setup_components()
        
    def load_config(self, config_path):
        """Load configuration from YAML file"""
        with open(config_path, 'r') as file:
            return yaml.safe_load(file)
    
    def setup_components(self):
        """Initialize all components"""
        self.website_scraper = WebsiteScraper(self.config)
        self.keyword_researcher = FreeKeywordResearch()
        self.keyword_processor = KeywordProcessor(self.config)
        self.llm_processor = LLMProcessor(self.config)
        self.bid_calculator = BidCalculator(self.config)
        self.report_generator = ReportGenerator(self.config)
    
    async def run(self):
        """Main execution flow"""
        
        console.print(Panel.fit(
            f"[bold cyan]SEM Campaign Planner[/bold cyan]\n"
            f"Brand: {self.config['brand']['name']}\n"
            f"Total Budget: ${sum(self.config['budgets'].values()):,}/month",
            border_style="cyan"
        ))
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            # Step 1: Scrape websites for keywords
            task1 = progress.add_task("[cyan]Scraping brand and competitor websites...", total=None)
            
            urls_to_scrape = [self.config['brand']['website']] + self.config['competitor']['websites']
            website_keywords = await self.website_scraper.scrape_multiple_sites(urls_to_scrape)
            
            progress.update(task1, completed=True)
            console.print(f"[green]✓[/green] Scraped {len(website_keywords)} websites")
            
            # Step 2: Research keywords
            task2 = progress.add_task("[cyan]Researching keywords from seed list...", total=None)
            
            # Extract seed keywords from scraped content
            seed_keywords = self.config['seed_keywords'].copy()
            
            # Add top keywords from website scraping
            for site_data in website_keywords:
                if 'keywords' in site_data:
                    top_site_keywords = [kw['keyword'] for kw in site_data['keywords'][:10]]
                    seed_keywords.extend(top_site_keywords)
            
            # Remove duplicates
            seed_keywords = list(set(seed_keywords))[:20]  # Limit to top 20 seeds
            
            research_keywords = self.keyword_researcher.research_keywords(seed_keywords)
            
            progress.update(task2, completed=True)
            console.print(f"[green]✓[/green] Researched {len(research_keywords)} keyword variations")
            
            # Step 3: Process and filter keywords
            task3 = progress.add_task("[cyan]Processing and filtering keywords...", total=None)
            
            keywords_df = self.keyword_processor.consolidate_keywords(website_keywords, research_keywords)
            keywords_df = self.keyword_processor.filter_keywords(keywords_df)
            
            progress.update(task3, completed=True)
            console.print(f"[green]✓[/green] Filtered to {len(keywords_df)} high-quality keywords")
            
            # Step 4: AI-powered keyword analysis
            task4 = progress.add_task("[cyan]Analyzing keywords with AI...", total=None)
            
            keywords_df = self.llm_processor.cluster_keywords(keywords_df)
            keywords_df = self.llm_processor.classify_intent(keywords_df)
            
            progress.update(task4, completed=True)
            console.print(f"[green]✓[/green] AI analysis complete")
            
            # Step 5: Create ad groups
            task5 = progress.add_task("[cyan]Creating ad groups...", total=None)
            
            ad_groups = self.keyword_processor.group_keywords(keywords_df)
            ad_groups = self.llm_processor.optimize_keyword_grouping(keywords_df, ad_groups)
            
            progress.update(task5, completed=True)
            console.print(f"[green]✓[/green] Created {len(ad_groups)} ad groups")
            
            # Step 6: Calculate bids
            task6 = progress.add_task("[cyan]Calculating optimal bids...", total=None)
            
            # Add bids to each ad group
            for group_name, group_df in ad_groups.items():
                ad_groups[group_name] = self.bid_calculator.calculate_optimal_bids(group_df, 'search')
                ad_groups[group_name] = self.keyword_processor.calculate_match_types(ad_groups[group_name])
            
            # Calculate shopping and PMax bids
            shopping_bids = self.bid_calculator.calculate_shopping_bids()
            themes = self.llm_processor.generate_ad_themes(ad_groups)
            pmax_bids = self.bid_calculator.calculate_pmax_bids(themes)
            bid_adjustments = self.bid_calculator.generate_bid_adjustments(keywords_df)
            
            progress.update(task6, completed=True)
            console.print(f"[green]✓[/green] Bid calculations complete")
            
            # Step 7: Generate negative keywords
            task7 = progress.add_task("[cyan]Generating negative keywords...", total=None)
            
            negative_keywords = self.keyword_processor.generate_negative_keywords(keywords_df)
            
            progress.update(task7, completed=True)
            console.print(f"[green]✓[/green] Generated {len(negative_keywords)} negative keywords")
            
            # Step 8: Generate report
            task8 = progress.add_task("[cyan]Generating final report...", total=None)
            
            report_path = self.report_generator.generate_full_report(
                keywords_df,
                ad_groups,
                themes,
                shopping_bids,
                pmax_bids,
                bid_adjustments,
                negative_keywords
            )
            
            progress.update(task8, completed=True)
        
        # Display summary
        self.display_summary(keywords_df, ad_groups, themes, report_path)
        
        return report_path
    
    def display_summary(self, keywords_df, ad_groups, themes, report_path):
        """Display execution summary"""
        
        # Create summary table
        table = Table(title="Campaign Summary", show_header=True, header_style="bold magenta")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Total Keywords", str(len(keywords_df)))
        table.add_row("Ad Groups", str(len(ad_groups)))
        table.add_row("PMax Themes", str(len(themes)))
        table.add_row("Search Budget", f"${self.config['budgets']['search_ads']:,}")
        table.add_row("Shopping Budget", f"${self.config['budgets']['shopping_ads']:,}")
        table.add_row("PMax Budget", f"${self.config['budgets']['pmax_ads']:,}")
        table.add_row("Total Monthly Budget", f"${sum(self.config['budgets'].values()):,}")
        
        if 'recommended_cpc' in keywords_df.columns:
            avg_cpc = keywords_df['recommended_cpc'].mean()
            table.add_row("Average CPC", f"${avg_cpc:.2f}")
        
        console.print(table)
        
        # Display ad groups
        console.print("\n[bold cyan]Ad Groups Created:[/bold cyan]")
        for group_name, group_df in ad_groups.items():
            console.print(f"  • {group_name}: {len(group_df)} keywords")
        
        # Display themes
        console.print("\n[bold cyan]Performance Max Themes:[/bold cyan]")
        for theme_name, theme_data in themes.items():
            console.print(f"  • {theme_data['name']}")
        
        console.print(f"\n[bold green]✓ Report generated successfully![/bold green]")
        console.print(f"📁 Output location: {report_path}")

def main():
    """Main entry point"""
    
    try:
        # Check if config exists
        config_path = Path('config/config.yaml')
        if not config_path.exists():
            console.print("[red]Error: config/config.yaml not found![/red]")
            console.print("Please copy config/config.yaml.example and fill in your details.")
            sys.exit(1)
        
        # Create and run planner
        planner = SEMPlanner(str(config_path))
        
        # Run async main function
        asyncio.run(planner.run())
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Process interrupted by user[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        logger.exception("Fatal error in main execution")
        sys.exit(1)

if __name__ == "__main__":
    main()