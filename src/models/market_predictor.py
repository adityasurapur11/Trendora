import os
import sys
import sqlite3
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(PROJECT_ROOT)

from src.data.database_manager import get_db_connection

# Simple mapping logic for demo/prototype purposes
CATEGORY_SECTOR_MAP = {
    "Geopolitical Tension": ["Defense", "Energy", "Commodities"],
    "Supply Chain Disruption": ["Manufacturing", "Retail", "Semiconductors"],
    "Interest Rate Hike": ["Real Estate", "Financials", "Tech"],
    "Market Crash": ["All Sectors"],
    "Natural Disaster": ["Insurance", "Agriculture", "Energy"]
}

ENTITY_STOCK_MAP = {
    "Apple": "AAPL",
    "Microsoft": "MSFT",
    "Google": "GOOGL",
    "Amazon": "AMZN",
    "Tesla": "TSLA",
    "Nvidia": "NVDA",
    "OPEC": "USO",
    "Federal Reserve": "SPY"
}

def analyze_market_impact():
    conn = get_db_connection()
    # Read the data we've processed so far
    try:
        df = pd.read_sql_query('''
            SELECT id, title, sentiment_label, sentiment_score, event_category, risk_score 
            FROM articles 
            WHERE processed = 1 AND event_category IS NOT NULL
        ''', conn)
    except Exception as e:
        print(f"Error reading from database: {e}")
        return

    if df.empty:
        print("No processed articles with events found.")
        return

    print("Analyzing market impact potential...")
    
    # We will simulate the impact prediction 
    # In a full production app, this would use yfinance data and train a Regressor
    
    predicted_impacts = []
    
    for _, row in df.iterrows():
        category = row['event_category']
        impacted_sectors = CATEGORY_SECTOR_MAP.get(category, ["General Market"])
        
        # Determine directional impact
        if row['sentiment_label'] == "negative":
            direction = "Bearish (-)"
            magnitude = row['risk_score'] / 100.0 * -5.0 # Up to 5% drop
        elif row['sentiment_label'] == "positive":
            direction = "Bullish (+)"
            magnitude = (100 - row['risk_score']) / 100.0 * 5.0 # Up to 5% gain
        else:
            direction = "Neutral"
            magnitude = 0.0
            
        predicted_impacts.append({
            "article_id": row['id'],
            "sectors": ", ".join(impacted_sectors),
            "predicted_direction": direction,
            "predicted_magnitude_pct": round(magnitude, 2)
        })
        
    impact_df = pd.DataFrame(predicted_impacts)
    
    # Write to database (new table)
    impact_df.to_sql('market_predictions', conn, if_exists='replace', index=False)
    conn.close()
    
    print(f"Generated market predictions for {len(impact_df)} events.")
    print("Sample Output:")
    print(impact_df.head())

if __name__ == "__main__":
    analyze_market_impact()
