"""
================================================================================
DSA EXAMPLE 01: Lists (Arrays) and Traversal
FILE: learning_examples/dsa/lists_and_traversal.py

PURPOSE:
    Demonstrate how Python lists store an ordered collection of campus helpdesk
    tickets, how indexing works, and how traversal visits each element once.

REAL-WORLD ANALOGY:
    Think of a clipboard holding printed maintenance slips numbered 0, 1, 2...
    from top to bottom. You can jump straight to slip #2 (indexing), or read
    every slip from top to bottom to count urgent issues (traversal).

TIME COMPLEXITY:
    - Accessing an item by index (requests[2]): O(1) constant time.
    - Traversing all n items in a loop: O(n) linear time.

HOW TO RUN:
    python learning_examples/dsa/lists_and_traversal.py
================================================================================
"""


def count_urgent_requests(requests: list[dict]) -> int:
    """
    PURPOSE:
        Visit every ticket in a Python list and count how many are High or
        Critical priority.

    INPUT:
        requests: A Python list of service request dictionaries.

    OUTPUT:
        Integer count of urgent tickets.

    DSA CONCEPT:
        List Traversal (visiting each element sequentially).
    """
    urgent_count = 0

    # Traverse the list one dictionary at a time from index 0 to the end.
    for ticket in requests:
        if ticket["priority"] in ("High", "Critical"):
            urgent_count += 1

    return urgent_count


def demonstrate_lists_and_traversal() -> None:
    """Run a clear interactive demonstration of indexing and traversal."""
    print("=== DSA Demo 01: Lists & Traversal ===")

    # Create a Python list holding sample campus service requests.
    sample_requests = [
        {"id": 1, "title": "Lab 1 Monitor Blinking", "priority": "Medium"},
        {"id": 2, "title": "Main Server Room AC Fault", "priority": "Critical"},
        {"id": 3, "title": "Room 105 Fan Squeaking", "priority": "Low"},
        {"id": 4, "title": "Exam Hall Projector Down", "priority": "High"},
    ]

    # Indexing starts at 0 in Python.
    print("First request (index 0):", sample_requests[0]["title"])
    print("Last request (index -1):", sample_requests[-1]["title"])
    print("Total items in list (len):", len(sample_requests))

    # Traversal with enumerate() gives both the position (index) and the item.
    print("\nTraversing all tickets:")
    for index, ticket in enumerate(sample_requests):
        print(f"  [{index}] REQ-{ticket['id']:04d} | {ticket['priority']} | {ticket['title']}")

    urgent = count_urgent_requests(sample_requests)
    print(f"\nUrgent (High/Critical) tickets found: {urgent}")
    assert urgent == 2, "Expected 2 urgent tickets!"
    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_lists_and_traversal()

