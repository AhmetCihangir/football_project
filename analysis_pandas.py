"""
Simple web scraper for Transfermarkt using pandas read_html
This is the simplest approach that might work for some table data
"""

import pandas as pd
import requests

def scrape_with_pandas(url):
    """
    Try to scrape using pandas read_html
    """
    print("Attempting to scrape with pandas.read_html()...")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        # Read all tables from the page
        tables = pd.read_html(url, header=0, encoding='utf-8')
        
        print(f"Found {len(tables)} tables on the page")
        
        # Look through tables to find one with goal data
        for i, table in enumerate(tables):
            print(f"\nTable {i+1} shape: {table.shape}")
            print(f"Columns: {table.columns.tolist()}")
            print(f"First few rows:\n{table.head(3)}\n")
        
        # Return the largest table (likely to be the goals table)
        if tables:
            largest_table = max(tables, key=lambda x: len(x))
            return largest_table
        else:
            return None
            
    except Exception as e:
        print(f"Error: {e}")
        return None


def main():
    url = "https://www.transfermarkt.com/cristiano-ronaldo/alletore/spieler/8198"
    
    print("=" * 80)
    print("Transfermarkt Goals Scraper - Pandas Read HTML Version")
    print("=" * 80)
    print(f"\nTarget URL: {url}\n")
    
    df = scrape_with_pandas(url)
    
    if df is not None and not df.empty:
        print("\n" + "=" * 80)
        print("SUCCESS!")
        print("=" * 80)
        
        # Save to CSV
        output_file = 'ronaldo_goals_pandas.csv'
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"\nData saved to: {output_file}")
        print(f"Total rows: {len(df)}")
        print(f"\nFirst 10 rows:")
        print(df.head(10))
    else:
        print("\n" + "=" * 80)
        print("NO DATA EXTRACTED")
        print("=" * 80)
        print("\nThis method may not work for Transfermarkt's JavaScript-heavy pages.")
        print("Try the Selenium version (analysis_selenium.py) instead.")


if __name__ == "__main__":
    main()
