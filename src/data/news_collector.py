import os
import sys
import feedparser
import sqlite3
import schedule
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(PROJECT_ROOT)

from src.data.database_manager import get_db_connection, initialize_db

# Sample Global News RSS feeds
RSS_FEEDS = {
    "Yahoo_Finance": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=SPY&region=US&lang=en-US",
    "BBC_World": "http://feeds.bbci.co.uk/news/world/rss.xml",
    "Reuters_World": "https://feeds.reuters.com/reuters/worldNews", # Might be deprecated, but we'll try
    "NYT_World": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml"
}

def fetch_and_store_news():
    """Fetches news from RSS feeds and stores them in the database."""
    print("Starting news fetch cycle...")
    conn = get_db_connection()
    cursor = conn.cursor()
    articles_added = 0
    
    for source, url in RSS_FEEDS.items():
        print(f"Fetching from {source}...")
        try:
            feed = feedparser.parse(url)
            
            for entry in feed.entries:
                title = entry.get("title", "")
                link = entry.get("link", "")
                published_date = entry.get("published", "")
                summary = entry.get("summary", "")
                
                try:
                    cursor.execute('''
                        INSERT INTO articles (title, link, published_date, summary, source)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (title, link, published_date, summary, source))
                    articles_added += 1
                except sqlite3.IntegrityError:
                    # Article already exists (based on unique link)
                    pass
        except Exception as e:
            print(f"Error fetching from {source}: {e}")
                
    conn.commit()
    conn.close()
    print(f"Cycle complete. Added {articles_added} new articles.")

if __name__ == "__main__":
    # Ensure database exists before fetching
    initialize_db()
    
    # Run once immediately
    fetch_and_store_news()
