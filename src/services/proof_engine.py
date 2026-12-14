# builds step by step geometric constructions for every node in book 1

from dataclasses import dataclass
import math
from typing import Dict, List, Optional, Tuple

from src.geometry_framework.dependency_graph import (
    DependencyGraph,
    ProofNode,
    build_book_one_graph,
)
from src.geometry_framework.primitives import Circle, Line, Point2D, Segment
from src.validators.geometry_validator import GeometryValidator


@dataclass(frozen=True)
class ProofStep:
    step_number: int
    description: str
    justification: str
    points: Tuple[Point2D, ...]
    segments: Tuple[Segment, ...]
    circles: Tuple[Circle, ...]


@dataclass(frozen=True)
class ProofAnimation:
    node: ProofNode
    prerequisites: Tuple[str, ...]
    steps: Tuple[ProofStep, ...]


# helper to make a step without repeating tuple conversions
def _step(
    num: int,
    desc: str,
    just: str,
    pts: List[Point2D],
    segs: List[Segment],
    circs: List[Circle],
) -> ProofStep:
    return ProofStep(num, desc, just, tuple(pts), tuple(segs), tuple(circs))


class ProofEngine:
    def __init__(self, graph: Optional[DependencyGraph] = None) -> None:
        self.graph = graph if graph is not None else build_book_one_graph()

    def list_nodes(self) -> List[ProofNode]:
        return self.graph.topological_order()

    def get_prerequisites(self, node_id: str) -> List[ProofNode]:
        valid = [n.node_id for n in self.graph.all_nodes()]
        nid = GeometryValidator.validate_node_id(node_id, valid)
        ancestors = self.graph.get_ancestors(nid)
        return [n for n in self.graph.topological_order() if n.node_id in ancestors]

    def get_dependents(self, node_id: str) -> List[ProofNode]:
        valid = [n.node_id for n in self.graph.all_nodes()]
        nid = GeometryValidator.validate_node_id(node_id, valid)
        return self.graph.get_dependents(nid)

    # grab a single step safely for the gui player
    @staticmethod
    def get_step(animation: ProofAnimation, index: int) -> ProofStep:
        idx = GeometryValidator.validate_step_index(index, len(animation.steps))
        return animation.steps[idx]

    # build the full animation for a postulate, common notion or proposition
    def build_proof(self, node_id: str, scale: float = 4.0) -> ProofAnimation:
        valid = [n.node_id for n in self.graph.all_nodes()]
        nid = GeometryValidator.validate_node_id(node_id, valid)
        s = GeometryValidator.validate_scale(scale)
        node = self.graph.get_node(nid)

        builders = {
            "P1": self._build_p1,
            "P2": self._build_p2,
            "P3": self._build_p3,
            "P4": self._build_p4,
            "CN1": self._build_cn1,
            "CN3": self._build_cn3,
            "I.1": self._build_i1,
            "I.2": self._build_i2,
            "I.3": self._build_i3,
            "I.4": self._build_i4,
            "I.5": self._build_i5,
            "I.8": self._build_i8,
            "I.9": self._build_i9,
            "I.10": self._build_i10,
            "I.11": self._build_i11,
            "I.12": self._build_i12,
        }
        steps = builders[nid](s)
        prereqs = tuple(sorted(self.graph.get_ancestors(nid)))
        return ProofAnimation(node=node, prerequisites=prereqs, steps=tuple(steps))

    # postulate 1: connect two points with a straight line
    @staticmethod
    def _build_p1(s: float) -> List[ProofStep]:
        a, b = Point2D(-s / 2, 0, "A"), Point2D(s / 2, 0, "B")
        return [
            _step(1, "Start with two given points A and B", "Given", [a, b], [], []),
            _step(2, "Draw straight segment AB", "P1", [a, b], [Segment(a, b)], []),
        ]

    # postulate 2: extend an existing segment
    @staticmethod
    def _build_p2(s: float) -> List[ProofStep]:
        a, b, c = Point2D(-s / 2, 0, "A"), Point2D(0, 0, "B"), Point2D(s / 2, 0, "C")
        return [
            _step(1, "Start with finite segment AB", "Given", [a, b], [Segment(a, b)], []),
            _step(2, "Extend AB continuously to point C", "P2", [a, b, c], [Segment(a, b), Segment(b, c)], []),
        ]

    # postulate 3: draw a circle from center and radius
    @staticmethod
    def _build_p3(s: float) -> List[ProofStep]:
        o, a = Point2D(0, 0, "O"), Point2D(s / 2, 0, "A")
        return [
            _step(1, "Pick center O and radius point A", "Given", [o, a], [Segment(o, a)], []),
            _step(2, "Draw circle centered at O through A", "P3", [o, a], [Segment(o, a)], [Circle(o, s / 2)]),
        ]

    # postulate 4: all right angles are equal
    @staticmethod
    def _build_p4(s: float) -> List[ProofStep]:
        a, b, c = Point2D(-s / 2, -s / 4, "A"), Point2D(-s / 6, -s / 4, "B"), Point2D(-s / 2, s / 4, "C")
        d, e, f = Point2D(s / 6, -s / 4, "D"), Point2D(s / 2, -s / 4, "E"), Point2D(s / 6, s / 4, "F")
        return [
            _step(1, "Construct first right angle CAB", "Given", [a, b, c], [Segment(a, b), Segment(a, c)], []),
            _step(2, "Second right angle FDE equals CAB", "P4", [a, b, c, d, e, f], [Segment(a, b), Segment(a, c), Segment(d, e), Segment(d, f)], []),
        ]

    # common notion 1: transitivity of equality
    @staticmethod
    def _build_cn1(s: float) -> List[ProofStep]:
        a, b = Point2D(-s / 2, s / 3, "A"), Point2D(s / 2, s / 3, "B")
        c, d = Point2D(-s / 2, 0, "C"), Point2D(s / 2, 0, "D")
        e, f = Point2D(-s / 2, -s / 3, "E"), Point2D(s / 2, -s / 3, "F")
        return [
            _step(1, "Suppose AB = EF and CD = EF", "Given", [a, b, c, d, e, f], [Segment(a, b), Segment(c, d), Segment(e, f)], []),
            _step(2, "Then AB equals CD", "CN1", [a, b, c, d], [Segment(a, b), Segment(c, d)], []),
        ]

    # common notion 3: subtracting equals leaves equals
    @staticmethod
    def _build_cn3(s: float) -> List[ProofStep]:
        a, m, b = Point2D(-s / 2, s / 4, "A"), Point2D(0, s / 4, "M"), Point2D(s / 2, s / 4, "B")
        c, n, d = Point2D(-s / 2, -s / 4, "C"), Point2D(0, -s / 4, "N"), Point2D(s / 2, -s / 4, "D")
        return [
            _step(1, "Equal segments AB and CD with equal parts AM and CN", "Given", [a, m, b, c, n, d], [Segment(a, b), Segment(c, d)], []),
            _step(2, "Remove AM and CN leaving equal segments MB and ND", "CN3", [m, b, n, d], [Segment(m, b), Segment(n, d)], []),
        ]

    # prop I.1: classic equilateral triangle construction
    @staticmethod
    def _build_i1(s: float) -> List[ProofStep]:
        a, b = Point2D(-s / 2, 0, "A"), Point2D(s / 2, 0, "B")
        ab = Segment(a, b)
        c1, c2 = Circle(a, s), Circle(b, s)
        top = max(c1.intersect_circle(c2), key=lambda p: p.y)
        c = Point2D(top.x, top.y, "C")
        return [
            _step(1, "Start with segment AB", "Given", [a, b], [ab], []),
            _step(2, "Draw circle centered at A with radius AB", "P3", [a, b], [ab], [c1]),
            _step(3, "Draw circle centered at B with radius BA", "P3", [a, b], [ab], [c1, c2]),
            _step(4, "Mark interseciton C and connect AC and BC", "P1, CN1", [a, b, c], [ab, Segment(a, c), Segment(b, c)], [c1, c2]),
        ]

    # prop I.2: copy segment BC to start at point A
    @staticmethod
    def _build_i2(s: float) -> List[ProofStep]:
        a = Point2D(-s * 0.45, s * 0.25, "A")
        b = Point2D(0.0, 0.0, "B")
        c = Point2D(s * 0.45, 0.0, "C")
        ab_len = a.distance_to(b)
        bc_len = b.distance_to(c)
        d_raw = max(Circle(a, ab_len).intersect_circle(Circle(b, ab_len)), key=lambda p: p.y)
        d = Point2D(d_raw.x, d_raw.y, "D")

        # extend DB past B by bc_len and DA past A by bc_len
        ux_db, uy_db = (b.x - d.x) / ab_len, (b.y - d.y) / ab_len
        ux_da, uy_da = (a.x - d.x) / ab_len, (a.y - d.y) / ab_len
        g = Point2D(b.x + ux_db * bc_len, b.y + uy_db * bc_len, "G")
        l_pt = Point2D(a.x + ux_da * bc_len, a.y + uy_da * bc_len, "L")

        c_bc = Circle(b, bc_len)
        c_dg = Circle(d, d.distance_to(g))
        return [
            _step(1, "Given point A and segment BC", "Given", [a, b, c], [Segment(b, c)], []),
            _step(2, "Build equilateral triangle ABD on AB", "I.1", [a, b, c, d], [Segment(b, c), Segment(a, b), Segment(d, a), Segment(d, b)], []),
            _step(3, "Draw circle at B with radius BC and extend DB to G", "P2, P3", [a, b, c, d, g], [Segment(b, c), Segment(d, a), Segment(d, g)], [c_bc]),
            _step(4, "Draw circle at D with radius DG meeting DA extended at L so AL = BC", "P2, P3, CN3", [a, b, c, d, g, l_pt], [Segment(b, c), Segment(d, l_pt), Segment(d, g), Segment(a, l_pt)], [c_bc, c_dg]),
        ]

    # prop I.3: cut shorter segment off longer segment AB
    @staticmethod
    def _build_i3(s: float) -> List[ProofStep]:
        a, b = Point2D(-s / 2, 0, "A"), Point2D(s / 2, 0, "B")
        r = s * 0.42
        c_pt, d_pt = Point2D(-s / 2, s * 0.4, "C"), Point2D(-s / 2 + r, s * 0.4, "D")
        e_pt = Point2D(-s / 2 + r, 0, "E")
        circ = Circle(a, r)
        return [
            _step(1, "Given longer segment AB and shorter segment CD", "Given", [a, b, c_pt, d_pt], [Segment(a, b), Segment(c_pt, d_pt)], []),
            _step(2, "Copy length CD at A and draw circle with radius CD", "I.2, P3", [a, b, c_pt, d_pt], [Segment(a, b), Segment(c_pt, d_pt)], [circ]),
            _step(3, "Mark point E where circle cuts AB so AE = CD", "CN1", [a, e_pt, b], [Segment(a, e_pt), Segment(e_pt, b)], [circ]),
        ]

    # prop I.4: side angle side triangle congruence
    @staticmethod
    def _build_i4(s: float) -> List[ProofStep]:
        a, b, c = Point2D(-s * 0.6, -s * 0.2, "A"), Point2D(-s * 0.1, -s * 0.2, "B"), Point2D(-s * 0.4, s * 0.35, "C")
        d, e, f = Point2D(s * 0.1, -s * 0.2, "D"), Point2D(s * 0.6, -s * 0.2, "E"), Point2D(s * 0.3, s * 0.35, "F")
        return [
            _step(1, "Two triangles with AB = DE, AC = DF and equal angle at A and D", "Given", [a, b, c, d, e, f], [Segment(a, b), Segment(a, c), Segment(d, e), Segment(d, f)], []),
            _step(2, "Superimpose triangles so bases BC and EF coincide", "CN1", [a, b, c, d, e, f], [Segment(a, b), Segment(a, c), Segment(b, c), Segment(d, e), Segment(d, f), Segment(e, f)], []),
        ]

    # prop I.5: isosceles triangle base angles are equal
    @staticmethod
    def _build_i5(s: float) -> List[ProofStep]:
        a = Point2D(0, s * 0.45, "A")
        b, c = Point2D(-s * 0.3, 0, "B"), Point2D(s * 0.3, 0, "C")
        d, e = Point2D(-s * 0.5, -s * 0.3, "D"), Point2D(s * 0.5, -s * 0.3, "E")
        return [
            _step(1, "Start with isosceles triangle ABC where AB = AC", "Given", [a, b, c], [Segment(a, b), Segment(a, c), Segment(b, c)], []),
            _step(2, "Extend AB to D and AC to E with equal segments BD = CE", "P2, I.3", [a, b, c, d, e], [Segment(a, d), Segment(a, e), Segment(b, c)], []),
            _step(3, "Join BE and CD and apply SAS congruence to get angle B = angle C", "P1, I.4, CN3", [a, b, c, d, e], [Segment(a, d), Segment(a, e), Segment(b, c), Segment(b, e), Segment(c, d)], []),
        ]

    # prop I.8: side side side congruence
    @staticmethod
    def _build_i8(s: float) -> List[ProofStep]:
        a, b, c = Point2D(-s * 0.6, -s * 0.2, "A"), Point2D(-s * 0.1, -s * 0.2, "B"), Point2D(-s * 0.3, s * 0.35, "C")
        d, e, f = Point2D(s * 0.1, -s * 0.2, "D"), Point2D(s * 0.6, -s * 0.2, "E"), Point2D(s * 0.4, s * 0.35, "F")
        return [
            _step(1, "Triangles ABC and DEF have all three pairs of sides equal", "Given", [a, b, c, d, e, f], [Segment(a, b), Segment(b, c), Segment(c, a), Segment(d, e), Segment(e, f), Segment(f, d)], []),
            _step(2, "Matching bases forces vertices C and F to coincide so angles are equal", "I.5", [a, b, c, d, e, f], [Segment(a, b), Segment(b, c), Segment(c, a), Segment(d, e), Segment(e, f), Segment(f, d)], []),
        ]

    # prop I.9: bisect an angle BAC
    @staticmethod
    def _build_i9(s: float) -> List[ProofStep]:
        a = Point2D(-s * 0.5, 0.0, "A")
        ang = math.radians(32.0)
        b = Point2D(a.x + s * math.cos(ang), s * math.sin(ang), "B")
        c = Point2D(a.x + s * math.cos(ang), -s * math.sin(ang), "C")
        r = s * 0.55
        d = Point2D(a.x + r * math.cos(ang), r * math.sin(ang), "D")
        e = Point2D(a.x + r * math.cos(ang), -r * math.sin(ang), "E")
        de_len = d.distance_to(e)
        c1, c2 = Circle(d, de_len), Circle(e, de_len)
        f_raw = max(c1.intersect_circle(c2), key=lambda p: p.x)
        f = Point2D(f_raw.x, f_raw.y, "F")
        return [
            _step(1, "Start with angle BAC", "Given", [a, b, c], [Segment(a, b), Segment(a, c)], []),
            _step(2, "Mark equal lengths AD = AE along the rays", "I.3", [a, b, c, d, e], [Segment(a, b), Segment(a, c), Segment(d, e)], [Circle(a, r)]),
            _step(3, "Build equilateral triangle DEF on DE", "I.1", [a, b, c, d, e, f], [Segment(a, b), Segment(a, c), Segment(d, e), Segment(d, f), Segment(e, f)], [c1, c2]),
            _step(4, "Draw ray AF which bisects angle BAC by SSS", "P1, I.8", [a, b, c, d, e, f], [Segment(a, b), Segment(a, c), Segment(a, f)], []),
        ]

    # prop I.10: bisect a segment AB
    @staticmethod
    def _build_i10(s: float) -> List[ProofStep]:
        a, b = Point2D(-s / 2, 0, "A"), Point2D(s / 2, 0, "B")
        ab = Segment(a, b)
        c1, c2 = Circle(a, s), Circle(b, s)
        inter = c1.intersect_circle(c2)
        top = max(inter, key=lambda p: p.y)
        bot = min(inter, key=lambda p: p.y)
        c, d = Point2D(top.x, top.y, "C"), Point2D(bot.x, bot.y, "D")
        m_raw = Line(a, b).intersect_line(Line(c, d))
        assert m_raw is not None
        m = Point2D(m_raw.x, m_raw.y, "M")
        return [
            _step(1, "Start with segment AB", "Given", [a, b], [ab], []),
            _step(2, "Draw circles at A and B with radius AB", "I.1", [a, b, c, d], [ab], [c1, c2]),
            _step(3, "Connect C and D to cut AB at its midpoint M", "I.9, I.4", [a, b, c, d, m], [ab, Segment(c, d)], [c1, c2]),
        ]

    # prop I.11: draw perpendiclar at point C on line AB
    @staticmethod
    def _build_i11(s: float) -> List[ProofStep]:
        a, b = Point2D(-s / 2, 0, "A"), Point2D(s / 2, 0, "B")
        c = Point2D(0, 0, "C")
        r = s * 0.3
        d, e = Point2D(-r, 0, "D"), Point2D(r, 0, "E")
        de = d.distance_to(e)
        c1, c2 = Circle(d, de), Circle(e, de)
        f_raw = max(c1.intersect_circle(c2), key=lambda p: p.y)
        f = Point2D(f_raw.x, f_raw.y, "F")
        return [
            _step(1, "Start with line AB and point C on it", "Given", [a, c, b], [Segment(a, b)], []),
            _step(2, "Mark D and E at equal distance from C", "I.3", [a, d, c, e, b], [Segment(a, b)], [Circle(c, r)]),
            _step(3, "Construct equilateral triangle DEF on DE", "I.1", [a, d, c, e, b, f], [Segment(a, b), Segment(d, f), Segment(e, f)], [c1, c2]),
            _step(4, "Join CF to form a right angle at C", "P1, I.8", [a, c, b, f], [Segment(a, b), Segment(c, f)], []),
        ]

    # prop I.12: drop perpendicular from outside point C to line AB
    @staticmethod
    def _build_i12(s: float) -> List[ProofStep]:
        a, b = Point2D(-s / 2, 0, "A"), Point2D(s / 2, 0, "B")
        cy = s * 0.4
        c = Point2D(0, cy, "C")
        r = s * 0.5
        dx = math.sqrt(r * r - cy * cy)
        d, e = Point2D(-dx, 0, "D"), Point2D(dx, 0, "E")
        m = Point2D(0, 0, "M")
        circ_c = Circle(c, r)
        de_len = d.distance_to(e)
        c_d, c_e = Circle(d, de_len), Circle(e, de_len)
        h_raw = min(c_d.intersect_circle(c_e), key=lambda p: p.y)
        h = Point2D(h_raw.x, h_raw.y, "H")
        return [
            _step(1, "Given line AB and external point C", "Given", [a, b, c], [Segment(a, b)], []),
            _step(2, "Draw circle at C crossing AB at D and E", "P3", [a, b, c, d, e], [Segment(a, b)], [circ_c]),
            _step(3, "Bisect segment DE to find midpoint M", "I.10", [a, b, c, d, e, h, m], [Segment(a, b), Segment(c, h)], [c_d, c_e]),
            _step(4, "Segment CM is perpendicular to AB", "P1, I.8", [a, b, c, m], [Segment(a, b), Segment(c, m)], []),
        ]
