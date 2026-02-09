import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re

def scrape_transfermarkt_goals(url):
    """
    Scrape Cristiano Ronaldo's goal data from Transfermarkt
    """
    # Headers to avoid being blocked
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Connection': 'keep-alive',
    }
    
    try:
        print("Fetching the page...")
        # Send GET request
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        print("Parsing HTML content...")
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all tables on the page
        tables = soup.find_all('table')
        print(f"Found {len(tables)} tables on the page")
        
        # Try to find the goals table
        goals_data = []
        current_season = None
        
        # Look for the items table which usually contains player data
        table = soup.find('table', {'class': 'items'})
        
        if table:
            print("Found items table, extracting data...")
            tbody = table.find('tbody')
            
            if tbody:
                rows = tbody.find_all('tr')
                
                for row in rows:
                    # Check if this is a season header row
                    if 'bg_blau_20' in row.get('class', []) or row.find('td', {'colspan': True}):
                        season_text = row.get_text(strip=True)
                        if 'Season' in season_text:
                            current_season = season_text.replace('Season ', '').strip()
                            print(f"Processing season: {current_season}")
                            continue
                    
                    # Extract goal data from regular rows
                    cols = row.find_all('td')
                    
                    if len(cols) >= 6:  # Ensure we have enough columns
                        try:
                            # Extract data from columns
                            competition = cols[0].get_text(strip=True) if len(cols) > 0 else ''
                            matchday = cols[1].get_text(strip=True) if len(cols) > 1 else ''
                            venue = cols[2].get_text(strip=True) if len(cols) > 2 else ''  # H/A
                            
                            # Extract team and opponent information
                            team_col = cols[3] if len(cols) > 3 else None
                            opponent_col = cols[4] if len(cols) > 4 else None
                            
                            team = team_col.get_text(strip=True) if team_col else ''
                            opponent = opponent_col.get_text(strip=True) if opponent_col else ''
                            
                            # Extract score
                            score = cols[5].get_text(strip=True) if len(cols) > 5 else ''
                            
                            # Extract position
                            position = cols[6].get_text(strip=True) if len(cols) > 6 else ''
                            
                            # Extract minute
                            minute = cols[7].get_text(strip=True) if len(cols) > 7 else ''
                            
                            # Extract goal situation
                            goal_situation = cols[8].get_text(strip=True) if len(cols) > 8 else ''
                            
                            # Extract goal type
                            goal_type = cols[9].get_text(strip=True) if len(cols) > 9 else ''
                            
                            if competition or minute:  # Only add if we have meaningful data
                                goals_data.append({
                                    'Season': current_season,
                                    'Competition': competition,
                                    'Matchday': matchday,
                                    'Venue': venue,
                                    'Team': team,
                                    'Opponent': opponent,
                                    'Score': score,
                                    'Position': position,
                                    'Minute': minute,
                                    'Goal_Situation': goal_situation,
                                    'Goal_Type': goal_type
                                })
                        except Exception as e:
                            print(f"Error parsing row: {e}")
                            continue
        
        # Create DataFrame
        if goals_data:
            df = pd.DataFrame(goals_data)
            print(f"\nSuccessfully scraped {len(df)} goals")
            return df
        else:
            print("\nNo goals data found. The page structure might have changed.")
            print("Saving raw HTML for inspection...")
            
            # Save HTML for debugging
            with open('transfermarkt_page.html', 'w', encoding='utf-8') as f:
                f.write(str(soup.prettify()))
            print("HTML saved to: transfermarkt_page.html")
            
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the page: {e}")
        return None
    except Exception as e:
        print(f"Error parsing the page: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    url = "https://www.transfermarkt.com/cristiano-ronaldo/alletore/spieler/8198"
    
    print("=" * 80)
    print("Transfermarkt Goals Scraper - Cristiano Ronaldo")
    print("=" * 80)
    print(f"\nScraping data from: {url}\n")
    
    # Scrape the data
    df = scrape_transfermarkt_goals(url)
    
    if df is not None and not df.empty:
        # Display basic info
        print("\n" + "=" * 80)
        print("SCRAPING SUMMARY")
        print("=" * 80)
        print(f"Total goals scraped: {len(df)}")
        print(f"Data shape: {df.shape}")
        print(f"\nColumns: {', '.join(df.columns.tolist())}")
        
        # Save to CSV
        output_file = 'ronaldo_goals.csv'
        df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"\n✓ Data saved to: {output_file}")
        
        # Display first few rows
        print("\n" + "=" * 80)
        print("SAMPLE DATA (First 10 goals)")
        print("=" * 80)
        print(df.head(10).to_string())
        
        # Display some statistics
        print("\n" + "=" * 80)
        print("STATISTICS")
        print("=" * 80)
        
        if 'Season' in df.columns:
            season_counts = df['Season'].value_counts().sort_index()
            print(f"\nGoals by Season:")
            print(season_counts.to_string())
        
        if 'Competition' in df.columns:
            comp_counts = df['Competition'].value_counts().head(10)
            print(f"\nTop 10 Competitions:")
            print(comp_counts.to_string())
        
        if 'Goal_Type' in df.columns:
            goal_type_counts = df['Goal_Type'].value_counts().head(10)
            print(f"\nTop 10 Goal Types:")
            print(goal_type_counts.to_string())
        
        if 'Venue' in df.columns:
            venue_counts = df['Venue'].value_counts()
            print(f"\nGoals by Venue:")
            print(venue_counts.to_string())
        
        print("\n" + "=" * 80)
        print("SCRAPING COMPLETED SUCCESSFULLY!")
        print("=" * 80)
    else:
        print("\n" + "=" * 80)
        print("SCRAPING FAILED")
        print("=" * 80)
        print("\nFailed to scrape data. Please check:")
        print("1. Your internet connection")
        print("2. The URL is still valid")
        print("3. Transfermarkt hasn't changed their page structure")
        print("\nA debug HTML file may have been saved for inspection.")


if __name__ == "__main__":
    main()
