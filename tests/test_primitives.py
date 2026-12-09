"""Unit tests for custom 2D Euclidean geometry primitives."""

import math
import pytest
from src.geometry_framework.primitives import Circle, Line, Point2D, Segment


def test_point2d_operations() -> None:
    p1 = Point2D(0.0, 0.0, label="A")
    p2 = Point2D(3.0, 4.0)

    assert math.isclose(p1.distance_to(p2), 5.0)
    assert p1.midpoint(p2) == Point2D(1.5, 2.0)
    assert p1 == Point2D(0.0, 0.0)
    assert p1 != p2
    assert (p1 == "not_a_point") is False
    assert repr(p1) == "A(0.0000, 0.0000)"
    assert repr(p2) == "Point2D(3.0000, 4.0000)"


def test_segment_operations() -> None:
    seg = Segment(Point2D(0, 0), Point2D(6, 8))
    assert math.isclose(seg.length(), 10.0)
    assert seg.midpoint() == Point2D(3, 4)

    with pytest.raises(ValueError):
        Segment(Point2D(1, 1), Point2D(1, 1))


def test_line_intersection() -> None:
    l1 = Line(Point2D(0, 0), Point2D(2, 2))
    l2 = Line(Point2D(0, 2), Point2D(2, 0))
    assert l1.intersect_line(l2) == Point2D(1, 1)

    # Parallel lines do not intersect
    l3 = Line(Point2D(0, 0), Point2D(1, 0))
    l4 = Line(Point2D(0, 3), Point2D(1, 3))
    assert l3.intersect_line(l4) is None

    with pytest.raises(ValueError):
        Line(Point2D(2, 2), Point2D(2, 2))


def test_circle_operations_and_intersections() -> None:
    # Classic Euclid Book I Proposition 1 construction (equilateral triangle)
    c1 = Circle(Point2D(0, 0), 2.0)
    c2 = Circle(Point2D(2, 0), 2.0)
    assert c1.contains_point(Point2D(2, 0)) is True
    assert c1.contains_point(Point2D(1, 0)) is False

    intersections = c1.intersect_circle(c2)
    assert len(intersections) == 2
    assert Point2D(1.0, math.sqrt(3.0)) in intersections
    assert Point2D(1.0, -math.sqrt(3.0)) in intersections

    # Externally tangent circles (1 intersection point)
    c3 = Circle(Point2D(4, 0), 2.0)
    assert c1.intersect_circle(c3) == [Point2D(2.0, 0.0)]

    # Disjoint and concentric circles (0 intersection points)
    assert c1.intersect_circle(Circle(Point2D(10, 0), 1.0)) == []
    assert c1.intersect_circle(Circle(Point2D(0, 0), 1.0)) == []

    # Invalid radius and coincident circles
    with pytest.raises(ValueError):
        Circle(Point2D(0, 0), 0.0)
    with pytest.raises(ValueError):
        c1.intersect_circle(Circle(Point2D(0, 0), 2.0))
