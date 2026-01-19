#!/usr/bin/env python3
"""Test script for vector search functionality."""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from tools.vector_search.tools import vector_search_sync

# Test queries
test_queries = [
    "Trump election betting markets",
    "Bitcoin and cryptocurrency price predictions",
    "Federal Reserve interest rate decisions",
    "Sports championships and tournament winners",
]

print("=" * 70)
print("VECTOR SEARCH TEST")
print("=" * 70)

for query in test_queries:
    print(f"\nQuery: '{query}'")
    print("-" * 70)

    results = vector_search_sync(query, limit=5)

    if len(results) == 0:
        print("No results found")
    else:
        for row in results.iter_rows(named=True):
            print(f"Score: {row['similarity_score']:.4f} | {row['title'][:80]}")

    print()

print("=" * 70)
print("Test complete!")
print("=" * 70)
