# checks user inputs before they reach the geometry engine

import math
from typing import Any, Iterable, Tuple

from src.geometry_framework.primitives import Point2D


class GeometryValidationError(ValueError):
    pass


class GeometryValidator:
    MAX_COORD = 1000.0
    MIN_SCALE = 0.5
    MAX_SCALE = 20.0

    # make sure a value is a normal finite float and not a bool or nan
    @classmethod
    def _parse_float(cls, value: Any, name: str) -> float:
        if isinstance(value, bool):
            raise GeometryValidationError(f"{name} cant be a boolean")
        try:
            num = float(value)
        except (TypeError, ValueError) as exc:
            raise GeometryValidationError(f"{name} must be a valid number") from exc
        if not math.isfinite(num):
            raise GeometryValidationError(f"{name} has to be finite")
        return num

    # check coordinates are inside a sane range
    @classmethod
    def validate_point(cls, x: Any, y: Any, label: str = "") -> Point2D:
        px = cls._parse_float(x, "x coord")
        py = cls._parse_float(y, "y coord")
        if abs(px) > cls.MAX_COORD or abs(py) > cls.MAX_COORD:
            raise GeometryValidationError("point coodinates out of bounds")
        return Point2D(px, py, label=label)

    # segments and lines need two different points
    @staticmethod
    def validate_distinct_points(p1: Point2D, p2: Point2D) -> Tuple[Point2D, Point2D]:
        if p1 == p2:
            raise GeometryValidationError("the two points must be different")
        return p1, p2

    # scale factor for drawing the constructions nicely on canvas
    @classmethod
    def validate_scale(cls, scale: Any) -> float:
        val = cls._parse_float(scale, "scale")
        if not (cls.MIN_SCALE <= val <= cls.MAX_SCALE):
            raise GeometryValidationError(f"scale must be between {cls.MIN_SCALE} and {cls.MAX_SCALE}")
        return val

    # check that the requested proof id actually exists in our graph
    @staticmethod
    def validate_node_id(node_id: Any, valid_ids: Iterable[str]) -> str:
        if not isinstance(node_id, str) or not node_id.strip():
            raise GeometryValidationError("node id must be a non empty string")
        cleaned = node_id.strip()
        if cleaned not in set(valid_ids):
            raise GeometryValidationError(f"unknown proof id {cleaned}")
        return cleaned

    # used by the step player so it doesnt go out of range
    @staticmethod
    def validate_step_index(index: Any, total_steps: int) -> int:
        if total_steps < 1:
            raise GeometryValidationError("proof has no steps")
        if isinstance(index, bool) or not isinstance(index, int):
            raise GeometryValidationError("step index must be an int")
        if not (0 <= index < total_steps):
            raise GeometryValidationError("step index out of range")
        return index
