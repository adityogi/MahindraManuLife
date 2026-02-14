# Mutual Fund Portfolio Parser & Analyzer

Parse mutual fund portfolio data from Excel workbooks and analyze overlap across funds.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

### 1. Parse Excel Data

```bash
python3 parse_portfolio.py
```

Reads `MonthlyPortfolioDisclosure_Jan2026.xlsx` and creates `portfolio.db` with:
- Each worksheet = one fund (e.g., "liquid fund", "elss tax saver")
- Extracts: instrument name, industry, % to net assets

### 2. Web Interface

```bash
python3 app.py
```

Open http://127.0.0.1:5000 to:
- View all funds
- Compare overlap between any 2 funds

### 3. Query & Analyze (Python)

```python
from query_portfolio import *

# List all funds
funds = get_all_funds()

# Get holdings for a fund
holdings = get_fund_holdings('MMF01')

# Compare two funds
overlap = get_overlap_between_funds('MMF01', 'MMF02')

# Find which funds hold an instrument
funds_with_instrument = get_instrument_across_funds('HDFC')

# Industry exposure
industry_breakdown = get_industry_exposure('MMF01')
```

## Database Schema

**funds**: fund_id, fund_name  
**holdings**: holding_id, fund_id, instrument_name, industry, pct_to_net_assets

## Adding New Data Sources

To add portfolios from different formats:

```python
# In parse_portfolio.py, add new function
def parse_other_format(file_path, db_path='portfolio.db'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Insert fund
    cursor.execute('INSERT OR IGNORE INTO funds (fund_name) VALUES (?)', (fund_name,))
    fund_id = cursor.lastrowid
    
    # Insert holdings
    cursor.execute('''
        INSERT INTO holdings (fund_id, instrument_name, industry, pct_to_net_assets)
        VALUES (?, ?, ?, ?)
    ''', (fund_id, instrument, industry, pct))
    
    conn.commit()
    conn.close()
```

## Current Data

- 27 funds (MMF01-MMF28)
- 15,097 overlapping holdings identified
