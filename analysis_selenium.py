"""
Web scraper for Transfermarkt using Selenium to handle dynamic content
This script requires selenium and a webdriver (Chrome/Firefox)

Installation:
pip install selenium webdriver-manager
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import pandas as pd
import time
from selenium.webdriver.common.action_chains import ActionChains
from tqdm import tqdm


def click_accept_button(driver, indx):
    """
    Click the Accept button on the cookie consent popup
    """
    actions = ActionChains(driver)
    try:
        # 670 460
        if indx == 0:
            actions.move_by_offset(750, 360).click().perform()
            print("Clicked Accept button")  
    except Exception as e:
        print(f"Could not click Accept button: {e}")

def scrape_transfermarkt_goals_selenium(indx, driver=None):
    """
    Scrape Cristiano Ronaldo's goal data from Transfermarkt using Selenium
    """
    try:
        # Wait for page to load
        print("Waiting for page to load completely...")
        time.sleep(3)
        
        # Click Accept
        click_accept_button(driver, indx)
        
        # Try to find the table with multiple strategies
        wait = WebDriverWait(driver, 30)
    
        
        
        goals_data = []
        current_season = None
        
        # Find the main content div first
        div = driver.find_element(By.CSS_SELECTOR, "div.large-8.columns")
        
        # Now find all rows INSIDE this div
        rows = div.find_elements(By.CSS_SELECTOR, "div.box div.responsive-table table tbody tr")
        
        if len(rows) == 0:
            no_goals = div.find_elements(By.CSS_SELECTOR, "div.box div.content")[-1]

            if no_goals.text.strip() == "No goals":
                print("No goals data available for this player.")
                return None
            else:
                click_accept_button(driver, indx)
                rows = div.find_elements(By.CSS_SELECTOR, "div.box div.responsive-table table tbody tr")

        for row in rows:
            try:
                # Check if this is a season header
                if "bg_blau_20" in row.get_attribute("class") or row.find_elements(By.CSS_SELECTOR, "td[colspan]"):
                    season_text = row.text.strip()
                    if "Season" in season_text:
                        current_season = season_text.replace("Season ", "").strip()
                        continue
                
                # Get all cells
                cells = row.find_elements(By.TAG_NAME, "td")

                
                if len(cells) == 4:  # Make sure we have exactly 4 columns
                    latest_added = goals_data[-1]
                    competition = latest_added['Competition'] if latest_added else ''
                    matchday = latest_added['Matchday'] if latest_added else ''
                    venue = latest_added['Venue'] if latest_added else ''
                    team = latest_added['Team'] if latest_added else ''
                    opponent = latest_added['Opponent'] if latest_added else ''
                    score = latest_added['Score'] if latest_added else ''
                    position = latest_added['Position'] if latest_added else ''
                    minute = cells[1].text.strip() if len(cells) > 1 else ''
                    goal_situation = cells[2].text.strip() if len(cells) > 2 else ''
                    goal_type = cells[3].text.strip() if len(cells) > 3 else ''

                    if minute:  # Only add if there's a goal minute (valid goal entry)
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
                elif len(cells) >= 6:  # Regular rows with full data
                    
                    competition = cells[0].find_element(By.TAG_NAME, "img").get_attribute("title") if len(cells) > 0 else ''
                    matchday = cells[1].find_element(By.TAG_NAME, "a").text.strip() if len(cells) > 1 else ''
                    venue = cells[2].text.strip() if len(cells) > 2 else ''
                    team = cells[3].find_element(By.TAG_NAME, "a").get_attribute("title") if len(cells) > 3 else ''
                    if cells[4].find_elements(By.TAG_NAME, "a"):
                        opponent = cells[4].find_element(By.TAG_NAME, "a").get_attribute("title") if len(cells) > 4 else ''
                        score = cells[6].find_element(By.TAG_NAME, "a").find_element(By.TAG_NAME, "span").text.strip() if len(cells) > 5 else ''
                        position = cells[7].text.strip() if len(cells) > 6 else ''
                        minute = cells[8].text.strip() if len(cells) > 7 else ''
                        goal_situation = cells[9].text.strip() if len(cells) > 8 else ''
                        goal_type = cells[10].text.strip() if len(cells) > 9 else ''
                    else:
                        opponent = cells[5].find_element(By.TAG_NAME, "a").get_attribute("title") if len(cells) > 5 else ''
                        score = cells[7].find_element(By.TAG_NAME, "a").find_element(By.TAG_NAME, "span").text.strip() if len(cells) > 5 else ''
                        position = cells[8].text.strip() if len(cells) > 6 else ''
                        minute = cells[9].text.strip() if len(cells) > 7 else ''
                        goal_situation = cells[10].text.strip() if len(cells) > 8 else ''
                        goal_type = cells[11].text.strip() if len(cells) > 9 else ''
                    
                    if minute:  # Only add if there's a goal minute (valid goal entry)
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
                # Skip problematic rows
                print(f"Error processing row: {e}")
                continue
        
        if goals_data:
            df = pd.DataFrame(goals_data)
            print(f"\nSuccessfully scraped {len(df)} goals")
            return df
        else:
            print("\nNo goals data extracted")
            return None
            
    except Exception as e:
        print(f"Error during scraping: {e}")
        import traceback
        traceback.print_exc()
        
        # Save debug info
        if driver:
            try:
                driver.save_screenshot('error_screenshot.png')
                print("Error screenshot saved as: error_screenshot.png")
            except:
                pass
        return None


def apply_dataframe(row, driver=None, indx=0):
    url = f"https://www.transfermarkt.com/{'-'.join(row['player_name'].lower().split()[:-1])}/alletore/spieler/{row['player_id']}"

    try: 
        driver.get(url)

        df = scrape_transfermarkt_goals_selenium(indx, driver)
        if df is not None and not df.empty:
            df["player_id"] = row["player_id"]
            df["player_name"] = ' '.join(row["player_name"].split()[:-1])

            return df
    except Exception as e:
        print(f"Error loading page: {e}")



def main():
    # url = "https://www.transfermarkt.com/cristiano-ronaldo/alletore/spieler/8198"
    
    # print("=" * 80)
    # print("Transfermarkt Goals Scraper - Cristiano Ronaldo (Selenium Version)")
    # print("=" * 80)
    # print(f"\nTarget URL: {url}\n")
    
    # # Scrape the data
    # df = scrape_transfermarkt_goals_selenium(url)

    print("Initializing Selenium WebDriver...")
    
    # Setup Chrome options - run with visible browser for debugging
    chrome_options = Options()
    # chrome_options.add_argument('--headless')  # Disabled for debugging
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    # Add preferences to avoid detection
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(options=chrome_options)
        
    # Remove webdriver property
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    players = pd.read_csv("dataset/intended_players.csv")
    times = 1
    batch_size = 500

    all_goals_df = []

    for idx, row in tqdm(players[batch_size * (times - 1):batch_size * times].iterrows(), desc=f"Processing batch {times} - {batch_size * (times - 1)} to {batch_size * times}"):
        try:
            df = apply_dataframe(row, driver, idx)
            if df is not None and not df.empty:
                all_goals_df.append(df)
        except Exception as e:
            print(f"Error applying dataframe for player {row['player_name']} (ID: {row['player_id']}): {e}")
            continue
    
    if all_goals_df:
        final_df = pd.concat(all_goals_df, ignore_index=True)
        output_file = f'dataset/all_goals_{(times - 1) * batch_size}-{times * batch_size}.csv'
        final_df.to_csv(output_file, index=False, encoding='utf-8')
        print(f"\n✓ Batch {times} data saved to: {output_file}")


    
    # if df is not None and not df.empty:
    #     # Display basic info
    #     print("\n" + "=" * 80)
    #     print("SCRAPING SUMMARY")
    #     print("=" * 80)
    #     print(f"Total goals scraped: {len(df)}")
    #     print(f"Data shape: {df.shape}")
    #     print(f"\nColumns: {', '.join(df.columns.tolist())}")
        
    #     # Save to CSV
    #     output_file = 'ronaldo_goals_selenium.csv'
    #     df.to_csv(output_file, index=False, encoding='utf-8')
    #     print(f"\n✓ Data saved to: {output_file}")
        
    #     # Display first few rows
    #     print("\n" + "=" * 80)
    #     print("SAMPLE DATA (First 10 goals)")
    #     print("=" * 80)
    #     print(df.head(10).to_string())
        
    #     # Display some statistics
    #     print("\n" + "=" * 80)
    #     print("STATISTICS")
    #     print("=" * 80)
        
    #     if 'Season' in df.columns:
    #         season_counts = df['Season'].value_counts().sort_index()
    #         print(f"\nGoals by Season:")
    #         print(season_counts.head(15).to_string())
        
    #     if 'Competition' in df.columns:
    #         comp_counts = df['Competition'].value_counts().head(10)
    #         print(f"\nTop 10 Competitions:")
    #         print(comp_counts.to_string())
        
    #     if 'Goal_Type' in df.columns:
    #         goal_type_counts = df['Goal_Type'].value_counts().head(10)
    #         print(f"\nTop 10 Goal Types:")
    #         print(goal_type_counts.to_string())
        
    #     if 'Venue' in df.columns:
    #         venue_counts = df['Venue'].value_counts()
    #         print(f"\nGoals by Venue (Home/Away):")
    #         print(venue_counts.to_string())
        
    #     print("\n" + "=" * 80)
    #     print("SCRAPING COMPLETED SUCCESSFULLY!")
    #     print("=" * 80)
    # else:
    #     print("\n" + "=" * 80)
    #     print("SCRAPING FAILED")
    #     print("=" * 80)
    #     print("\nFailed to scrape data. Please ensure:")
    #     print("1. Selenium and webdriver-manager are installed")
    #     print("   pip install selenium webdriver-manager")
    #     print("2. Chrome browser is installed")
    #     print("3. You have internet connection")


if __name__ == "__main__":
    main()
