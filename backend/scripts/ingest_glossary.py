import json
import os
import sys

# Ensure backend root is in import path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.vector_db import vector_db

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    glossary_path = os.path.join(
        os.path.dirname(script_dir), "app", "data", "kpi_glossary.json"
    )

    if not os.path.exists(glossary_path):
        print(f"Glossary file not found at: {glossary_path}")
        return

    print("Loading glossary...")
    with open(glossary_path, "r", encoding="utf-8") as f:
        glossary_items = json.load(f)

    print(f"Ingesting {len(glossary_items)} KPI glossary items into VectorDB...")
    # This will generate embeddings and calculate local TF-IDF matrices
    vector_db.add_documents(glossary_items)
    print("Ingestion completed successfully! Database saved.")

if __name__ == "__main__":
    main()
