"""Mock search simulator that mimics LLM-backed search API."""

import random
import uuid
from datetime import datetime
from typing import List, Dict, Any

# Mock business database
BUSINESSES = [
    {"id": "biz_001", "name": "Pizza Heaven", "category": "restaurant", "rating": 4.5},
    {"id": "biz_002", "name": "Java Cafe", "category": "cafe", "rating": 4.2},
    {"id": "biz_003", "name": "Quick Fix Plumbers", "category": "service", "rating": 4.8},
    {"id": "biz_004", "name": "Style Cuts Salon", "category": "beauty", "rating": 4.0},
    {"id": "biz_005", "name": "Fitness First Gym", "category": "fitness", "rating": 4.3},
]

class SearchSimulator:
    """Simulates an LLM-backed search API for testing."""
    
    def __init__(self, num_results: int = 10):
        self.num_results = num_results
    
    def search(self, query: str) -> List[Dict]:
        """Return mock search results with relevance grades."""
        # In real implementation, this would call an LLM
        results = []
        for rank in range(self.num_results):
            business = random.choice(BUSINESSES)
            # Simulate relevance based on query match (very basic)
            relevance = 2 if query.lower() in business["name"].lower() else random.choice([0, 1])
            results.append({
                "rank": rank + 1,
                "business_id": business["id"],
                "business_name": business["name"],
                "category": business["category"],
                "rating": business["rating"],
                "relevance_grade": relevance,
                "score": random.uniform(0.3, 0.99)
            })
        return results
    
    def search_with_logging(self, query: str) -> Dict[str, Any]:
        """Return search results with metadata for logging."""
        return {
            "query_id": str(uuid.uuid4()),
            "query_text": query,
            "timestamp": datetime.now().isoformat(),
            "num_results": self.num_results,
            "results": self.search(query)
        }