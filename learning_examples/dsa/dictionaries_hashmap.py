"""
================================================================================
DSA EXAMPLE 05: Dictionaries (Hash Maps)
FILE: learning_examples/dsa/dictionaries_hashmap.py

PURPOSE:
    Demonstrate how Python dictionaries (`dict`) store key-value pairs for
    instant lookups and dashboard summary counting.

REAL-WORLD ANALOGY:
    A college locker directory where entering a student's roll number (key)
    immediately tells you their locker number (value) without checking every
    locker in the building.

TIME COMPLEXITY:
    - Lookup, insert, and update by key: O(1) average time.
    - Counting statuses across n tickets: O(n) total time.

WHERE USED IN THE APP:
    services/dashboard_service.py uses dictionaries to count requests by
    status, priority, and category for the Dashboard cards.

HOW TO RUN:
    python learning_examples/dsa/dictionaries_hashmap.py
================================================================================
"""


def summarize_by_status(requests: list[dict]) -> dict[str, int]:
    """
    PURPOSE:
        Count how many requests exist in each status using a Python dictionary.

    INPUT:
        requests: List of ticket dictionaries.

    OUTPUT:
        Dictionary mapping status string -> ticket count.
    """
    counts: dict[str, int] = {
        "Open": 0,
        "In Progress": 0,
        "Resolved": 0,
        "Closed": 0,
    }

    for ticket in requests:
        status = ticket["status"]
        counts[status] = counts.get(status, 0) + 1

    return counts


def demonstrate_dictionaries() -> None:
    """Run dictionary lookup and aggregation demos."""
    print("=== DSA Demo 05: Dictionaries (Hash Maps) ===")

    tickets = [
        {"id": 1, "status": "Open", "category": "IT Support"},
        {"id": 2, "status": "Open", "category": "Electrical"},
        {"id": 3, "status": "In Progress", "category": "IT Support"},
        {"id": 4, "status": "Resolved", "category": "Maintenance"},
    ]

    # 1. Counting frequencies with a dictionary
    status_summary = summarize_by_status(tickets)
    print("Status summary:", status_summary)
    assert status_summary["Open"] == 2
    assert status_summary["In Progress"] == 1
    assert status_summary["Resolved"] == 1

    # 2. Building an O(1) lookup index by ticket ID
    id_index = {ticket["id"]: ticket for ticket in tickets}
    print("Instant lookup for ID 3:", id_index.get(3))
    assert id_index[3]["category"] == "IT Support"

    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_dictionaries()

