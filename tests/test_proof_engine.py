# tests for geometry validator and the book 1 proof animation engine

import math
import pytest

from src.geometry_framework.primitives import Point2D
from src.services.proof_engine import ProofAnimation, ProofEngine
from src.validators.geometry_validator import (
    GeometryValidationError,
    GeometryValidator,
)


# check all valid and bad inputs on the validator
def test_geometry_validator() -> None:
    p1 = GeometryValidator.validate_point(1, "2.5", "A")
    p2 = GeometryValidator.validate_point(-3, 4, "B")
    assert p1 == Point2D(1.0, 2.5)
    assert GeometryValidator.validate_distinct_points(p1, p2) == (p1, p2)
    assert GeometryValidator.validate_scale("4.0") == 4.0
    assert GeometryValidator.validate_node_id(" I.1 ", ["P1", "I.1"]) == "I.1"
    assert GeometryValidator.validate_step_index(0, 3) == 0

    # bad floats and coords
    for bad in (True, "xyz", None, float("nan"), float("inf")):
        with pytest.raises(GeometryValidationError):
            GeometryValidator.validate_point(bad, 0)
    with pytest.raises(GeometryValidationError):
        GeometryValidator.validate_point(2000, 0)
    with pytest.raises(GeometryValidationError):
        GeometryValidator.validate_distinct_points(p1, Point2D(1.0, 2.5))

    # bad scale, node id and step index
    for bad_s in (0.1, 50.0, False):
        with pytest.raises(GeometryValidationError):
            GeometryValidator.validate_scale(bad_s)
    for bad_id in ("", "   ", 123, "I.99"):
        with pytest.raises(GeometryValidationError):
            GeometryValidator.validate_node_id(bad_id, ["P1", "I.1"])
    with pytest.raises(GeometryValidationError):
        GeometryValidator.validate_step_index(0, 0)
    for bad_idx in (True, "0", -1, 3):
        with pytest.raises(GeometryValidationError):
            GeometryValidator.validate_step_index(bad_idx, 3)


# run every single node in book 1 to make sure all animations build cleanly
def test_all_book_one_constructions() -> None:
    engine = ProofEngine()
    nodes = engine.list_nodes()
    assert len(nodes) == 16

    for node in nodes:
        anim = engine.build_proof(node.node_id, scale=4.0)
        assert isinstance(anim, ProofAnimation)
        assert anim.node.node_id == node.node_id
        assert len(anim.steps) >= 2
        first = engine.get_step(anim, 0)
        last = engine.get_step(anim, len(anim.steps) - 1)
        assert first.step_number == 1
        assert last.step_number == len(anim.steps)


# verify exact geometric properties on key propositions (I.1, I.2, I.10, I.11)
def test_geometric_accuracy_and_queries() -> None:
    engine = ProofEngine()

    # I.1 final triangle must be equilateral with side = scale
    i1 = engine.build_proof("I.1", scale=6.0)
    final_pts = i1.steps[-1].points
    a, b, c = final_pts[0], final_pts[1], final_pts[2]
    assert math.isclose(a.distance_to(b), 6.0)
    assert math.isclose(a.distance_to(c), 6.0)
    assert math.isclose(b.distance_to(c), 6.0)

    # I.2 copied segment AL must equal original BC
    i2 = engine.build_proof("I.2", scale=4.0)
    pts_i2 = {p.label: p for p in i2.steps[-1].points}
    assert math.isclose(pts_i2["A"].distance_to(pts_i2["L"]), pts_i2["B"].distance_to(pts_i2["C"]))

    # I.10 midpoint M must split AB in half
    i10 = engine.build_proof("I.10", scale=5.0)
    pts_i10 = {p.label: p for p in i10.steps[-1].points}
    assert math.isclose(pts_i10["A"].distance_to(pts_i10["M"]), 2.5)
    assert math.isclose(pts_i10["B"].distance_to(pts_i10["M"]), 2.5)

    # prerequisites and dependents queries
    prereq_ids = {n.node_id for n in engine.get_prerequisites("I.10")}
    assert {"P1", "P3", "I.1", "I.9"}.issubset(prereq_ids)
    dep_ids = {n.node_id for n in engine.get_dependents("I.1")}
    assert "I.2" in dep_ids

    with pytest.raises(GeometryValidationError):
        engine.build_proof("NOPE")
