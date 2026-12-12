"""
================================================================================
DSA EXAMPLE 06: Stack (LIFO - Last In, First Out)
FILE: learning_examples/dsa/stack.py

PURPOSE:
    Demonstrate a Stack data structure using an in-memory helpdesk action
    history (e.g., tracking recent actions so the most recent action appears
    first or can be undone).

REAL-WORLD ANALOGY:
    A stack of cafeteria trays: the last tray placed on top is always the
    first tray picked up.

TIME COMPLEXITY:
    - push (append to top): O(1) amortized.
    - pop (remove from top): O(1).
    - peek (read top without removing): O(1).

HOW TO RUN:
    python learning_examples/dsa/stack.py
================================================================================
"""

from typing import Optional


class ActionHistoryStack:
    """
    PURPOSE:
        Educational Stack implementation wrapping a Python list to expose
        classic Stack operations: push, pop, peek, and is_empty.
    """

    def __init__(self) -> None:
        self._items: list[str] = []

    def push(self, action: str) -> None:
        """Add an action onto the top of the stack."""
        self._items.append(action)

    def pop(self) -> Optional[str]:
        """Remove and return the most recent action, or None if empty."""
        if self.is_empty():
            return None
        return self._items.pop()

    def peek(self) -> Optional[str]:
        """Inspect the top action without removing it."""
        if self.is_empty():
            return None
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return True if the stack holds no items."""
        return len(self._items) == 0

    def size(self) -> int:
        """Return the number of items currently on the stack."""
        return len(self._items)


def demonstrate_stack() -> None:
    """Verify LIFO behavior with a short campus helpdesk action log."""
    print("=== DSA Demo 06: Stack (LIFO) ===")

    history = ActionHistoryStack()
    history.push("Created REQ-0001: Wi-Fi issue")
    history.push("Updated REQ-0001 status -> In Progress")
    history.push("Updated REQ-0001 status -> Resolved")

    print("Top of stack (peek):", history.peek())
    assert history.peek() == "Updated REQ-0001 status -> Resolved"

    # Popping removes items in reverse order of insertion (LIFO).
    first_popped = history.pop()
    second_popped = history.pop()
    print("First popped:", first_popped)
    print("Second popped:", second_popped)
    assert first_popped == "Updated REQ-0001 status -> Resolved"
    assert second_popped == "Updated REQ-0001 status -> In Progress"
    assert history.size() == 1
    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_stack()

