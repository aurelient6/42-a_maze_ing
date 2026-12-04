*This project has been created as part of the 42 curriculum by xdanse, autavern*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator that creates random mazes with customizable parameters. The project supports two generation modes:

- **Perfect Mode**: Generates a maze with exactly one path between entrance and exit (no loops)
- **Pac-Man Mode**: Generates a playable maze with multiple routes and minimal dead-ends

If the maze is big enough, it contains a 42-pattern at the center of the maze

The generated mazes are encoded in hexadecimal format and include the shortest solution path from entrance to exit in a .txt file.

## Instructions

### Requirements

- Python 3 available on your system as `python3`
- `make`
### Installation

The project uses a Python virtual environment to keep dependencies isolated. To set it up and install the required tools (`flake8`, `mypy`, `build`), run:

```bash
make install
```

This will:
1. Create a virtual environment in `VENV/` (if it doesn't already exist), using `SYSTEM_PYTHON` (defaults to `python3`)
2. Upgrade `pip` inside the virtual environment
3. Install `flake8`, `mypy`, and `build`
You can override the system Python interpreter used to create the virtual environment:

```bash
make install SYSTEM_PYTHON=python3.11
```

### Configuration File Format

The configuration file uses `KEY=VALUE` format, one per line.

Lines starting with `#` are ignored.

**Mandatory keys:**
```python
WIDTH=20 # Maze width (number of cells)
HEIGHT=15 # Maze height (number of cells)
ENTRY=0,0 # Entry coordinates (x,y)
EXIT=19,14 # Exit coordinates (x,y)
OUTPUT_FILE=maze.txt # Output filename
PERFECT=True # Perfect maze (True) or Pac-Man mode (False)
```

When the maze is large enough to contain the centered 42 pattern, `ENTRY` and
`EXIT` must not be placed on one of its reserved cells.

For the field PERFECT, the parser authorize to put True/False, or 0/1, or yes/no

**Optional keys:**

This seed field is used to have the possibility to regenerate the same maze several times

```python
SEED=42 # Random seed for reproducibility
```
### Execution

```bash
make
```

This command will run the following line

```bash
python3 a_maze_ing.py config.txt
```

## Maze Generation Algorithm

### DFS (Depth-First Search)

**Why DFS?**
- Simple and efficient for generating perfect mazes
- Guarantees full connectivity with minimal code complexity
- Natural dead-end generation for perfect mode

**How it works:**
1. Start from entry point, mark as visited
2. From current cell, find all unvisited neighbors
3. If unvisited neighbors exist:
   - Choose one at random
   - Break the wall between them
   - Move to that neighbor and repeat step 2
4. If no unvisited neighbors (dead-end reached):
   - Backtrack to the previous cell (parent)
   - Try other neighbors or continue backtracking
5. Continue until all cells are visited

**For Pac-Man mode:** After DFS completes, randomly open additional closed walls to create loops and reduce dead-ends.

### BFS (Breadth-First Search)

Used for pathfinding (finding shortest solution):
1. Start from entry
2. Explore all neighbors level by level
3. Track parent of each visited cell
4. Reconstruct path from entry to exit

# `mazegen` — Reusable Maze Generator Module

A reusable rectangular maze generator (perfect mazes and Pac-Man-like boards), packaged as a standalone, importable Python module.

## Package Info

| | |
|---|---|
| **Name** | `mazegen` |
| **Version** | 1.0.0 |
| **Description** | A reusable rectangular maze generator (perfect mazes and Pac-Man-like boards) |
| **Requires** | Python >= 3.10 |
| **License** | MIT |
| **Authors** | Aurelien Taverniers, Xavier Danse |

## Installation

The module is defined by its own `pyproject.toml` (setuptools build backend) and lives under `src/mazegen`. From the directory containing `pyproject.toml`:

```bash
pip install .
```

For development (editable install, so local changes are picked up without reinstalling):

```bash
pip install -e .
```

To build a distributable wheel/sdist instead (e.g. to publish or share the package):

```bash
python3 -m build
```

This produces `dist/mazegen-1.0.0-py3-none-any.whl` and a matching `.tar.gz`, using the `build` requirement declared in `[build-system]`.

## Package Layout

```
pyproject.toml
src/
└── mazegen/
    ├── generator.py   # MazeGenerator class
    └── maze.py        # Maze class
```

`[tool.setuptools.packages.find]` looks under `src/` and includes any package matching `mazegen*`, so the installed import path is simply `mazegen`.

## Usage

```python
from mazegen.generator import MazeGenerator
from mazegen.maze import Maze

maze = Maze(
    width=20,
    height=15,
    entry_coord=(0, 0),
    exit_coord=(19, 14),
    perfect=True,
    output_file="maze.txt",
    seed=42
)

generator = MazeGenerator(seed=42)
generator.generate(maze)
```

### `Maze`

Holds the maze configuration and state.

| Parameter | Type | Description |
|---|---|---|
| `width` | `int` | Maze width, in cells |
| `height` | `int` | Maze height, in cells |
| `entry_coord` | `tuple[int, int]` | Entry cell coordinates `(x, y)` |
| `exit_coord` | `tuple[int, int]` | Exit cell coordinates `(x, y)` |
| `perfect` | `bool` | `True` for a perfect maze (single path, no loops), `False` for Pac-Man mode (loops, multiple routes, minimal dead-ends) |
| `output_file` | `str` | Filename the generated maze is written to |
| `seed` | `int` (optional) | Random seed, for reproducible generation |

### `MazeGenerator`

Runs the generation algorithm against a `Maze` instance.

| Method | Description |
|---|---|
| `MazeGenerator(seed=None)` | Create a generator, optionally seeded |
| `generate(maze)` | Generate the maze in place: DFS carves a perfect maze; in Pac-Man mode, additional walls are then randomly opened to introduce loops. Also computes the shortest entry→exit path via BFS. |

## Output

Generated mazes are encoded in hexadecimal format in `output_file`, along with the shortest solution path from entry to exit. If the maze is large enough, a 42-pattern is embedded at its center.

## Notes

- Since the module targets Python >= 3.10, no backport dependencies are required.
- The package ships no runtime dependencies beyond the standard library; `flake8`, `mypy`, and `build` are development-only tools (see the project's `Makefile`), not install-time requirements of `mazegen` itself.

## Team & Roles
| Member | Role |
|--------|------|
| xdanse | Architecture of the project, parsing, visualization |
| autavern | Maze generation, algorithms, output file |

**Project Management:**

To distribute the work, we created a to-do list and each team member chose the tasks they preferred. We were fortunate that our individual preferences aligned perfectly with the project's needs.

Xavier designed the project structure (folder and file organization). He then focused on configuration parsing and finished with the visualization module.

Aurelien took charge of maze generation, including the core algorithms (DFS, BFS) and output file generation in hexadecimal format.

**Planning initial**

First step was to make the configuration and his parser, to be sure that we have all informations to generate the maze

Then, we searched about the algorithms to use and choose the right ones

We implemented these algos and then, the maze was generated and resolved, but without assurance of result.

So, we started the visualization.

Finally, we made the reusable class with the pyproject.toml, the makefile, the license, the readme.md and the gitignore

## Resources

- https://www.datacamp.com/tutorial/depth-first-search-in-python
- https://www.youtube.com/watch?v=HZ5YTanv5QE

