from .maze import Maze


def get_pattern_42_cells(width: int, height: int) -> list[tuple[int, int]]:
    """Return the cells reserved for the centered 42 pattern."""
    if height < 7 or width < 9:
        return []

    if width % 2 == 1:
        mid_x = (width - 1) // 2
    else:
        mid_x = width // 2 - 1

    if height % 2 == 1:
        mid_y = (height - 1) // 2
    else:
        mid_y = height // 2 - 1

    return [
        (mid_x - 1, mid_y), (mid_x - 2, mid_y), (mid_x - 3, mid_y),
        (mid_x - 3, mid_y - 1), (mid_x - 3, mid_y - 2),
        (mid_x - 1, mid_y + 1), (mid_x - 1, mid_y + 2),
        (mid_x + 1, mid_y), (mid_x + 2, mid_y), (mid_x + 3, mid_y),
        (mid_x + 3, mid_y - 1), (mid_x + 3, mid_y - 2),
        (mid_x + 2, mid_y - 2), (mid_x + 1, mid_y - 2),
        (mid_x + 1, mid_y + 1), (mid_x + 1, mid_y + 2),
        (mid_x + 2, mid_y + 2), (mid_x + 3, mid_y + 2),
    ]


def pattern_42(maze: Maze) -> None:
    """
    Reserve cells for the "42" pattern in the maze.

    Creates a visual "42" pattern using fully-closed cells at the center
    of the maze. These cells are marked as reserved before maze generation
    so DFS will avoid them, keeping them completely enclosed.

    Minimum maze dimensions required: 9×7
    - Pattern size: 7 cells wide × 6 cells tall
    - With 1-cell margin: 9 cells wide × 8 cells tall (actual min: 9×7)

    If maze is too small, no pattern is added.

    Args:
        maze: The Maze object. Modified in-place by adding to pattern_42 list.
              If maze is too small, no modification occurs.
    """
    maze.pattern_42 = get_pattern_42_cells(maze.width, maze.height)
