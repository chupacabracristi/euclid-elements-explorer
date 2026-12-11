"""Directed Acyclic Graph (DAG) representing Euclid's Elements proof dependencies."""

from dataclasses import dataclass
from typing import Dict, List, Set, Tuple

VALID_CATEGORIES = ("Postulate", "Common Notion", "Proposition")


@dataclass(frozen=True)
class ProofNode:
    """Represents a single postulate, common notion, or proposition in Euclid's Elements."""

    node_id: str
    title: str
    category: str
    statement: str
    dependencies: Tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.node_id.strip():
            raise ValueError("Node ID cannot be empty.")
        if self.category not in VALID_CATEGORIES:
            raise ValueError(f"Invalid category {self.category!r}. Must be one of {VALID_CATEGORIES}.")


class DependencyGraph:
    """Tree-like directed dependency graph of Euclidean geometric proofs."""

    def __init__(self) -> None:
        """Initialize an empty dependency graph."""
        self._nodes: Dict[str, ProofNode] = {}

    def add_node(self, node: ProofNode) -> None:
        """Add a ProofNode to the graph, rejecting duplicate IDs."""
        if node.node_id in self._nodes:
            raise ValueError(f"Duplicate node ID: {node.node_id!r}")
        self._nodes[node.node_id] = node

    def get_node(self, node_id: str) -> ProofNode:
        """Retrieve a ProofNode by ID, raising KeyError if absent."""
        if node_id not in self._nodes:
            raise KeyError(f"Unknown proof node: {node_id!r}")
        return self._nodes[node_id]

    def all_nodes(self) -> List[ProofNode]:
        """Return all registered proof nodes."""
        return list(self._nodes.values())

    def get_roots(self) -> List[ProofNode]:
        """Return root nodes (postulates and common notions with no prerequisites)."""
        return [node for node in self._nodes.values() if not node.dependencies]

    def get_dependents(self, node_id: str) -> List[ProofNode]:
        """Return all nodes that directly depend on the given node_id."""
        self.get_node(node_id)
        return [node for node in self._nodes.values() if node_id in node.dependencies]

    def get_ancestors(self, node_id: str) -> Set[str]:
        """Return the set of all direct and indirect prerequisite IDs for a proof."""
        self.get_node(node_id)
        visited: Set[str] = set()
        stack = list(self._nodes[node_id].dependencies)
        while stack:
            dep_id = stack.pop()
            if dep_id not in visited:
                if dep_id not in self._nodes:
                    raise ValueError(f"Missing dependency: {dep_id!r}")
                visited.add(dep_id)
                stack.extend(self._nodes[dep_id].dependencies)
        return visited

    def topological_order(self) -> List[ProofNode]:
        """Return nodes in valid proof order (prerequisites first), checking for cycles."""
        state: Dict[str, int] = {}
        order: List[ProofNode] = []

        def visit(nid: str) -> None:
            node_state = state.get(nid, 0)
            if node_state == 1:
                raise ValueError(f"Cycle detected involving node {nid!r}.")
            if node_state == 2:
                return
            if nid not in self._nodes:
                raise ValueError(f"Missing dependency: {nid!r}")
            state[nid] = 1
            for dep_id in self._nodes[nid].dependencies:
                visit(dep_id)
            state[nid] = 2
            order.append(self._nodes[nid])

        for nid in self._nodes:
            visit(nid)
        return order


def build_book_one_graph() -> DependencyGraph:
    """Build the core Book I dependency graph (Postulates, Common Notions, Propositions)."""
    graph = DependencyGraph()
    nodes = [
        ProofNode("P1", "Postulate 1", "Postulate", "Draw a straight line from any point to any point."),
        ProofNode("P2", "Postulate 2", "Postulate", "Extend a finite straight line continuously."),
        ProofNode("P3", "Postulate 3", "Postulate", "Describe a circle with any center and radius."),
        ProofNode("P4", "Postulate 4", "Postulate", "All right angles are equal to one another."),
        ProofNode("CN1", "Common Notion 1", "Common Notion", "Things equal to the same thing are equal."),
        ProofNode("CN3", "Common Notion 3", "Common Notion", "Equals subtracted from equals leave equals."),
        ProofNode("I.1", "Equilateral Triangle", "Proposition", "Construct an equilateral triangle on a segment.", ("P1", "P3", "CN1")),
        ProofNode("I.2", "Copy a Segment", "Proposition", "Place a segment equal to a given segment at a point.", ("P1", "P2", "P3", "CN1", "CN3", "I.1")),
        ProofNode("I.3", "Cut Equal Segment", "Proposition", "Cut off a segment equal to a shorter segment.", ("P3", "CN1", "I.2")),
        ProofNode("I.4", "SAS Congruence", "Proposition", "Side-Angle-Side triangle congruence theorem.", ("CN1",)),
        ProofNode("I.5", "Isosceles Base Angles", "Proposition", "Base angles of an isosceles triangle are equal.", ("P1", "P2", "CN3", "I.3", "I.4")),
        ProofNode("I.8", "SSS Congruence", "Proposition", "Side-Side-Side triangle congruence theorem.", ("P1", "I.5")),
        ProofNode("I.9", "Angle Bisector", "Proposition", "Bisect a given rectilinear angle.", ("P1", "I.1", "I.3", "I.8")),
        ProofNode("I.10", "Segment Bisector", "Proposition", "Bisect a given finite straight line.", ("I.1", "I.4", "I.9")),
        ProofNode("I.11", "Perpendicular at Point", "Proposition", "Draw a perpendicular from a point on a line.", ("P1", "I.1", "I.3", "I.8")),
        ProofNode("I.12", "Drop Perpendicular", "Proposition", "Drop a perpendicular from an external point.", ("P1", "P3", "I.8", "I.10")),
    ]
    for node in nodes:
        graph.add_node(node)
    return graph
