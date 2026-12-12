"""
================================================================================
DSA EXAMPLE 10: Introductory Trees (Category Hierarchy)
FILE: learning_examples/dsa/tree_intro.py

PURPOSE:
    Introduce the Tree data structure by modeling how campus helpdesk service
    categories branch out from a single Root node into sub-categories.

REAL-WORLD ANALOGY:
    An organization chart or family tree: one Root at the top ("Campus Services")
    branching into Departments ("IT & Computing", "Facilities") and specific
    leaf categories ("IT Support", "Electrical", "Housekeeping").

ASCII DIAGRAM:
    Campus Services (Root)
    ├── IT & Computing
    │   ├── IT Support
    │   └── Computer/Laboratory
    ├── Classroom & AV
    │   └── Classroom Equipment
    └── Facilities
        ├── Electrical
        ├── Maintenance
        └── Housekeeping

HOW TO RUN:
    python learning_examples/dsa/tree_intro.py
================================================================================
"""


class TreeNode:
    """Represents one node in a general tree with a label and child nodes."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.children: list["TreeNode"] = []

    def add_child(self, child_node: "TreeNode") -> "TreeNode":
        """Attach a child node under this parent node."""
        self.children.append(child_node)
        return child_node


def print_tree(node: TreeNode, level: int = 0) -> None:
    """Display the tree cleanly using indentation (Depth-First Pre-Order)."""
    indent = "  " * level
    prefix = "└─ " if level > 0 else ""
    print(f"{indent}{prefix}{node.name}")
    for child in node.children:
        print_tree(child, level + 1)


def collect_leaf_categories(node: TreeNode) -> list[str]:
    """Return all leaf nodes (nodes with no children)."""
    if not node.children:
        return [node.name]
    leaves: list[str] = []
    for child in node.children:
        leaves.extend(collect_leaf_categories(child))
    return leaves


def demonstrate_tree() -> None:
    """Build and display the campus category hierarchy tree."""
    print("=== DSA Demo 10: Introductory Tree ===")

    root = TreeNode("Campus Services")

    it_branch = root.add_child(TreeNode("IT & Computing"))
    it_branch.add_child(TreeNode("IT Support"))
    it_branch.add_child(TreeNode("Computer/Laboratory"))

    av_branch = root.add_child(TreeNode("Classroom & AV"))
    av_branch.add_child(TreeNode("Classroom Equipment"))

    facilities_branch = root.add_child(TreeNode("Facilities"))
    facilities_branch.add_child(TreeNode("Electrical"))
    facilities_branch.add_child(TreeNode("Maintenance"))
    facilities_branch.add_child(TreeNode("Housekeeping"))

    print_tree(root)

    leaf_names = collect_leaf_categories(root)
    print("\nLeaf service categories:", leaf_names)
    assert len(leaf_names) == 6
    print("Demo passed!")


if __name__ == "__main__":
    demonstrate_tree()

