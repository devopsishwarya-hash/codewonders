"""
================================================================================
TEST SUITE: tests/test_dsa_examples.py
PURPOSE:
    Automated tests verifying every educational DSA module in learning_examples/dsa/.
================================================================================
"""

from learning_examples.dsa.binary_search import binary_search_by_id
from learning_examples.dsa.dictionaries_hashmap import summarize_by_status
from learning_examples.dsa.graph_intro import CAMPUS_MAP, find_shortest_path_bfs
from learning_examples.dsa.linear_search import find_request_by_id
from learning_examples.dsa.linked_list import SinglyLinkedTicketList
from learning_examples.dsa.lists_and_traversal import count_urgent_requests
from learning_examples.dsa.queue import HelpdeskTicketQueue
from learning_examples.dsa.recursion import count_nested_tickets
from learning_examples.dsa.sorting import (
    bubble_sort_by_priority_desc,
    production_sort_by_priority_desc,
)
from learning_examples.dsa.stack import ActionHistoryStack
from learning_examples.dsa.tree_intro import TreeNode, collect_leaf_categories


def test_all_dsa_modules() -> None:
    # Lists & traversal
    assert count_urgent_requests([{"priority": "High"}, {"priority": "Low"}]) == 1

    # Linear search
    items = [{"id": 5, "title": "A"}, {"id": 2, "title": "B"}]
    assert find_request_by_id(items, 2)["title"] == "B"
    assert find_request_by_id(items, 99) is None

    # Binary search
    sorted_items = [{"id": 1}, {"id": 4}, {"id": 9}]
    assert binary_search_by_id(sorted_items, 4) == {"id": 4}
    assert binary_search_by_id(sorted_items, 7) is None

    # Sorting
    unsorted = [
        {"id": 1, "priority": "Low"},
        {"id": 2, "priority": "Critical"},
        {"id": 3, "priority": "High"},
    ]
    assert [x["priority"] for x in bubble_sort_by_priority_desc(unsorted)] == [
        "Critical",
        "High",
        "Low",
    ]
    assert [x["priority"] for x in production_sort_by_priority_desc(unsorted)] == [
        "Critical",
        "High",
        "Low",
    ]

    # Dictionaries
    counts = summarize_by_status([{"status": "Open"}, {"status": "Open"}])
    assert counts["Open"] == 2

    # Stack (LIFO)
    stack = ActionHistoryStack()
    stack.push("first")
    stack.push("second")
    assert stack.pop() == "second"
    assert stack.pop() == "first"

    # Queue (FIFO)
    queue = HelpdeskTicketQueue()
    queue.enqueue({"id": 1})
    queue.enqueue({"id": 2})
    assert queue.dequeue()["id"] == 1
    assert queue.dequeue()["id"] == 2

    # Linked list
    linked = SinglyLinkedTicketList()
    linked.append("REQ-0001", "Test")
    assert linked.to_list() == ["REQ-0001: Test"]

    # Recursion
    assert count_nested_tickets({"tickets": 2, "subfolders": [{"tickets": 3}]}) == 5

    # Tree
    root = TreeNode("Root")
    root.add_child(TreeNode("Leaf1"))
    root.add_child(TreeNode("Leaf2"))
    assert collect_leaf_categories(root) == ["Leaf1", "Leaf2"]

    # Graph
    path = find_shortest_path_bfs(CAMPUS_MAP, "Main Gate", "Auditorium")
    assert path[0] == "Main Gate" and path[-1] == "Auditorium"

