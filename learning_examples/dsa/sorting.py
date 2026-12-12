"""
================================================================================
DSA EXAMPLE 04: Sorting (Educational Bubble Sort vs Production Python sorted())
FILE: learning_examples/dsa/sorting.py

PURPOSE:
    Compare a beginner-friendly educational sorting algorithm (Bubble Sort)
    with Python's built-in production sorting function `sorted()` (Timsort).

REAL-WORLD ANALOGY:
    Sorting exam answer sheets by roll number. Bubble Sort repeatedly compares
    neighboring pairs and swaps them if they are out of order—easy to trace by
    hand, but slow for thousands of sheets. Python's `sorted()` uses Timsort,
    which sorts thousands of records almost instantaneously.

TIME COMPLEXITY:
    - Bubble Sort: O(n^2) average/worst case (educational only).
    - Python sorted() / Timsort: O(n log n) worst case (used in production).

HOW TO RUN:
    python learning_examples/dsa/sorting.py
================================================================================
"""

PRIORITY_RANK = {"Low": 1, "Medium": 2, "High": 3, "Critical": 4}


def bubble_sort_by_priority_desc(requests: list[dict]) -> list[dict]:
    """
    PURPOSE:
        Educational Bubble Sort that orders requests from highest priority
        (Critical) down to lowest (Low).

    INPUT:
        requests: List of service request dictionaries.

    OUTPUT:
        A new sorted list (leaves original list unchanged).

    TIME COMPLEXITY:
        O(n^2) — nested loops compare adjacent elements repeatedly.
    """
    items = requests.copy()
    n = len(items)

    for i in range(n):
        swapped = False
        # After each pass i, the smallest remaining item "bubbles" to position n-1-i.
        for j in range(0, n - i - 1):
            left_rank = PRIORITY_RANK[items[j]["priority"]]
            right_rank = PRIORITY_RANK[items[j + 1]["priority"]]
            if left_rank < right_rank:
                # Swap out-of-order neighbors so higher priority moves left.
                items[j], items[j + 1] = items[j + 1], items[j]
                swapped = True
        # Optimization: if no swaps occurred in a full pass, list is already sorted.
        if not swapped:
            break

    return items


def production_sort_by_priority_desc(requests: list[dict]) -> list[dict]:
    """
    PURPOSE:
        Production sorting using Python's built-in O(n log n) sorted() function.
    """
    return sorted(
        requests,
        key=lambda req: (PRIORITY_RANK[req["priority"]], -req["id"]),
        reverse=True,
    )


def demonstrate_sorting() -> None:
    """Verify both Bubble Sort and Python sorted() produce the same priority order."""
    print("=== DSA Demo 04: Sorting ===")

    tickets = [
        {"id": 1, "title": "Chair repair", "priority": "Low"},
        {"id": 2, "title": "Lab server down", "priority": "Critical"},
        {"id": 3, "title": "Projector cable", "priority": "High"},
        {"id": 4, "title": "Light flickering", "priority": "Medium"},
    ]

    bubble_result = bubble_sort_by_priority_desc(tickets)
    timsort_result = production_sort_by_priority_desc(tickets)

    print("Bubble Sort (Critical -> Low):")
    for t in bubble_result:
        print(f"  REQ-{t['id']:04d} | {t['priority']:8s} | {t['title']}")

    assert [t["priority"] for t in bubble_result] == ["Critical", "High", "Medium", "Low"]
    assert [t["priority"] for t in timsort_result] == ["Critical", "High", "Medium", "Low"]
    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_sorting()

