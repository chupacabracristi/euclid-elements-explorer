"""Custom 2D Euclidean geometry primitives built from scratch."""

import math
from typing import List, Optional

EPSILON = 1e-9


class Point2D:
    """Represents a point (x, y) in the Euclidean plane."""

    def __init__(self, x: float, y: float, label: str = "") -> None:
        """Initialize a 2D point with coordinates and an optional label."""
        self.x = float(x)
        self.y = float(y)
        self.label = label

    def distance_to(self, other: "Point2D") -> float:
        """Return the Euclidean distance to another Point2D."""
        return math.hypot(self.x - other.x, self.y - other.y)

    def midpoint(self, other: "Point2D") -> "Point2D":
        """Return the midpoint between this point and another Point2D."""
        return Point2D((self.x + other.x) / 2.0, (self.y + other.y) / 2.0)

    def __eq__(self, other: object) -> bool:
        """Compare two points within geometric floating-point tolerance."""
        if not isinstance(other, Point2D):
            return False
        return math.isclose(self.x, other.x, abs_tol=EPSILON) and (
            math.isclose(self.y, other.y, abs_tol=EPSILON)
        )

    def __repr__(self) -> str:
        """Return a readable representation of the point."""
        prefix = f"{self.label}" if self.label else "Point2D"
        return f"{prefix}({self.x:.4f}, {self.y:.4f})"


class Segment:
    """Represents a straight line segment connecting two distinct points."""

    def __init__(self, start: Point2D, end: Point2D) -> None:
        """Initialize a segment between two distinct endpoints.

        Raises:
            ValueError: If start and end coincide.
        """
        if start == end:
            raise ValueError("Segment endpoints must be distinct.")
        self.start = start
        self.end = end

    def length(self) -> float:
        """Return the Euclidean length of the segment."""
        return self.start.distance_to(self.end)

    def midpoint(self) -> Point2D:
        """Return the midpoint of the segment."""
        return self.start.midpoint(self.end)


class Line:
    """Represents an infinite line Ax + By + C = 0 defined by two distinct points."""

    def __init__(self, p1: Point2D, p2: Point2D) -> None:
        """Initialize a line passing through p1 and p2.

        Raises:
            ValueError: If p1 and p2 coincide.
        """
        if p1 == p2:
            raise ValueError("A line requires two distinct points.")
        self.p1 = p1
        self.p2 = p2
        self.a = p1.y - p2.y
        self.b = p2.x - p1.x
        self.c = p1.x * p2.y - p2.x * p1.y

    def intersect_line(self, other: "Line") -> Optional[Point2D]:
        """Return the intersection point with another line, or None if parallel."""
        det = self.a * other.b - other.a * self.b
        if abs(det) < EPSILON:
            return None
        x = (self.b * other.c - other.b * self.c) / det
        y = (other.a * self.c - self.a * other.c) / det
        return Point2D(x, y)


class Circle:
    """Represents a Euclidean circle defined by a center point and positive radius."""

    def __init__(self, center: Point2D, radius: float) -> None:
        """Initialize a circle with a center and strictly positive radius.

        Raises:
            ValueError: If radius is not strictly positive.
        """
        if radius <= 0:
            raise ValueError("Circle radius must be strictly positive.")
        self.center = center
        self.radius = float(radius)

    def contains_point(self, point: Point2D) -> bool:
        """Return True if the point lies on the circumference of the circle."""
        return math.isclose(self.center.distance_to(point), self.radius, abs_tol=EPSILON)

    def intersect_circle(self, other: "Circle") -> List[Point2D]:
        """Compute intersection points with another circle (compass construction).

        Raises:
            ValueError: If the two circles are identical (infinitely many intersections).
        """
        d = self.center.distance_to(other.center)
        r1, r2 = self.radius, other.radius

        if d < EPSILON and math.isclose(r1, r2, abs_tol=EPSILON):
            raise ValueError("Circles are coincident.")

        if d > r1 + r2 + EPSILON or d < abs(r1 - r2) - EPSILON:
            return []

        a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
        h_sq = max(0.0, r1 * r1 - a * a)
        h = math.sqrt(h_sq)

        p2_x = self.center.x + a * (other.center.x - self.center.x) / d
        p2_y = self.center.y + a * (other.center.y - self.center.y) / d

        if h < EPSILON:
            return [Point2D(p2_x, p2_y)]

        rx = h * (other.center.y - self.center.y) / d
        ry = h * (other.center.x - self.center.x) / d
        return [
            Point2D(p2_x + rx, p2_y - ry),
            Point2D(p2_x - rx, p2_y + ry),
        ]
