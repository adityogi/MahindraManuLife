import pandas as pd
import sqlite3
from pathlib import Path

def parse_portfolio_xlsx(xlsx_path, db_path='portfolio.db'):
    """Parse mutual fund portfolio data from Excel and store in SQLite database."""
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS funds (
            fund_id INTEGER PRIMARY KEY AUTOINCREMENT,
            fund_name TEXT UNIQUE
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS holdings (
            holding_id INTEGER PRIMARY KEY AUTOINCREMENT,
            fund_id INTEGER,
            instrument_name TEXT,
            industry TEXT,
            pct_to_net_assets REAL,
            FOREIGN KEY (fund_id) REFERENCES funds(fund_id)
        )
    ''')
    
    # Read all sheets
    xl_file = pd.ExcelFile(xlsx_path)
    
    for sheet_name in xl_file.sheet_names:
        df = pd.read_excel(xlsx_path, sheet_name=sheet_name)
        # print(sheet_name)
        # Get fund name from 3rd row (index 2)
        fund_name = str(df.iloc[1,1]) if len(df) > 2 else sheet_name
        print(fund_name)
        
        skip_funds = [
            "Mahindra Manulife Low Duration Fund",
            "Mahindra Manulife Liquid Fund",
            "Mahindra Manulife Overnight Fund",
            "Mahindra Manulife Ultra Short Duration Fund",
            "Mahindra Manulife Short Duration Fund",
            "Mahindra Manulife Gilt Fund",
        ]
        if fund_name in skip_funds:
            print(f"Skipping {fund_name} as it's a non-equiity fund")
            continue
        # Insert fund
        cursor.execute('INSERT OR IGNORE INTO funds (fund_name) VALUES (?)', (fund_name,))
        cursor.execute('SELECT fund_id FROM funds WHERE fund_name = ?', (fund_name,))
        fund_id = cursor.fetchone()[0]
        
        # Find header row and normalize column names
        for idx, row in df.iterrows():
            # print(f'---------{idx}----------')
            # print(df.iloc[idx].values)
            # print('-------------------')
            if any('isin' in str(val).lower() for val in row.values if pd.notna(val)):
                df.columns = df.iloc[idx]
                df = df.iloc[idx+1:].reset_index(drop=True)
                break
        
        # Map columns (flexible matching)
        col_map = {}
        for col in df.columns:
            col_lower = str(col).lower()
            if 'instrument' in col_lower or 'name' in col_lower:
                col_map['instrument'] = col
            elif 'industry' in col_lower or 'sector' in col_lower:
                col_map['industry'] = col
            elif '%' in col_lower or 'asset' in col_lower:
                col_map['pct'] = col
        
        print(col_map)
        # Insert holdings
        for _, row in df.iterrows():
            instrument = row.get(col_map.get('instrument', ''))

            if pd.notna(row.get(col_map.get('instrument'))):
                pct_val = row.get(col_map.get('pct', 0), 0)
                try:
                    pct_float = float(pct_val) if pd.notna(pct_val) else 0
                except (ValueError, TypeError):
                    pct_float = 0
                
                if pct_float == 0 or pct_float == 100:
                    continue
                if 'total' in instrument.lower() or 'Net Receivables / (Payables)' in instrument:
                    continue

                cursor.execute('''
                    INSERT INTO holdings (fund_id, instrument_name, industry, pct_to_net_assets)
                    VALUES (?, ?, ?, ?)
                ''', (
                    fund_id,
                    str(instrument) if pd.notna(instrument) else '',
                    str(row.get(col_map.get('industry', ''), '')),
                    pct_float
                    ))

    conn.commit()
    conn.close()
    print(f"Data parsed and stored in {db_path}")

def analyze_overlap(db_path='portfolio.db'):
    """Analyze portfolio overlap across funds."""
    
    conn = sqlite3.connect(db_path)
    
    # Common instruments across funds
    overlap_query = '''
        SELECT h1.instrument_name, 
               f1.fund_name as fund1, h1.pct_to_net_assets as pct1,
               f2.fund_name as fund2, h2.pct_to_net_assets as pct2
        FROM holdings h1
        JOIN holdings h2 ON h1.instrument_name = h2.instrument_name AND h1.fund_id < h2.fund_id
        JOIN funds f1 ON h1.fund_id = f1.fund_id
        JOIN funds f2 ON h2.fund_id = f2.fund_id
        ORDER BY h1.instrument_name
    '''
    
    df_overlap = pd.read_sql_query(overlap_query, conn)
    conn.close()
    
    return df_overlap

if __name__ == '__main__':
    parse_portfolio_xlsx('MonthlyPortfolioDisclosure_Jan2026.xlsx')
    # overlap = analyze_overlap()
    # print(f"\nFound {len(overlap)} overlapping holdings")
    # if len(overlap) > 0:
    #     print(overlap.head(10))
