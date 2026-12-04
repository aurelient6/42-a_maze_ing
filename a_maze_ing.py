import sys
from src.render.config_parser import parse_config
from src.mazegen.maze import Maze
from src.mazegen.generator import MazeGenerator
from src.mazegen.solver import MazeSolver
from src.render.errors import ConfigError
from src.mazegen.output_file import output
from src.render import run_interactive


def amazeing() -> None:
    """
    Main entry point for the maze generation program.

    Orchestrates the complete workflow:
    1. Parses configuration file from command line argument
    2. Creates a Maze object with configuration parameters
    3. Generates the maze structure using DFS algorithm
    4. Solves the maze using BFS to find shortest path
    5. Writes the result to output file in hexadecimal format

    Raises:
        SystemExit: If incorrect number of arguments or config parsing fails
    """
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing <file>")
        sys.exit(1)

    config_path = sys.argv[1]
    try:
        app_config = parse_config(config_path)
    except ConfigError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    maze = Maze(
        width=app_config.width,
        height=app_config.height,
        entry_coord=app_config.entry,
        exit_coord=app_config.exit,
        perfect=app_config.perfect,
        output_file=app_config.output_file,
        seed=app_config.seed
    )
    generator = MazeGenerator(seed=maze.seed)
    generator.generate(maze)

    solver = MazeSolver(maze)
    solver.solve()

    output(maze)

    run_interactive(maze)


if __name__ == "__main__":
    amazeing()
