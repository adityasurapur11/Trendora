import os
import sys
import subprocess

def run_script(script_path):
    print(f"\n{'='*50}")
    print(f"Executing: {script_path}")
    print(f"{'='*50}")
    
    # Use sys.executable to ensure we run with the same python interpreter (venv)
    result = subprocess.run([sys.executable, script_path], cwd=os.path.dirname(os.path.abspath(__file__)))
    if result.returncode != 0:
        print(f"Error executing {script_path}. Exiting pipeline.")
        exit(1)

if __name__ == "__main__":
    print("Starting Trendora End-to-End Pipeline...")
    run_script("src/data/news_collector.py")
    run_script("src/nlp/processor.py")
    run_script("src/models/event_detector.py")
    run_script("src/models/market_predictor.py")
    run_script("src/export/data_exporter.py")
    print("\nPipeline execution finished successfully. Data is ready for Power BI.")
