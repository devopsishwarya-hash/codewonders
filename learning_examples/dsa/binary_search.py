"""
================================================================================
DSA EXAMPLE 03: Binary Search
FILE: learning_examples/dsa/binary_search.py

PURPOSE:
    Demonstrate Binary Search — a fast algorithm for finding a request ID inside
    a list that is ALREADY SORTED by ID.

REAL-WORLD ANALOGY:
    Looking up a word in a physical dictionary. You open to the middle page.
    If your word comes alphabetically before that page, you throw away the
    second half and check the middle of the first half—cutting the search space
    in half every step!

PREREQUISITE:
    Binary Search ONLY works on a SORTED collection.

TIME COMPLEXITY:
    - O(log n) — for 1,000,000 sorted tickets, binary search needs at most ~20
      comparisons (whereas linear search might need 1,000,000!).

HOW TO RUN:
    python learning_examples/dsa/binary_search.py
================================================================================
"""

from typing import Optional


def binary_search_by_id(sorted_requests: list[dict], target_id: int) -> Optional[dict]:
    """
    PURPOSE:
        Locate a service request in a list sorted in ascending order of 'id'.

    INPUT:
        sorted_requests: List of request dicts sorted by request['id'].
        target_id: Numeric ID to find.

    OUTPUT:
        Matching request dict if found, otherwise None.
    """
    low = 0
    high = len(sorted_requests) - 1

    while low <= high:
        # Find the middle index between low and high.
        mid = (low + high) // 2
        mid_id = sorted_requests[mid]["id"]

        if mid_id == target_id:
            return sorted_requests[mid]
        if mid_id < target_id:
            # Target must be in the right half; discard left half + mid.
            low = mid + 1
        else:
            # Target must be in the left half; discard right half + mid.
            high = mid - 1

    return None


def demonstrate_binary_search() -> None:
    """Test binary search on a sorted list of campus tickets."""
    print("=== DSA Demo 03: Binary Search ===")

    sorted_tickets = [
        {"id": 10, "title": "Printer Jam"},
        {"id": 25, "title": "Router Restart Needed"},
        {"id": 42, "title": "Whiteboard Marker Supply"},
        {"id": 58, "title": "Lab 3 UPS Beeping"},
        {"id": 77, "title": "Classroom AC Remote Missing"},
    ]

    found = binary_search_by_id(sorted_tickets, 58)
    print("Binary search for ID 58 ->", found)
    assert found is not None and found["title"] == "Lab 3 UPS Beeping"

    not_found = binary_search_by_id(sorted_tickets, 30)
    print("Binary search for ID 30 ->", not_found)
    assert not_found is None

    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_binary_search()

