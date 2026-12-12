"""
================================================================================
DSA EXAMPLE 09: Recursion
FILE: learning_examples/dsa/recursion.py

PURPOSE:
    Teach Recursion—when a function solves a problem by calling itself on a
    smaller piece of the problem until reaching a stopping condition (Base Case).

REAL-WORLD ANALOGY:
    Suppose an IT manager asks a coordinator how many unresolved tickets are
    inside nested sub-folders (Campus -> Block A -> Floor 2 -> Lab 1). Each
    folder counts its own direct tickets plus recursively asks every sub-folder
    to count theirs!

TWO MANDATORY PARTS OF EVERY RECURSIVE FUNCTION:
    1. Base Case: Stops recursion so the function does not loop forever.
    2. Recursive Case: Calls the function again with a smaller sub-problem.

TIME COMPLEXITY:
    O(n) where n is the total number of nodes/tickets visited once.

HOW TO RUN:
    python learning_examples/dsa/recursion.py
================================================================================
"""


def count_nested_tickets(folder: dict) -> int:
    """
    PURPOSE:
        Recursively count all tickets inside a nested campus folder dictionary.

    INPUT:
        folder: A dictionary containing:
            - "name": folder name
            - "tickets": integer count directly in this folder
            - "subfolders": list of child folder dictionaries (may be empty)

    OUTPUT:
        Total integer ticket count across this folder and all subfolders.
    """
    # Start with the tickets directly inside the current folder.
    total = folder.get("tickets", 0)

    # BASE CASE:
    # If subfolders is empty ([]), the loop runs 0 times and we return `total`.
    subfolders = folder.get("subfolders", [])

    # RECURSIVE CASE:
    # For each child folder, call count_nested_tickets() on that smaller subtree.
    for child in subfolders:
        total += count_nested_tickets(child)

    return total


def demonstrate_recursion() -> None:
    """Count total tickets across a nested campus building hierarchy."""
    print("=== DSA Demo 09: Recursion ===")

    campus_tree = {
        "name": "Main Campus",
        "tickets": 1,
        "subfolders": [
            {
                "name": "Academic Block A",
                "tickets": 2,
                "subfolders": [
                    {"name": "Computer Lab 1", "tickets": 4, "subfolders": []},
                    {"name": "Computer Lab 2", "tickets": 3, "subfolders": []},
                ],
            },
            {
                "name": "Library",
                "tickets": 2,
                "subfolders": [],
            },
        ],
    }

    total_tickets = count_nested_tickets(campus_tree)
    print("Total tickets across all campus folders:", total_tickets)
    assert total_tickets == 12
    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_recursion()

