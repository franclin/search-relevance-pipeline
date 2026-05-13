#!/usr/bin/env python3
"""Generate mock search queries and LLM results with relevance judgments."""

import json
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path

# Configuration
NUM_QUERIES = 100
NUM_RESULTS_PER_QUERY = 10
OUTPUT_DIR = Path(__file__).parent.parent / "data"
OUTPUT_DIR.mkdir(exist_ok=True)

# Mock query templates
QUERIES = [
    "pizza near me", "best coffee shop", "plumber emergency", "hair salon open now",
    "italian restaurant", "car wash", "gym membership", "pharmacy 24 hours",
    "vet clinic", "hotel deals", "sushi delivery", "bakery near me",
    "dog groomer", "dentist appointment", "movie theater"
]

# Mock document pool (businesses)
BUSINESSES = [
    {"id": f"biz_{i}", "name": f"Business {i}", "category": random.choice(["restaurant", "service", "retail"])}
    for i in range(50)
]

def generate_relevance_score(result_idx, query_category=None):
    """Simulate relevance judgment (0=irrelevant, 2=highly relevant)."""
    if result_idx < 3:
        return random.choice([1, 2])  # top results likely relevant
    elif result_idx < 7:
        return random.choice([0, 1])
    else:
        return random.choice([0, 0, 1])  # bottom results mostly irrelevant

def generate_search_logs():
    """Generate JSON lines file of search queries + LLM results."""
    logs = []
    start_date = datetime(2025, 5, 1)
    
    for i in range(NUM_QUERIES):
        query_text = random.choice(QUERIES)
        query_id = str(uuid.uuid4())
        timestamp = start_date + timedelta(hours=random.randint(0, 168))
        
        # Simulate LLM-generated search results
        results = []
        for rank in range(NUM_RESULTS_PER_QUERY):
            business = random.choice(BUSINESSES)
            results.append({
                "rank": rank + 1,
                "business_id": business["id"],
                "business_name": business["name"],
                "relevance_grade": generate_relevance_score(rank),
                "score": random.uniform(0.1, 1.0)  # LLM confidence score
            })
        
        logs.append({
            "query_id": query_id,
            "query_text": query_text,
            "timestamp": timestamp.isoformat(),
            "num_results": NUM_RESULTS_PER_QUERY,
            "results": results
        })
    
    # Write to JSON lines file (S3-friendly format)
    output_file = OUTPUT_DIR / f"search_logs_{datetime.now().strftime('%Y%m%d')}.jsonl"
    with open(output_file, 'w') as f:
        for log in logs:
            f.write(json.dumps(log) + '\n')
    
    print(f"✅ Generated {NUM_QUERIES} search logs -> {output_file}")
    return output_file

if __name__ == "__main__":
    generate_search_logs()