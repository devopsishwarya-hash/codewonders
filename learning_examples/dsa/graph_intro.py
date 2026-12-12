"""
================================================================================
DSA EXAMPLE 11: Introductory Graphs (Campus Building Connections)
FILE: learning_examples/dsa/graph_intro.py

PURPOSE:
    Introduce the Graph data structure using an Adjacency List (a Python
    dictionary mapping each campus building to its directly connected
    buildings).

REAL-WORLD ANALOGY:
    A campus map showing walkways between buildings. Unlike a tree (which only
    flows top-to-bottom), a graph allows loops and multiple routes between
    locations so a maintenance technician can walk from one building to another.

ASCII DIAGRAM:
    [Main Gate] --- [Admin Block] --- [Library]
                         |                |
                    [Block A Labs] --- [Auditorium]

HOW TO RUN:
    python learning_examples/dsa/graph_intro.py
================================================================================
"""

from collections import deque


# Adjacency List representation using a Python dictionary of lists.
CAMPUS_MAP: dict[str, list[str]] = {
    "Main Gate": ["Admin Block"],
    "Admin Block": ["Main Gate", "Library", "Block A Labs"],
    "Library": ["Admin Block", "Auditorium"],
    "Block A Labs": ["Admin Block", "Auditorium"],
    "Auditorium": ["Library", "Block A Labs"],
}


def find_shortest_path_bfs(
    graph: dict[str, list[str]],
    start: str,
    goal: str,
) -> list[str]:
    """
    PURPOSE:
        Find the shortest path (fewest building hops) between two campus
        locations using Breadth-First Search (BFS) with a Queue.

    INPUT:
        graph: Adjacency list dictionary.
        start: Starting building name.
        goal: Destination building name.

    OUTPUT:
        List of building names forming the shortest path, or [] if unreachable.
    """
    if start not in graph or goal not in graph:
        return []

    visited: set[str] = {start}
    queue: deque[list[str]] = deque([[start]])

    while queue:
        path = queue.popleft()
        current_building = path[-1]

        if current_building == goal:
            return path

        for neighbor in graph[current_building]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(path + [neighbor])

    return []


def demonstrate_graph() -> None:
    """Display building neighbors and find a technician walking route."""
    print("=== DSA Demo 11: Introductory Graph ===")

    print("Direct walkways from Admin Block:", CAMPUS_MAP["Admin Block"])
    route = find_shortest_path_bfs(CAMPUS_MAP, "Main Gate", "Auditorium")
    print("Shortest path from Main Gate to Auditorium:", " -> ".join(route))

    assert route[0] == "Main Gate" and route[-1] == "Auditorium"
    assert len(route) == 4
    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_graph()

