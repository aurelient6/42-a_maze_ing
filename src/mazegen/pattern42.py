from .maze import Maze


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
    if maze.height < 7 or maze.width < 9:
        return

    if maze.width % 2 == 1:
        mid_x = (maze.width - 1) // 2
    else:
        mid_x = maze.width // 2 - 1

    if maze.height % 2 == 1:
        mid_y = (maze.height - 1) // 2
    else:
        mid_y = maze.height // 2 - 1

    pattern = []
    pattern = [
        (mid_x - 1, mid_y), (mid_x - 2, mid_y), (mid_x - 3, mid_y),
        (mid_x - 3, mid_y - 1), (mid_x - 3, mid_y - 2),
        (mid_x - 1, mid_y + 1), (mid_x - 1, mid_y + 2),
        (mid_x + 1, mid_y), (mid_x + 2, mid_y), (mid_x + 3, mid_y),
        (mid_x + 3, mid_y - 1), (mid_x + 3, mid_y - 2),
        (mid_x + 2, mid_y - 2), (mid_x + 1, mid_y - 2),
        (mid_x + 1, mid_y + 1), (mid_x + 1, mid_y + 2),
        (mid_x + 2, mid_y + 2), (mid_x + 3, mid_y + 2),
    ]

    maze.pattern_42 = pattern
