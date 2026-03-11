import os
import sys
import sqlite3
import warnings

# Suppress some noisy warnings from transformers
warnings.filterwarnings("ignore")

# Add the project root to the path so we can import from src
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(PROJECT_ROOT)

from src.data.database_manager import get_db_connection

try:
    import spacy
    from transformers import pipeline
except ImportError:
    print("Please install spacy, transformers, and torch")
    sys.exit(1)

print("Loading NLP models. This might take a moment on first run...")
nlp = spacy.load("en_core_web_sm")
sentiment_analyzer = pipeline("sentiment-analysis", model="ProsusAI/finbert")

def process_unprocessed_articles():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get unprocessed articles
    cursor.execute("SELECT id, title, summary FROM articles WHERE processed = 0")
    articles = cursor.fetchall()
    
    if not articles:
        print("No new articles to process.")
        return
        
    print(f"Found {len(articles)} unprocessed articles. Processing...")
        
    for article in articles:
        article_id, title, summary = article
        
        # Combine title and summary for context
        text_to_process = f"{title}. {summary}"
        
        try:
            # 1. Sentiment Analysis
            # Truncate to roughly 500 characters to ensure we don't exceed model token limits for now
            sentiment_result = sentiment_analyzer(text_to_process[:500])[0]
            sentiment_label = sentiment_result['label']
            sentiment_score = sentiment_result['score']
            
            # 2. Entity Extraction
            doc = nlp(text_to_process)
            entities = [(ent.text, ent.label_) for ent in doc.ents if ent.label_ in ['ORG', 'GPE', 'EVENT']]
            
            print(f"\nTitle: {title}")
            print(f"Sentiment: {sentiment_label} (confidence: {sentiment_score:.2f})")
            print(f"Entities: {entities}")
            
            # Update article
            cursor.execute('''
                UPDATE articles
                SET sentiment_label = ?, sentiment_score = ?, processed = 1
                WHERE id = ?
            ''', (sentiment_label, float(sentiment_score), article_id))
            
        except Exception as e:
            print(f"Error processing article '{title}': {e}")
            
    conn.commit()
    conn.close()
    print("\nNLP Processing complete.")

if __name__ == "__main__":
    process_unprocessed_articles()
