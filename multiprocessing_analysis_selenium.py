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
from multiprocessing import Pool, cpu_count, Manager
from tqdm import tqdm
import pyautogui

total = 0 

def click_accept_button(driver, indx):
    """
    Click the Accept button on the cookie consent popup
    """
    actions = ActionChains(driver)
    try:
        # 670 460
        current_x, current_y = pyautogui.position()
        if current_x != 750 or current_y != 360:
            actions.move_by_offset(750, 360).click().perform()
        else:
            actions.click().perform()

        # print("Clicked Accept button")
    except Exception as e:
        # print(f"Could not click Accept button: {e}")
        pass

def scrape_transfermarkt_goals_selenium(indx, driver=None):
    """
    Scrape Cristiano Ronaldo's goal data from Transfermarkt using Selenium
    """
    try:
        # Wait for page to load
        time.sleep(3)

        click_accept_button(driver, indx)

        # Try to find the table with multiple strategies

        div = driver.find_element(By.CSS_SELECTOR, "div.large-8.columns")


        goals_data = []
        current_season = None

        # Now find all rows INSIDE this div
        rows = div.find_elements(By.CSS_SELECTOR, "div.box div.responsive-table table tbody tr")

        if len(rows) == 0:
            no_goals = div.find_elements(By.CSS_SELECTOR, "div.box div.content")[-1]

            if no_goals.text.strip() == "No goals":
                # print("No goals data available for this player.")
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
            # print(f"Successfully scraped {len(df)} goals")
            return df
        else:
            # print("No goals data extracted")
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

def get_chrome_driver():
    """Create and return a new Chrome WebDriver instance"""
    chrome_options = Options()
    # chrome_options.add_argument('--headless')  # Enable for faster processing
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    return driver

def process_player(args):
    """Process a single player - runs in separate process"""
    idx, row = args
    driver = None
    try:
        # Create a new driver for this process
        driver = get_chrome_driver()

        df = apply_dataframe(row, driver, idx)

        if df is not None and not df.empty:
            return df
        return None

    except Exception as e:
        print(f"Error processing player {row['player_name']} (ID: {row['player_id']}): {e}")
        return None
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass

# ...existing code...

def process_player_batch(player_args_batch):
    global total
    """Process a batch of players with a single driver - runs in separate process"""
    driver = None
    results = []

    try:
        # Create ONE driver for this entire batch
        driver = get_chrome_driver()

        # Process all players in this batch with the same driver
        total += 1

        for idx, row in tqdm(player_args_batch, desc=f"Processing player batch {total}", leave=False):
            try:
                df = apply_dataframe(row, driver, idx)

                if df is not None and not df.empty:
                    results.append(df)
                else:
                    results.append(None)

            except Exception as e:
                print(f"Error processing player {row['player_name']} (ID: {row['player_id']}): {e}")
                results.append(None)

        return results

    except Exception as e:
        print(f"Error in process batch: {e}")
        return [None] * len(player_args_batch)
    finally:
        # Only quit driver after ALL players in batch are done
        if driver:
            try:
                driver.quit()
            except:
                pass

def chunk_list(lst, chunk_size):
    """Split list into chunks of specified size"""
    for i in range(0, len(lst), chunk_size):
        yield lst[i:i + chunk_size]


def main():
    print("Initializing Parallel Scraping...")

    players = pd.read_csv("dataset/intended_players.csv")
    for times in range(3, 12):  # Process 4 batches of players
    # times = 4
        batch_size = 1000

        # Number of parallel processes
        num_workers = 4

        # Each worker will process this many players before closing driver
        players_per_worker = 125  # Adjust this - higher = fewer driver restarts

        print(f"Using {num_workers} parallel workers")
        print(f"Each worker processes {players_per_worker} players per driver session")

        # Get the batch to process
        batch_start = batch_size * (times - 1)
        batch_end = min(batch_size * times, len(players))
        batch_players = players[batch_start:batch_end]

        # Prepare arguments for multiprocessing
        player_args = [(idx, row) for idx, row in batch_players.iterrows()]

        # Split into chunks for each worker
        player_chunks = list(chunk_list(player_args, players_per_worker))

        print(f"Total chunks: {len(player_chunks)}")

        all_goals_df = []

        # Use multiprocessing Pool
        with Pool(processes=num_workers) as pool:
            # Process player chunks in parallel with progress bar
            chunk_results = list(tqdm(
                pool.imap(process_player_batch, player_chunks),
                total=len(player_chunks),
                desc=f"Processing batch {times} ({batch_start}-{batch_end})"
            ))

        # Flatten results from all chunks
        for chunk_result in chunk_results:
            for df in chunk_result:
                if df is not None and not df.empty:
                    all_goals_df.append(df)

        if all_goals_df:
            final_df = pd.concat(all_goals_df, ignore_index=True)
            output_file = f'dataset/all_goals_{batch_start}-{batch_end}.csv'
            final_df.to_csv(output_file, index=False, encoding='utf-8')
            print(f"\n✓ Batch {times} data saved to: {output_file}")
            print(f"✓ Total goals scraped: {len(final_df)}")
        else:
            print("\n✗ No data scraped in this batch")



if __name__ == "__main__":
    main()
