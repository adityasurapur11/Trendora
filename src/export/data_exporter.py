import os
import sys
import sqlite3
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(PROJECT_ROOT)

from src.data.database_manager import get_db_connection

EXPORT_DIR = os.path.join(PROJECT_ROOT, "data", "export")

def export_for_powerbi():
    os.makedirs(EXPORT_DIR, exist_ok=True)
    conn = get_db_connection()
    
    # 1. Geopolitical Event Tracker Data
    try:
        events_df = pd.read_sql_query('''
            SELECT id as EventID, title as Headline, source as Source, 
                   published_date as Date, event_category as Category,
                   risk_score as RiskScore
            FROM articles
            WHERE event_category IS NOT NULL
        ''', conn)
        events_df.to_csv(os.path.join(EXPORT_DIR, 'geopolitical_events.csv'), index=False)
        print("Exported geopolitical_events.csv")
    except Exception as e:
        print(f"Error exporting events: {e}")
        
    # 2. Sentiment Heatmap Data
    try:
        sentiment_df = pd.read_sql_query('''
            SELECT id as ArticleID, event_category as Category, 
                   sentiment_label as Sentiment, sentiment_score as Confidence,
                   published_date as Date
            FROM articles
            WHERE processed = 1
        ''', conn)
        sentiment_df.to_csv(os.path.join(EXPORT_DIR, 'sentiment_data.csv'), index=False)
        print("Exported sentiment_data.csv")
    except Exception as e:
        print(f"Error exporting sentiment: {e}")

    # 3. Market Prediction Data
    try:
        predictions_df = pd.read_sql_query('''
            SELECT article_id, sectors as ImpactedSectors, 
                   predicted_direction as Direction, 
                   predicted_magnitude_pct as Magnitude
            FROM market_predictions
        ''', conn)
        predictions_df.to_csv(os.path.join(EXPORT_DIR, 'market_predictions.csv'), index=False)
        print("Exported market_predictions.csv")
    except Exception as e:
        print(f"Error exporting predictions: {e}")

    conn.close()
    print("Power BI export complete. Ready for dashboard ingestion.")

if __name__ == "__main__":
    export_for_powerbi()
