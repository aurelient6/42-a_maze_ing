from .maze import Maze


def _cell_to_hex(maze: Maze, x: int, y: int) -> str:
    """
    Convert a cell's wall configuration to hexadecimal.

    Each wall is encoded as a bit (1 = closed, 0 = open):
    - Bit 0 (LSB): North wall
    - Bit 1: East wall
    - Bit 2: South wall
    - Bit 3 (MSB): West wall

    Example: 1010 (binary) = A (hex) means east and west walls are closed.

    Args:
        maze: The Maze object containing cells
        x: X coordinate of the cell
        y: Y coordinate of the cell

    Returns:
        Single hexadecimal digit (0-F) representing the cell's walls
    """
    cell = maze.cells[y][x]
    value = 0
    if cell.walls['north']:
        value |= 1 << 0
    if cell.walls['east']:
        value |= 1 << 1
    if cell.walls['south']:
        value |= 1 << 2
    if cell.walls['west']:
        value |= 1 << 3

    return hex(value)[2:].upper()


def output(maze: Maze) -> None:
    """
    Write maze to output file in hexadecimal format.

    File format:
    - Hexadecimal grid: one row per line, each cell as hex digit (0-F)
    - Empty line
    - Entry coordinates: x,y
    - Exit coordinates: x,y
    - Solution path: consecutive directions (N/E/S/W)

    Example output:
        B93953D513955153D153
        AAAABC53AC6956BC3E92
        ...

        0,0
        19,14
        SSENNESSENNEESEESSWWNWSSWWN...

    Args:
        maze: The Maze object with generated structure and solution

    Raises:
        IOError: If file cannot be written
    """
    with open(maze.output_file, "w") as f:
        for y in range(maze.height):
            line = ""
            for x in range(maze.width):
                hex_value = _cell_to_hex(maze, x, y)
                line += hex_value
            f.write(line + "\n")

        f.write("\n")

        entry = (
            f"{maze.entry_coord[0]},{maze.entry_coord[1]}\n"
        )
        exit_pt = (
            f"{maze.exit_coord[0]},{maze.exit_coord[1]}\n"
        )
        f.write(entry)
        f.write(exit_pt)

        for solution in maze.solution:
            f.write(solution[0].capitalize())
