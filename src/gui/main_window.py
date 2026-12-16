# master detail desktop window for exploring euclids elements book 1

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional, Set

from src.gui.canvas_widget import GeometryCanvas
from src.services.proof_engine import ProofAnimation, ProofEngine
from src.validators.geometry_validator import GeometryValidationError


class MainWindow(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Euclid's Elements Explorer — Book I (Master / Detail)")
        self.geometry("1220x680")
        self.minsize(1020, 560)

        self._engine = ProofEngine()
        self._node_ids: Set[str] = {n.node_id for n in self._engine.list_nodes()}
        self._selected_id: str = "I.1"
        self._current_anim: Optional[ProofAnimation] = None
        self._step_idx: int = 0
        self._play_job: Optional[str] = None

        self._build_ui()
        self._populate_tree()
        self._select_node("I.1")

        # pop window in front on macos
        self.lift()
        self.attributes("-topmost", True)
        self.after(200, lambda: self.attributes("-topmost", False))

    def _build_ui(self) -> None:
        root_frame = ttk.Frame(self, padding=10)
        root_frame.pack(fill=tk.BOTH, expand=True)

        # left master pane
        left = ttk.Frame(root_frame, width=350)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left.pack_propagate(False)

        tree_box = ttk.LabelFrame(left, text="Book I Dependency Tree (Master)", padding=6)
        tree_box.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        self._tree = ttk.Treeview(tree_box, show="tree", selectmode="browse")
        scroll = ttk.Scrollbar(tree_box, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=scroll.set)
        self._tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self._tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        # info box showing statement, prerequisites and dependents
        info_box = ttk.LabelFrame(left, text="Proof Details & Dependencies", padding=8)
        info_box.pack(fill=tk.X, pady=(0, 8))

        self._stmt_var = tk.StringVar(value="")
        ttk.Label(info_box, textvariable=self._stmt_var, wraplength=315, justify=tk.LEFT).pack(anchor="w", pady=(0, 6))

        self._prereq_var = tk.StringVar(value="")
        ttk.Label(info_box, textvariable=self._prereq_var, wraplength=315, justify=tk.LEFT).pack(anchor="w", pady=2)

        self._dep_var = tk.StringVar(value="")
        ttk.Label(info_box, textvariable=self._dep_var, wraplength=315, justify=tk.LEFT).pack(anchor="w", pady=2)

        # scale control so user can resize or test validation errors
        scale_box = ttk.LabelFrame(left, text="Construction Scale (0.5 - 20.0)", padding=8)
        scale_box.pack(fill=tk.X)

        row = ttk.Frame(scale_box)
        row.pack(fill=tk.X)
        self._scale_var = tk.StringVar(value="4.0")
        entry = ttk.Entry(row, textvariable=self._scale_var, width=12)
        entry.pack(side=tk.LEFT, padx=(0, 8))
        entry.bind("<Return>", lambda _e: self._load_proof())
        ttk.Button(row, text="Apply / Validate", command=self._load_proof).pack(side=tk.LEFT, fill=tk.X, expand=True)

        # right detail pane
        right = ttk.Frame(root_frame)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self._canvas = GeometryCanvas(right)
        self._canvas.pack(fill=tk.BOTH, expand=True)

        # playback toolbar under the canvas
        bar = ttk.Frame(right, padding=(0, 8, 0, 0))
        bar.pack(fill=tk.X)

        ttk.Button(bar, text="|< First", command=self._first_step).pack(side=tk.LEFT, padx=2)
        ttk.Button(bar, text="< Prev", command=self._prev_step).pack(side=tk.LEFT, padx=2)
        self._play_btn = ttk.Button(bar, text="Play Animation", command=self._toggle_play)
        self._play_btn.pack(side=tk.LEFT, padx=6)
        ttk.Button(bar, text="Next >", command=self._next_step).pack(side=tk.LEFT, padx=2)
        ttk.Button(bar, text="Last >|", command=self._last_step).pack(side=tk.LEFT, padx=2)

        self._step_lbl = tk.StringVar(value="Step 0 / 0")
        ttk.Label(bar, textvariable=self._step_lbl).pack(side=tk.RIGHT, padx=6)

    # fill the master tree grouped by category
    def _populate_tree(self) -> None:
        groups = {
            "Postulate": self._tree.insert("", "end", iid="grp_Postulate", text="Postulates", open=True),
            "Common Notion": self._tree.insert("", "end", iid="grp_CommonNotion", text="Common Notions", open=True),
            "Proposition": self._tree.insert("", "end", iid="grp_Proposition", text="Book I Propositions", open=True),
        }
        for node in self._engine.list_nodes():
            parent = groups[node.category]
            self._tree.insert(parent, "end", iid=node.node_id, text=f"{node.node_id} — {node.title}")

    def _select_node(self, node_id: str) -> None:
        if node_id in self._node_ids:
            self._tree.selection_set(node_id)
            self._tree.see(node_id)
            self._selected_id = node_id
            self._load_proof()

    def _on_tree_select(self, _event: object) -> None:
        sel = self._tree.selection()
        if not sel:
            return
        nid = sel[0]
        if nid not in self._node_ids:
            return
        self._selected_id = nid
        self._load_proof()

    def _load_proof(self) -> None:
        self._stop_play()
        try:
            anim = self._engine.build_proof(self._selected_id, scale=self._scale_var.get())
        except GeometryValidationError as exc:
            messagebox.showwarning("Invalid Parameter", str(exc))
            return

        self._current_anim = anim
        self._step_idx = 0

        # update dependency details in master panel
        prereqs = [n.node_id for n in self._engine.get_prerequisites(self._selected_id)]
        deps = [n.node_id for n in self._engine.get_dependents(self._selected_id)]
        self._stmt_var.set(f"Statement: {anim.node.statement}")
        self._prereq_var.set("Depends on: " + (", ".join(prereqs) if prereqs else "None (Axiom / Root)"))
        self._dep_var.set("Used by: " + (", ".join(deps) if deps else "None in current set"))

        self._canvas.set_animation(anim, self._step_idx)
        self._update_step_label()

    def _update_step_label(self) -> None:
        if self._current_anim is None:
            return
        total = len(self._current_anim.steps)
        self._step_lbl.set(f"Step {self._step_idx + 1} / {total}")

    def _show_step(self, idx: int) -> None:
        if self._current_anim is None:
            return
        total = len(self._current_anim.steps)
        self._step_idx = max(0, min(idx, total - 1))
        self._canvas.set_step_index(self._step_idx)
        self._update_step_label()

    def _first_step(self) -> None:
        self._stop_play()
        self._show_step(0)

    def _prev_step(self) -> None:
        self._stop_play()
        self._show_step(self._step_idx - 1)

    def _next_step(self) -> None:
        self._stop_play()
        self._show_step(self._step_idx + 1)

    def _last_step(self) -> None:
        self._stop_play()
        if self._current_anim is not None:
            self._show_step(len(self._current_anim.steps) - 1)

    def _stop_play(self) -> None:
        if self._play_job is not None:
            self.after_cancel(self._play_job)
            self._play_job = None
        self._play_btn.config(text="Play Animation")

    def _toggle_play(self) -> None:
        if self._current_anim is None:
            return
        if self._play_job is not None:
            self._stop_play()
            return
        # restart from step 1 if we were already at the end
        if self._step_idx >= len(self._current_anim.steps) - 1:
            self._show_step(0)
        self._play_btn.config(text="Pause")
        self._play_job = self.after(1100, self._tick_play)

    def _tick_play(self) -> None:
        if self._current_anim is None:
            self._stop_play()
            return
        if self._step_idx < len(self._current_anim.steps) - 1:
            self._show_step(self._step_idx + 1)
            self._play_job = self.after(1100, self._tick_play)
        else:
            self._stop_play()
