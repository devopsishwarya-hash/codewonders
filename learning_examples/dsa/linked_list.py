"""
================================================================================
DSA EXAMPLE 08: Linked List (Singly Linked List)
FILE: learning_examples/dsa/linked_list.py

PURPOSE:
    Demonstrate how a Singly Linked List stores data in separate Node objects
    connected by `next` references (pointers) instead of one contiguous block.

REAL-WORLD ANALOGY:
    A treasure hunt where each clue envelope tells you one message AND holds
    directions to the next envelope. You start at the first clue (`head`) and
    follow the links until the last clue points to `None`.

EDUCATIONAL NOTE:
    In the main Campus Helpdesk application, we use Python lists and SQL tables—
    NOT a linked list—because Python lists give O(1) index access and SQL handles
    persistent storage. This file exists purely to teach nodes and links.

TIME COMPLEXITY:
    - Insert at head: O(1).
    - Search / Traverse: O(n).

HOW TO RUN:
    python learning_examples/dsa/linked_list.py
================================================================================
"""

from typing import Optional


class TicketNode:
    """Represents a single node in the linked list holding ticket data + link."""

    def __init__(self, ticket_code: str, title: str) -> None:
        self.ticket_code = ticket_code
        self.title = title
        self.next: Optional["TicketNode"] = None


class SinglyLinkedTicketList:
    """Educational singly linked list starting at a head node."""

    def __init__(self) -> None:
        self.head: Optional[TicketNode] = None

    def append(self, ticket_code: str, title: str) -> None:
        """Create a new node and attach it at the end of the chain."""
        new_node = TicketNode(ticket_code, title)
        if self.head is None:
            self.head = new_node
            return

        current = self.head
        while current.next is not None:
            current = current.next
        current.next = new_node

    def to_list(self) -> list[str]:
        """Traverse all nodes from head to tail and return formatted strings."""
        result: list[str] = []
        current = self.head
        while current is not None:
            result.append(f"{current.ticket_code}: {current.title}")
            current = current.next
        return result


def demonstrate_linked_list() -> None:
    """Build a 3-node chain and traverse it."""
    print("=== DSA Demo 08: Singly Linked List ===")

    chain = SinglyLinkedTicketList()
    chain.append("REQ-0001", "Inspect Lab Router")
    chain.append("REQ-0002", "Replace HDMI Cable")
    chain.append("REQ-0003", "Test Audio System")

    items = chain.to_list()
    print(" -> ".join(items))
    assert len(items) == 3
    assert items[0].startswith("REQ-0001")
    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_linked_list()

