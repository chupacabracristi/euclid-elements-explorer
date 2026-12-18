# Euclid's Elements Explorer - Book I (Assignment 1)

Interactive Master/Detail desktop explorer for Book I of Euclid's *Elements*, built in Python 3.13. It models Euclidean straightedge-and-compass primitives from scratch, tracks logical dependencies in a directed acyclic graph (DAG), and animates geometric proofs step by step.

## Architecture

- `src/geometry_framework/` - pure Euclidean primitives (`Point2D`, `Segment`, `Line`, `Circle`, circle/line intersections) and the Book I `DependencyGraph` (topological ordering, ancestors, dependents).
- `src/validators/` - input validation layer for coordinates, distinct points, scale bounds (`0.5..20.0`), proof IDs, and step indices.
- `src/services/` - `ProofEngine` generating step-by-step geometric constructions with Euclidean justifications across 16 Book I nodes (`P1-P4`, `CN1`, `CN3`, `I.1-I.5`, `I.8-I.12`).
- `src/gui/` - Tkinter Master/Detail desktop interface with dependency tree, proof details panel, interactive canvas, and playback controls.
- `tests/` - unit and integration test suite with **100% statement coverage** across `geometry_framework`, `validators`, and `services`.
- `docs/api/` - auto-generated HTML API documentation (`pdoc`).
- `docs/USER_MANUAL.md` - walkthrough and usage guide.

## Installation & Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running the Application

```bash
python -m src.gui.main
```

## Running Tests & Coverage

```bash
pytest --cov=src/geometry_framework --cov=src/validators --cov=src/services --cov-report=term-missing
```

## Regenerating API Documentation

```bash
PYTHONPATH=. pdoc src -o docs/api
```
