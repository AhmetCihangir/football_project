# Web Scraping Transfermarkt - Cristiano Ronaldo Goals

## 🎯 Objective
Scrape goal data for Cristiano Ronaldo from Transfermarkt: 
https://www.transfermarkt.com/cristiano-ronaldo/alletore/spieler/8198

## 📁 Files Created

| File | Purpose | Status |
|------|---------|--------|
| `analysis.py` | BeautifulSoup scraper | ❌ Blocked by website |
| `analysis_pandas.py` | Pandas read_html approach | ❌ 403 Forbidden |
| `analysis_selenium.py` | Selenium WebDriver scraper | ⚠️ Requires installation |
| `process_manual_data.py` | Process manually saved data | ✅ Ready to use |
| `SCRAPING_GUIDE.md` | Detailed scraping guide | 📖 Documentation |

## 🚀 Quick Start Options

### Option 1: Selenium (Automated - Recommended if setup is acceptable)

```bash
# Install dependencies
pip install selenium webdriver-manager

# Run the scraper
python3 analysis_selenium.py
```

**Pros**: Fully automated, handles JavaScript  
**Cons**: Requires Chrome and Selenium installation

---

### Option 2: Manual HTML Save (Easiest - Recommended for quick results)

1. **Open the page** in your browser: https://www.transfermarkt.com/cristiano-ronaldo/alletore/spieler/8198
2. **Scroll down** to load all data (if needed)
3. **Save the page**:
   - Right-click → "Save Page As..."
   - Save as `transfermarkt_saved.html`
4. **Process the saved file**:
```bash
python3 process_manual_data.py --html transfermarkt_saved.html
```

**Output**: `ronaldo_goals_processed.csv`

---

### Option 3: Browser Console Method (For tech-savvy users)

1. Open the page in browser
2. Press `F12` to open DevTools
3. Go to **Console** tab
4. Copy and paste this JavaScript:

```javascript
// Extract table data
let data = [];
let currentSeason = '';

document.querySelectorAll('table.items tbody tr').forEach(row => {
    // Check if season header
    if (row.classList.contains('bg_blau_20')) {
        currentSeason = row.innerText.replace('Season', '').trim();
        return;
    }
    
    let cells = row.querySelectorAll('td');
    if (cells.length >= 6) {
        let rowData = [currentSeason];
        cells.forEach(cell => rowData.push(cell.innerText.trim()));
        data.push(rowData.join('\t'));
    }
});

// Copy to clipboard
copy(data.join('\n'));
console.log('Data copied! Rows:', data.length);
```

5. Data is copied to clipboard
6. Paste into a text file as `transfermarkt_data.txt`
7. Run:
```bash
python3 process_manual_data.py --txt transfermarkt_data.txt
```

---

### Option 4: Use Alternative Data Sources

**Recommended alternatives that are easier to scrape:**

1. **FBref.com** - Similar football statistics, more scraping-friendly
   ```python
   # Example URL for Ronaldo on FBref
   url = "https://fbref.com/en/players/dea698d9/Cristiano-Ronaldo"
   ```

2. **StatsBomb Open Data** - Free football data
   ```bash
   pip install statsbombpy
   ```
   ```python
   from statsbombpy import sb
   # Get competitions
   competitions = sb.competitions()
   ```

3. **Kaggle Datasets** - Pre-compiled datasets
   - Search: https://www.kaggle.com/search?q=cristiano+ronaldo

4. **Your existing datasets** - You already have data in `dataset/` folder!
   ```
   dataset/player_performances/player_performances.csv
   dataset/transfer_history/transfer_history.csv
   ```

---

## 📊 Expected Output

Any successful method will create a CSV file with columns:
- Season
- Competition
- Matchday
- Venue (Home/Away)
- Team
- Opponent
- Score
- Position
- Minute
- Goal_Situation
- Goal_Type

## ⚠️ Why Scraping is Difficult

Transfermarkt has strong anti-scraping measures:
1. **403 Forbidden** errors for automated requests
2. **JavaScript-rendered** content (not in raw HTML)
3. **Rate limiting** and bot detection
4. **User-agent checking**

## 💡 Recommendations

**For immediate results**: Use **Option 2** (Manual HTML Save)  
**For repeated scraping**: Use **Option 1** (Selenium) or consider **Option 4** (Alternative sources)  
**For large-scale data**: Check if Transfermarkt offers an **official API** or **partnership program**

## 📚 Additional Resources

- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Selenium Documentation](https://selenium-python.readthedocs.io/)
- [Ethical Web Scraping Guide](https://www.scraperapi.com/blog/web-scraping-ethics/)
- [robots.txt checker](https://www.transfermarkt.com/robots.txt)

## 🆘 Need Help?

If you need help with any of these approaches or want to explore your existing datasets instead, let me know!

---

**Created**: February 2026  
**Target**: Transfermarkt - Cristiano Ronaldo Goals  
**Methods**: 4 different scraping approaches provided
