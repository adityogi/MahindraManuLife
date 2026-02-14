import sqlite3
import pandas as pd

def get_fund_holdings(fund_name, db_path='portfolio.db'):
    """Get all holdings for a specific fund."""
    conn = sqlite3.connect(db_path)
    query = '''
        SELECT h.instrument_name, h.industry, h.pct_to_net_assets
        FROM holdings h
        JOIN funds f ON h.fund_id = f.fund_id
        WHERE f.fund_name = ?
        ORDER BY h.pct_to_net_assets DESC
    '''
    df = pd.read_sql_query(query, conn, params=(fund_name,))
    conn.close()
    print(f"\nHoldings for {fund_name}:")
    print(df)
    return df

def get_overlap_between_funds(fund1, fund2, db_path='portfolio.db'):
    """Get overlapping holdings between two specific funds."""
    conn = sqlite3.connect(db_path)
    query = '''
        SELECT h1.instrument_name, h1.industry,
               h1.pct_to_net_assets as pct_fund1,
               h2.pct_to_net_assets as pct_fund2
        FROM holdings h1
        JOIN holdings h2 ON h1.instrument_name = h2.instrument_name
        JOIN funds f1 ON h1.fund_id = f1.fund_id
        JOIN funds f2 ON h2.fund_id = f2.fund_id
        WHERE f1.fund_name = ? AND f2.fund_name = ?
        ORDER BY (h1.pct_to_net_assets + h2.pct_to_net_assets) DESC
    '''
    df = pd.read_sql_query(query, conn, params=(fund1, fund2))
    conn.close()
    # print(df)
    return df

def get_all_funds(db_path='portfolio.db'):
    """List all funds in the database."""
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query('SELECT fund_name FROM funds', conn)
    conn.close()
    return df['fund_name'].tolist()

def get_instrument_across_funds(instrument_name, db_path='portfolio.db'):
    """Find which funds hold a specific instrument."""
    conn = sqlite3.connect(db_path)
    query = '''
        SELECT f.fund_name, h.pct_to_net_assets, h.industry
        FROM holdings h
        JOIN funds f ON h.fund_id = f.fund_id
        WHERE h.instrument_name LIKE ?
        ORDER BY h.pct_to_net_assets DESC
    '''
    df = pd.read_sql_query(query, conn, params=(f'%{instrument_name}%',))
    conn.close()
    return df

def get_industry_exposure(fund_name, db_path='portfolio.db'):
    """Get industry-wise exposure for a fund."""
    conn = sqlite3.connect(db_path)
    query = '''
        SELECT h.industry, SUM(h.pct_to_net_assets) as total_pct
        FROM holdings h
        JOIN funds f ON h.fund_id = f.fund_id
        WHERE f.fund_name = ?
        GROUP BY h.industry
        ORDER BY total_pct DESC
    '''
    df = pd.read_sql_query(query, conn, params=(fund_name,))
    conn.close()
    return df

if __name__ == '__main__':
    funds = get_all_funds()
    
    print("Available funds:")
    for i, fund in enumerate(funds, 1):
        print(f"{i}. {fund}")
    
    try:
        fund1_idx = int(input("\nEnter first fund number: ")) - 1
        fund2_idx = int(input("Enter second fund number: ")) - 1
        
        if 0 <= fund1_idx < len(funds) and 0 <= fund2_idx < len(funds):
            get_fund_holdings(funds[fund1_idx])
            get_fund_holdings(funds[fund2_idx])
            overlap = get_overlap_between_funds(funds[fund1_idx], funds[fund2_idx])
            print(f"\nOverlap between {funds[fund1_idx]} and {funds[fund2_idx]}:")
            print(f"Total overlapping instruments: {len(overlap)}")
            print(overlap.head(25))
        else:
            print("Invalid fund numbers")
    except (ValueError, KeyboardInterrupt):
        print("\nExiting")
