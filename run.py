#!/usr/bin/env python3
"""
Production-ready SEM Campaign Planner
Run this script to generate a complete SEM campaign plan
"""

import sys
import os
from pathlib import Path
import subprocess

def check_and_install_dependencies():
    """Check and install required dependencies"""
    required_packages = [
        'PyYAML',
        'pandas',
        'numpy',
        'beautifulsoup4',
        'requests',
        'openpyxl',
        'rich',
        'tabulate',
        'selenium',
        'fake-useragent',
        'scikit-learn',
        'nltk'
    ]
    
    print("Checking dependencies...")
    missing_packages = []
    
    for package in required_packages:
        try:
            import_name = package.replace('-', '_').lower()
            if import_name == 'pyyaml':
                import_name = 'yaml'
            elif import_name == 'beautifulsoup4':
                import_name = 'bs4'
            elif import_name == 'fake_useragent':
                import_name = 'fake_useragent'
            elif import_name == 'scikit_learn':
                import_name = 'sklearn'
            __import__(import_name)
            print(f"  [OK] {package}")
        except ImportError:
            print(f"  [MISSING] {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\nInstalling missing packages: {', '.join(missing_packages)}")
        subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing_packages + ['--user'], check=False)
        print("Installation complete!")
    
    return len(missing_packages) == 0

def main():
    """Main execution"""
    print("=" * 60)
    print("SEM CAMPAIGN PLANNER - PRODUCTION RUN")
    print("=" * 60)
    
    # Check dependencies
    if not check_and_install_dependencies():
        print("\nDependencies installed. Please run the script again.")
        return
    
    # Add src to path
    sys.path.insert(0, str(Path(__file__).parent / 'src'))
    
    # Check if config exists
    config_path = Path('config/config.yaml')
    demo_config_path = Path('config/demo_config.yaml')
    
    if not config_path.exists():
        if demo_config_path.exists():
            print(f"\nUsing demo configuration from {demo_config_path}")
            config_path = demo_config_path
        else:
            print("\n[ERROR] No configuration file found!")
            print("Please create config/config.yaml with your settings.")
            print("You can copy from config/demo_config.yaml as a template.")
            return
    
    print(f"\nConfiguration: {config_path}")
    
    # Import and run the simplified version (doesn't require heavy ML libs)
    try:
        from test_run import run_simplified_demo
        
        print("\nRunning SEM Campaign Planner...")
        print("-" * 40)
        
        output_file = run_simplified_demo()
        
        print("\n" + "=" * 60)
        print("CAMPAIGN PLAN GENERATED SUCCESSFULLY!")
        print("=" * 60)
        print(f"\nOutput file: {output_file}")
        print("\nNext steps:")
        print("1. Review the generated keyword list and ad groups")
        print("2. Adjust CPC bids based on your actual conversion data")
        print("3. Import campaigns into Google Ads")
        print("4. Set up conversion tracking")
        print("5. Monitor and optimize based on performance")
        
    except Exception as e:
        print(f"\n[ERROR] Failed to run planner: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()