import os
import random

from src.mazegen.generator import MazeGenerator
from src.mazegen.maze import Maze
from src.mazegen.output_file import output
from src.mazegen.solver import MazeSolver


RESET = "\033[0m"
BOLD = "\033[1m"
COLORS = {
    "amber": BOLD + "\033[38;2;255;140;20m",
    "cyan": BOLD + "\033[38;2;0;255;255m",
    "blue": BOLD + "\033[38;2;0;150;255m",
    "purple": BOLD + "\033[38;2;180;0;255m",
    "magenta": BOLD + "\033[38;2;255;0;220m",
    "red": BOLD + "\033[38;2;255;0;60m",
    "gold": BOLD + "\033[38;2;255;215;0m",
    "yellow": BOLD + "\033[38;2;255;255;0m",
    "green": BOLD + "\033[38;2;57;255;20m",
    "ice": BOLD + "\033[38;2;200;240;255m",
    "cream": BOLD + "\033[38;2;238;227;202m",
    "radioactive": BOLD + "\033[38;2;204;255;0m",
}
COLOR_ORDER = [
    "amber", "cyan", "blue", "purple", "magenta", "red",
    "gold", "yellow", "green", "ice", "cream", "radioactive",
    ]
PATH_COLOR = "radioactive"

"""
Junction character selection table, keyed by (up, right, down, left)
booleans telling whether a line segment is present in that direction.
"""
JUNCTION_CHARS = {
    (False, False, False, False): " ",
    (True, False, False, False): "┃",
    (False, True, False, False): "━",
    (True, True, False, False): "┗",
    (False, False, True, False): "┃",
    (True, False, True, False): "┃",
    (False, True, True, False): "┏",
    (True, True, True, False): "┣",
    (False, False, False, True): "━",
    (True, False, False, True): "┛",
    (False, True, False, True): "━",
    (True, True, False, True): "┻",
    (False, False, True, True): "┓",
    (True, False, True, True): "┫",
    (False, True, True, True): "┳",
    (True, True, True, True): "╋",
}


def v_wall(maze: Maze, col: int, row: int) -> bool:
    """
    Return whether a vertical wall exists at the given position.

    Args:
        col: Column of the wall junction, from 0 to width.
        row: Row of the cell, from 0 to height - 1.

    The left and right borders (col == 0 or col == width) are always
    walls.
    """
    if col == 0 or col == maze.width:
        return True
    return maze.cells[row][col - 1].walls["east"]


def h_wall(maze: Maze, col: int, row: int) -> bool:
    """
    Return whether a horizontal wall exists at the given position.

    Args:
        row: Row of the wall junction, from 0 to height.
        col: Column of the cell, from 0 to width - 1.

    The top and bottom borders (row == 0 or row == height) are
    always walls.
    """
    if row == 0 or row == maze.height:
        return True
    return maze.cells[row][col].walls["north"]


def junction_char(maze: Maze, col: int, row: int) -> str:
    up = row > 0 and v_wall(maze, col, row - 1)
    down = row < maze.height and v_wall(maze, col, row)
    left = col > 0 and h_wall(maze, col - 1, row)
    right = col < maze.width and h_wall(maze, col, row)
    return JUNCTION_CHARS[(up, right, down, left)]


def path_edges(
        maze: Maze,
    ) -> tuple[
    set[tuple[int, int]], set[tuple[int, int]], dict[tuple[int, int], set[str]]
        ]:
    """
    Compute the boundaries and cell sides touched by the solution path.

    The returned data can be used to draw the path as a continuous corridor.

    Returns:
        A tuple (v_edges, h_edges, touches) where:
            - v_edges
                        contains the (col, row)
                        coordinates of vertical
                        boundaries crossed by horizontal path segments.
            - h_edges
                    contains the (col, row) coordinates of horizontal
                    boundaries crossed by vertical path segments,
                    using the same indexing as v_wall and h_wall.
            - touches
                    maps each path cell to the set of sides touched by
                    its path segment: "north", "south",
                    "east" or "west".
    """
    v_edges: set[tuple[int, int]] = set()
    h_edges: set[tuple[int, int]] = set()
    touches: dict[tuple[int, int], set[str]] = {}

    x, y = maze.entry_coord
    for direction in maze.solution:
        touches.setdefault((x, y), set()).add(direction)
        if direction == "east":
            v_edges.add((x + 1, y))
            x += 1
            touches.setdefault((x, y), set()).add("west")
        elif direction == "west":
            v_edges.add((x, y))
            x -= 1
            touches.setdefault((x, y), set()).add("east")
        elif direction == "south":
            h_edges.add((x, y + 1))
            y += 1
            touches.setdefault((x, y), set()).add("north")
        elif direction == "north":
            h_edges.add((x, y))
            y -= 1
            touches.setdefault((x, y), set()).add("south")

    return v_edges, h_edges, touches


def interior(
    maze: Maze,
    x: int,
    y: int,
    show_path: bool,
    touches: dict[tuple[int, int], set[str]],
    pattern_cells: set[tuple[int, int]],
    pattern_color: str,
) -> str:
    """
    Arguments:
        maze (Maze): Maze to render.
        x (int): X-coordinate of the cell.
        y (int): Y-coordinate of the cell.
        show_path (bool): Whether to display the solution path.
        touches (dict[tuple[int, int], set[str]]):
                Path connections for each cell.
        pattern_cells (set[tuple[int, int]]): Coordinates of cells containing
            the pattern.
        pattern_color (str): Color used to display the pattern.

    Return:
        str: String representation of the interior of the specified cell.

    Exception:
        KeyError: If a path junction configuration is not found in
            JUNCTION_CHARS.
    """
    if (x, y) == maze.entry_coord:
        return " S "
    if (x, y) == maze.exit_coord:
        return " X "
    if (x, y) in pattern_cells:
        return COLORS.get(pattern_color, COLORS["yellow"]) + "███" + RESET
    if show_path and (x, y) in touches:
        sides = touches[(x, y)]
        up, down = "north" in sides, "south" in sides
        left, right = "west" in sides, "east" in sides
        center = JUNCTION_CHARS[(up, right, down, left)]
        left_pad = "━" if left else " "
        right_pad = "━" if right else " "
        return COLORS[PATH_COLOR] + left_pad + center + right_pad + RESET
    return "   "


def render(
            maze: Maze,
            show_path: bool,
            wall_color: str,
            pattern_color: str
        ) -> str:
    """
    Arguments:
        maze (Maze): Maze to render.
        show_path (bool): Whether to display the solution path.
        wall_color (str): Color used to display the maze walls.
        pattern_color (str): Color used to display the pattern.

    Return:
        str: Printable Unicode representation of the maze.

    Exception:
        KeyError: If a junction configuration or color is not found
            in the corresponding color or character mappings.
    """
    color = COLORS.get(wall_color, COLORS["amber"])
    pattern_cells = set(maze.pattern_42)

    if show_path and maze.solution:
        v_edges, h_edges, touches = path_edges(maze)
    else:
        v_edges, h_edges, touches = set(), set(), {}

    lines = []
    for row in range(maze.height + 1):
        junction_line = ""
        for col in range(maze.width):
            junction_line += color + junction_char(maze, col, row) + RESET
            if (col, row) in h_edges:
                junction_line += COLORS[PATH_COLOR] + " ┃ " + RESET
            elif h_wall(maze, col, row):
                junction_line += color + "━━━" + RESET
            else:
                junction_line += "   "
        junction_line += color + junction_char(maze, maze.width, row) + RESET
        lines.append(junction_line)

        if row < maze.height:
            cell_line = ""
            for col in range(maze.width):
                if (col, row) in v_edges:
                    cell_line += COLORS[PATH_COLOR] + "━" + RESET
                elif v_wall(maze, col, row):
                    cell_line += color + "┃" + RESET
                else:
                    cell_line += " "
                cell_line += interior(
                    maze,
                    col,
                    row,
                    show_path,
                    touches,
                    pattern_cells,
                    pattern_color
                )
            if (maze.width, row) in v_edges:
                cell_line += COLORS[PATH_COLOR] + "━" + RESET
            elif v_wall(maze, maze.width, row):
                cell_line += color + "┃" + RESET
            else:
                cell_line += " "
            lines.append(cell_line)

    return "\n".join(lines)


def clear_screen() -> None:
    """
    Arguments:
        None.

    Return:
        None.

    Exception:
        OSError: If the terminal clear command cannot be executed.
    """
    os.system("cls" if os.name == "nt" else "clear")


def regenerate(maze: Maze) -> Maze:
    """
    Arguments:
        maze (Maze): Maze whose parameters are used to generate a new maze.

    Return:
        Maze: Newly generated and solved maze.
    """
    if maze.seed is not None:
        # Seed provenant du config.txt
        new_seed = maze.seed
        config_seed = maze.seed
    else:
        # Aucun seed dans config.txt -> nouveau seed aléatoire
        new_seed = random.randint(0, 2**31 - 1)
        config_seed = None
    new_maze = Maze(
        width=maze.width,
        height=maze.height,
        entry_coord=maze.entry_coord,
        exit_coord=maze.exit_coord,
        perfect=maze.perfect,
        output_file=maze.output_file,
        seed=config_seed,
    )
    MazeGenerator(seed=new_seed).generate(new_maze)
    MazeSolver(new_maze).solve()
    output(new_maze)
    return new_maze


def run_interactive(maze: Maze) -> None:
    """
    Arguments:
        maze (Maze): Initial maze to display and interact with.

    Return:
        None.

    Exception:
        EOFError: If the input stream reaches the end of file.
        KeyboardInterrupt: If the user interrupts the interactive session.
        Exception: If regenerating the maze fails.
    """
    show_path = True
    wall_color_idx = 0
    pattern_color_idx = COLOR_ORDER.index("yellow")
    current = maze

    menu = (
        "\n[R] Regenerate\n[P] Show/Hide path\n[C] Wall colour\n"
        "[4] '42' colour\n[Q] Quit\n> "
    )

    while True:
        clear_screen()
        print(
            render(
                current,
                show_path,
                COLOR_ORDER[wall_color_idx],
                COLOR_ORDER[pattern_color_idx],
            )
        )
        print("=== A-maze-ing ===\n")
        print(
            f"Entry: {current.entry_coord}   Exit: {current.exit_coord}   "
            f"Perfect: {current.perfect}"
        )
        try:
            choice = input(menu).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            return

        if choice == "q":
            return
        if choice == "p":
            show_path = not show_path
        elif choice == "c":
            wall_color_idx = (wall_color_idx + 1) % len(COLOR_ORDER)
        elif choice == "4":
            pattern_color_idx = (pattern_color_idx + 1) % len(COLOR_ORDER)
        elif choice == "r":
            try:
                current = regenerate(current)
            except Exception as exc:
                print(f"Could not regenerate maze: {exc}")
                input("Press Enter to continue...")
