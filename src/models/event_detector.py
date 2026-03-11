import os
import sys
import sqlite3
import warnings

warnings.filterwarnings("ignore")
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(PROJECT_ROOT)

from src.data.database_manager import get_db_connection

try:
    from transformers import pipeline
except ImportError:
    print("Please install transformers and torch")
    sys.exit(1)

print("Loading zero-shot classifier model...")
classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")

CANDIDATE_LABELS = [
    "Geopolitical Tension", 
    "Interest Rate Hike", 
    "Supply Chain Disruption", 
    "Market Crash", 
    "Mergers and Acquisitions", 
    "Earnings Report",
    "Natural Disaster",
    "Regulatory Change",
    "General News"
]

# Baseline risk multipliers for categories
RISK_MULTIPLIERS = {
    "Geopolitical Tension": 1.5,
    "Market Crash": 2.0,
    "Supply Chain Disruption": 1.3,
    "Natural Disaster": 1.2,
    "Regulatory Change": 1.1,
    "Interest Rate Hike": 1.2
}

def add_columns_if_missing():
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE articles ADD COLUMN event_category TEXT")
        cursor.execute("ALTER TABLE articles ADD COLUMN risk_score REAL")
    except sqlite3.OperationalError:
        pass # Columns probably already exist
    conn.commit()
    conn.close()

def detect_events_and_risk():
    add_columns_if_missing()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, title, summary, sentiment_label, sentiment_score FROM articles WHERE event_category IS NULL AND processed = 1")
    articles = cursor.fetchall()
    
    if not articles:
        print("No articles pending event detection.")
        return
        
    for article in articles:
        article_id, title, summary, sentiment_label, sentiment_score = article
        text = f"{title}. {summary}"
        
        # Determine Category
        try:
            result = classifier(text[:500], CANDIDATE_LABELS)
            best_category = result["labels"][0]
            confidence = result["scores"][0]
            
            print(f"\nArticle: {title[:75]}...")
            print(f"Event Category: {best_category} (confidence: {confidence:.2f})")
            
            # Compute Risk Index Score (0 to 100 scale)
            base_risk = 0.5
            if sentiment_label == "negative":
                base_risk += sentiment_score * 0.5
            elif sentiment_label == "positive":
                base_risk -= sentiment_score * 0.3
                
            multiplier = RISK_MULTIPLIERS.get(best_category, 1.0)
            risk_score = round(max(0.1, min(1.0, base_risk * multiplier)) * 100, 2)
            print(f"Computed Risk Score: {risk_score}")
            
            cursor.execute('''
                UPDATE articles 
                SET event_category = ?, risk_score = ?
                WHERE id = ?
            ''', (best_category, risk_score, article_id))
            
        except Exception as e:
            print(f"Error classifying article {article_id}: {e}")
            
    conn.commit()
    conn.close()
    print("Event detection and risk scoring complete.")

if __name__ == "__main__":
    detect_events_and_risk()
