# draws the geometric steps (points, segments, circles) on a tkinter canvas

import tkinter as tk
from typing import Optional, Tuple

from src.services.proof_engine import ProofAnimation, ProofStep


# safe getter for segment endpoints just in case attribute names differ
def _seg_endpoints(seg) -> Tuple[object, object]:
    for a_attr, b_attr in (("start", "end"), ("p1", "p2"), ("a", "b")):
        if hasattr(seg, a_attr) and hasattr(seg, b_attr):
            return getattr(seg, a_attr), getattr(seg, b_attr)
    raise AttributeError("could not find segment endpoints")


class GeometryCanvas(tk.Canvas):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, bg="#141923", highlightthickness=0, width=780, height=540)
        self._animation: Optional[ProofAnimation] = None
        self._step_index: int = 0
        self._bounds: Tuple[float, float, float, float] = (-5.0, 5.0, -5.0, 5.0)
        self.bind("<Configure>", lambda _e: self.redraw())

    # load a new proof animation and compute a fixed camera box so it doesnt jump between steps
    def set_animation(self, animation: ProofAnimation, step_index: int = 0) -> None:
        self._animation = animation
        self._step_index = max(0, min(step_index, len(animation.steps) - 1))
        self._bounds = self._compute_bounds(animation)
        self.redraw()

    def set_step_index(self, step_index: int) -> None:
        if self._animation is None:
            return
        self._step_index = max(0, min(step_index, len(self._animation.steps) - 1))
        self.redraw()

    # scan all steps so circles and points stay nicely inside the view
    @staticmethod
    def _compute_bounds(animation: ProofAnimation) -> Tuple[float, float, float, float]:
        xs = []
        ys = []
        for st in animation.steps:
            for p in st.points:
                xs.append(p.x)
                ys.append(p.y)
            for c in st.circles:
                xs.extend([c.center.x - c.radius, c.center.x + c.radius])
                ys.extend([c.center.y - c.radius, c.center.y + c.radius])
        if not xs or not ys:
            return (-5.0, 5.0, -5.0, 5.0)
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        pad = max(max_x - min_x, max_y - min_y, 1.0) * 0.18
        return (min_x - pad, max_x + pad, min_y - pad, max_y + pad)

    def redraw(self) -> None:
        self.delete("all")
        if self._animation is None:
            return

        w = max(self.winfo_width(), 720)
        h = max(self.winfo_height(), 480)
        step: ProofStep = self._animation.steps[self._step_index]

        # top banner with proposition title and justification
        self.create_rectangle(14, 14, w - 14, 72, fill="#1c2333", outline="#2e3951", width=1.5)
        node = self._animation.node
        self.create_text(
            26, 32, anchor="w", fill="#e6edf7", font=("Helvetica", 13, "bold"),
            text=f"{node.node_id}: {node.title}   (Step {step.step_number} / {len(self._animation.steps)})",
        )
        self.create_text(
            26, 54, anchor="w", fill="#9fb0cc", font=("Helvetica", 10),
            text=f"{step.description}   [Justification: {step.justification}]",
        )

        # main drawing box
        bx0, by0, bx1, by1 = 14, 84, w - 14, h - 14
        self.create_rectangle(bx0, by0, bx1, by1, fill="#10151e", outline="#2e3951", width=1.5)

        min_x, max_x, min_y, max_y = self._bounds
        span_x = max(max_x - min_x, 1e-6)
        span_y = max(max_y - min_y, 1e-6)
        # use the same scale on x and y so circles stay round and not squished
        scale = min((bx1 - bx0 - 40) / span_x, (by1 - by0 - 40) / span_y)
        mid_wx = (min_x + max_x) / 2.0
        mid_wy = (min_y + max_y) / 2.0
        mid_px = (bx0 + bx1) / 2.0
        mid_py = (by0 + by1) / 2.0

        def to_px(wx: float, wy: float) -> Tuple[float, float]:
            return (mid_px + (wx - mid_wx) * scale, mid_py - (wy - mid_wy) * scale)

        # faint reference axes through origin
        ox, oy = to_px(0.0, 0.0)
        if bx0 < ox < bx1:
            self.create_line(ox, by0 + 4, ox, by1 - 4, fill="#1b2333", dash=(3, 4))
        if by0 < oy < by1:
            self.create_line(bx0 + 4, oy, bx1 - 4, oy, fill="#1b2333", dash=(3, 4))

        # draw construction circles first so segments stay visible on top
        for circ in step.circles:
            cx, cy = to_px(circ.center.x, circ.center.y)
            r_px = circ.radius * scale
            self.create_oval(
                cx - r_px, cy - r_px, cx + r_px, cy + r_px,
                outline="#4ea8de", width=1.6, dash=(5, 3),
            )

        # draw segments
        for seg in step.segments:
            p1, p2 = _seg_endpoints(seg)
            x1, y1 = to_px(p1.x, p1.y)
            x2, y2 = to_px(p2.x, p2.y)
            self.create_line(x1, y1, x2, y2, fill="#f4d35e", width=2.4)

        # draw labeled points
        for pt in step.points:
            px, py = to_px(pt.x, pt.y)
            self.create_oval(px - 4.5, py - 4.5, px + 4.5, py + 4.5, fill="#72efdd", outline="#ffffff", width=1.2)
            if pt.label:
                self.create_text(
                    px + 10, py - 10, anchor="w", fill="#ffffff",
                    font=("Helvetica", 11, "bold"), text=pt.label,
                )
