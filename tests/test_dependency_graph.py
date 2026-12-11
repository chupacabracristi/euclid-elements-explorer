"""Unit tests for Euclid's Elements dependency graph."""

import pytest
from src.geometry_framework.dependency_graph import (
    DependencyGraph,
    ProofNode,
    build_book_one_graph,
)


def test_proof_node_validation() -> None:
    node = ProofNode("P1", "Postulate 1", "Postulate", "Line between two points.")
    assert node.node_id == "P1"

    with pytest.raises(ValueError):
        ProofNode("   ", "Empty", "Postulate", "Invalid ID")
    with pytest.raises(ValueError):
        ProofNode("X1", "Bad", "Lemma", "Invalid category")


def test_book_one_graph_queries_and_topological_order() -> None:
    graph = build_book_one_graph()
    assert len(graph.all_nodes()) == 16

    root_ids = {node.node_id for node in graph.get_roots()}
    assert root_ids == {"P1", "P2", "P3", "P4", "CN1", "CN3"}

    i1_dependents = {node.node_id for node in graph.get_dependents("I.1")}
    assert {"I.2", "I.9", "I.10", "I.11"}.issubset(i1_dependents)

    i10_ancestors = graph.get_ancestors("I.10")
    assert {"I.1", "I.4", "I.9", "P1", "P3", "CN1"}.issubset(i10_ancestors)

    order_ids = [node.node_id for node in graph.topological_order()]
    assert len(order_ids) == 16
    for node in graph.all_nodes():
        for dep in node.dependencies:
            assert order_ids.index(dep) < order_ids.index(node.node_id)

    with pytest.raises(KeyError):
        graph.get_node("I.999")


def test_graph_error_handling_duplicates_missing_and_cycles() -> None:
    graph = DependencyGraph()
    n1 = ProofNode("A", "Node A", "Postulate", "Root")
    graph.add_node(n1)
    with pytest.raises(ValueError):
        graph.add_node(n1)

    # Missing dependency error in both get_ancestors and topological_order
    broken = DependencyGraph()
    broken.add_node(ProofNode("I.1", "Prop", "Proposition", "Uses missing", ("MISSING",)))
    with pytest.raises(ValueError):
        broken.get_ancestors("I.1")
    with pytest.raises(ValueError):
        broken.topological_order()

    # Cycle detection
    cyclic = DependencyGraph()
    cyclic.add_node(ProofNode("A", "A", "Proposition", "Depends on B", ("B",)))
    cyclic.add_node(ProofNode("B", "B", "Proposition", "Depends on A", ("A",)))
    with pytest.raises(ValueError):
        cyclic.topological_order()
