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
    # print(df)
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

def get_overlap_multiple_funds(fund_names, db_path='portfolio.db'):
    """Get overlapping holdings across multiple funds."""
    conn = sqlite3.connect(db_path)
    placeholders = ','.join(['?' for _ in fund_names])
    query = f'''
        SELECT h.instrument_name, h.industry, f.fund_name, h.pct_to_net_assets
        FROM holdings h
        JOIN funds f ON h.fund_id = f.fund_id
        WHERE f.fund_name IN ({placeholders})
        AND h.instrument_name IN (
            SELECT instrument_name FROM holdings h2
            JOIN funds f2 ON h2.fund_id = f2.fund_id
            WHERE f2.fund_name IN ({placeholders})
            GROUP BY instrument_name
            HAVING COUNT(DISTINCT f2.fund_id) = ?
        )
        ORDER BY h.instrument_name, f.fund_name
    '''
    df = pd.read_sql_query(query, conn, params=fund_names + fund_names + [len(fund_names)])
    conn.close()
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
        fund_input = input("\nEnter fund numbers to compare (comma-separated, max 5): ")
        fund_indices = [int(x.strip()) - 1 for x in fund_input.split(',')]
        
        if len(fund_indices) > 5:
            print("Maximum 5 funds allowed")
        elif all(0 <= idx < len(funds) for idx in fund_indices):
            selected_funds = [funds[idx] for idx in fund_indices]
            overlap = get_overlap_multiple_funds(selected_funds)
            
            print(f"\nOverlap across {len(selected_funds)} funds:")
            print(f"Total overlapping instruments: {len(overlap['instrument_name'].unique())}")
            print(overlap.head(50))
        else:
            print("Invalid fund numbers")
    except (ValueError, KeyboardInterrupt):
        print("\nExiting")
