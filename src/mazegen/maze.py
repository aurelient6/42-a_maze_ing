class Cell:
    """
    Represents a single cell in the maze.

    Each cell has four walls (north, east, south, west) that can be
    opened or closed. True = wall closed, False = wall open (passage).

    Attributes:
        x: X coordinate of the cell
        y: Y coordinate of the cell
        walls: Dictionary mapping directions to wall states
    """
    def __init__(self, x: int, y: int) -> None:
        """
        Initialize a cell with all walls closed.

        Args:
            x: X coordinate in the maze grid
            y: Y coordinate in the maze grid
        """
        self.x = x
        self.y = y
        self.walls: dict[str, bool] = {
            "north": True,
            "east": True,
            "south": True,
            "west": True
        }


class Maze:
    """
    Represents the complete maze structure and metadata.

    The maze is a 2D grid of Cell objects. Initially all walls are closed.
    The maze generator will open walls to create passages.

    Attributes:
        width: Number of cells horizontally
        height: Number of cells vertically
        entry_coord: Tuple (x, y) of maze entrance
        exit_coord: Tuple (x, y) of maze exit
        perfect: True for perfect maze (single path), False for Pac-Man mode
        output_file: Filename for hexadecimal output
        seed: Random seed for reproducible generation (optional)
        cells: 2D grid of Cell objects [y][x]
        pattern_42: List of cells reserved for "42" pattern(empty if too small)
        solution: List of directions (N, E, S, W) from entry to exit
    """
    def __init__(
        self,
        width: int,
        height: int,
        entry_coord: tuple[int, int],
        exit_coord: tuple[int, int],
        perfect: bool,
        output_file: str,
        seed: int | None = None
    ) -> None:
        """
        Initialize a maze with all walls closed.

        Args:
            width: Number of cells horizontally (must be > 0)
            height: Number of cells vertically (must be > 0)
            entry_coord: Starting position (x, y)
            exit_coord: Exit position (x, y)
            perfect: Generation mode - True for single path, False for Pac-Man
            output_file: Output filename for hexadecimal representation
            seed: Optional seed for random number generator (default: None)
        """
        self.width = width
        self.height = height
        self.entry_coord = entry_coord
        self.exit_coord = exit_coord
        self.perfect = perfect
        self.output_file = output_file
        self.seed = seed

        self.cells = [
            [Cell(x, y) for x in range(width)] for y in range(height)
        ]
        self.pattern_42: list[tuple[int, int]] = []
        self.solution: list[str] = []
