"""
================================================================================
DSA EXAMPLE 07: Queue (FIFO - First In, First Out)
FILE: learning_examples/dsa/queue.py

PURPOSE:
    Demonstrate a Queue data structure for processing pending campus service
    requests fairly in the exact order they arrived.

REAL-WORLD ANALOGY:
    Students standing in line at the IT helpdesk counter: the first student
    who joins the line is served first (First In, First Out).

TIME COMPLEXITY:
    Using Python's collections.deque:
    - enqueue (append to back): O(1).
    - dequeue (popleft from front): O(1).
    (Note: using list.pop(0) would be O(n) because all elements shift left;
    that is why Python provides deque!)

HOW TO RUN:
    python learning_examples/dsa/queue.py
================================================================================
"""

from collections import deque
from typing import Optional


class HelpdeskTicketQueue:
    """
    PURPOSE:
        Educational FIFO queue backed by collections.deque.
    """

    def __init__(self) -> None:
        self._queue: deque[dict] = deque()

    def enqueue(self, ticket: dict) -> None:
        """Add a newly submitted ticket to the back of the queue."""
        self._queue.append(ticket)

    def dequeue(self) -> Optional[dict]:
        """Remove and return the oldest ticket from the front of the queue."""
        if self.is_empty():
            return None
        return self._queue.popleft()

    def peek_next(self) -> Optional[dict]:
        """Look at the next ticket waiting at the front without removing it."""
        if self.is_empty():
            return None
        return self._queue[0]

    def is_empty(self) -> bool:
        """Return True if no tickets are waiting."""
        return len(self._queue) == 0


def demonstrate_queue() -> None:
    """Verify FIFO order when dispatching tickets."""
    print("=== DSA Demo 07: Queue (FIFO) ===")

    ticket_queue = HelpdeskTicketQueue()
    ticket_queue.enqueue({"id": 1, "title": "Lab 1 Projector"})
    ticket_queue.enqueue({"id": 2, "title": "Office Printer"})
    ticket_queue.enqueue({"id": 3, "title": "Hostel Wi-Fi"})

    first_served = ticket_queue.dequeue()
    second_served = ticket_queue.dequeue()
    print("Served 1st:", first_served)
    print("Served 2nd:", second_served)
    print("Next waiting:", ticket_queue.peek_next())

    assert first_served is not None and first_served["id"] == 1
    assert second_served is not None and second_served["id"] == 2
    assert ticket_queue.peek_next()["id"] == 3
    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_queue()

