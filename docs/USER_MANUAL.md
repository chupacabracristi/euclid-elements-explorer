# User Manual - Euclid's Elements Explorer

## 1. Launching the Application

Activate the virtual environment and start the GUI from the project root:

```bash
source .venv/bin/activate
python -m src.gui.main
```

## 2. Master / Detail Interface

1. **Left Master Panel:**
   - **Book I Dependency Tree:** Grouped into *Postulates* (`P1-P4`), *Common Notions* (`CN1`, `CN3`), and *Book I Propositions* (`I.1-I.12`). Clicking any item loads its construction in the detail view.
   - **Proof Details & Dependencies:** Shows the Euclidean statement, transitive prerequisites (*Depends on*), and downstream results (*Used by*).
   - **Construction Scale (`0.5 - 20.0`):** Adjusts the geometric scale factor and validates input through `GeometryValidator`.

2. **Right Detail Panel:**
   - **Canvas:** Renders construction circles (dashed), segments, labeled intersection points, and the active step justification banner.
   - **Playback Controls:** `|< First`, `< Prev`, `Play Animation / Pause`, `Next >`, and `Last >|` step through the construction.

## 3. Recommended Walkthroughs

- **Proposition I.1 (Equilateral Triangle):** Select `I.1` and press *Play Animation* to watch both compass circles intersect at `C` and form an equilateral triangle.
- **Proposition I.2 (Copy Segment):** Select `I.2` and step through to observe how it builds directly on `I.1`, `P2`, `P3`, and `CN3`.
- **Proposition I.12 (Drop Perpendicular):** Select `I.12` to see how bisecting the chord `DE` (`I.10`) yields the perpendicular `CM`.
- **Input Validation:** Enter `-3` or `abc` into *Construction Scale* and click *Apply / Validate* to trigger the validation warning dialog safely.
