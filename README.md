# Trendora: Global News Event Impact Analyzer

This project analyzes global news events and predicts market impact using Python, NLP, Machine Learning models, and Power BI dashboards. The system fetches news from RSS feeds, performs sentiment analysis using FinBERT, extracts entities using spaCy, categorizes events using zero-shot classification, computes a risk index, and exports data for Power BI consumption.

## Features
- **Data Ingestion**: Collects news data from RSS feeds (e.g., Yahoo Finance, BBC, NYT).
- **Sentiment Analysis**: Uses HuggingFace's `ProsusAI/finbert` to detect positive, negative, or neutral sentiment in financial news.
- **Event Detection**: Employs `facebook/bart-large-mnli` (zero-shot classification) to categorize articles into geopolitical and market events.
- **Entity Extraction**: Uses `spaCy` to extract key organizations and geopolitical entities.
- **Risk Index & Market Prediction**: Computes a directional market impact score and maps events to affected sectors.
- **Power BI Exports**: Automatically generates structured CSV datasets (`geopolitical_events.csv`, `sentiment_data.csv`, `market_predictions.csv`) for dashboarding.

## Structure
- `src/data/`: Scripts for database setup and news collection.
- `src/nlp/`: Text preprocessing and sentiment/entity extraction logic.
- `src/models/`: Event detection, categorization, and market impact prediction.
- `src/export/`: Generates final CSV datasets for analytical tools.
- `data/`: SQLite database `trendora.db` and the exported `export/` CSV files.
- `main.py`: The single entry point to run the entire pipeline end-to-end.

## Installation

Ensure you have Python 3.8+ installed. 

1. **Clone the repository** (or navigate to the project directory):
   ```bash
   cd Trendora
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Download the spaCy language model**:
   ```bash
   python -m spacy download en_core_web_sm
   ```

## Usage

To execute the full data pipeline (ingestion -> NLP processing -> event detection -> market prediction -> CSV export), simply run:

```bash
python main.py
```

The first run might take a few minutes as it downloads the HuggingFace transformer models (`FinBERT`, `BART-large`). 

Once the pipeline completes, the generated outputs will be available in the `data/export/` directory, ready to be ingested by Power BI.
