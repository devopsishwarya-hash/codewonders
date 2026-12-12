"""
================================================================================
DSA EXAMPLE 02: Linear Search
FILE: learning_examples/dsa/linear_search.py

PURPOSE:
    Demonstrate Linear Search on a Python list of service requests, AND explain
    why real web apps use SQL WHERE queries for large databases instead of
    loading every record into Python memory.

REAL-WORLD ANALOGY:
    Imagine looking for a lost student ID card in an unsorted stack of papers.
    You have to inspect the papers one by one from the top until you find it
    or reach the bottom.

TIME COMPLEXITY:
    - Best Case: O(1) — the target ticket is the very first item.
    - Worst Case: O(n) — the target ticket is at the end or does not exist.

PRODUCTION NOTE:
    In CampusHelpdesk, RequestRepository.list_requests() uses SQL WHERE with
    database indexes so TiDB/SQLite searches without pulling 10,000 rows into
    Python RAM first.

HOW TO RUN:
    python learning_examples/dsa/linear_search.py
================================================================================
"""

from typing import Optional


def find_request_by_id(requests: list[dict], request_id: int) -> Optional[dict]:
    """
    PURPOSE:
        Find a service request using its unique ID via Linear Search.

    INPUT:
        requests: A list containing service request dictionaries.
        request_id: The numeric ID we want to search for.

    OUTPUT:
        Returns the matching request dictionary, or None if not found.

    DSA CONCEPT:
        Linear Search (Sequential Search).

    TIME COMPLEXITY:
        O(n), because in the worst case we examine every element in the list.
    """
    # Traverse the request collection one record at a time.
    for request in requests:
        # Compare the current request ID with the target ID.
        if request["id"] == request_id:
            # Return immediately as soon as a match is found.
            return request

    # Reached the end of the list without finding a match.
    return None


def demonstrate_linear_search() -> None:
    """Run basic tests for found and not-found cases."""
    print("=== DSA Demo 02: Linear Search ===")

    sample_requests = [
        {"id": 104, "title": "Wi-Fi Slow in Library"},
        {"id": 101, "title": "Projector Bulb Dim"},
        {"id": 109, "title": "Lab Keyboard Missing Key"},
        {"id": 102, "title": "Water Cooler Leak"},
    ]

    found = find_request_by_id(sample_requests, 109)
    print("Searching for ID 109 ->", found)
    assert found is not None and found["title"] == "Lab Keyboard Missing Key"

    missing = find_request_by_id(sample_requests, 999)
    print("Searching for ID 999 ->", missing)
    assert missing is None

    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_linear_search()

