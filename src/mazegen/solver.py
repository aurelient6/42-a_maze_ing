from .maze import Maze
from collections import deque
from .utils import get_direction


class MazeSolver:
    """
    Finds the shortest path through a generated maze.

    Uses Breadth-First Search (BFS) to find the shortest solution
    from entry point to exit point. Results are stored as a sequence
    of cardinal directions (N, E, S, W).

    Attributes:
        maze: The Maze object to solve
    """
    def __init__(self, maze: Maze) -> None:
        """
        Initialize the maze solver.

        Args:
            maze: The Maze object with generated structure
        """
        self.maze = maze

    def solve(self) -> None:
        """
        Find and store the shortest path through the maze.

        Computes the shortest path from entry_coord to exit_coord
        using BFS algorithm. The solution is stored in maze.solution
        as a list of direction strings.

        Raises:
            Exception: If no path exists from entry to exit
        """
        path = self._bfs(self.maze)
        self.maze.solution = path

    def _reconstruct_path(
        self,
        parent: dict[tuple[int, int], tuple[int, int]],
        maze: Maze
    ) -> list[str]:
        """
        Reconstruct the path from entry to exit using parent pointers.

        Starting from exit, follows parent pointers back to entry,
        converting each step to a cardinal direction (N/E/S/W).
        The path is reversed to get entry→exit order.

        Args:
            parent: Mapping from each cell to its predecessor in BFS
            maze: The Maze object containing entry and exit coordinates

        Returns:
            List of direction strings
            (each element is a single letter: N/E/S/W)
        """
        path: list[str] = []
        current = maze.exit_coord
        while current != maze.entry_coord:
            previous = parent[current]
            direction = get_direction(previous, current)
            if direction:
                path.append(direction)
            current = previous
        path.reverse()
        return path

    def _bfs(self, maze: Maze) -> list[str]:
        """
        Breadth-First Search to find shortest path.

        Explores the maze level-by-level from entry point, maintaining
        parent pointers to reconstruct the path when exit is found.
        Only moves through open passages (walls with value False).

        Algorithm:
        1. Start from entry point in queue
        2. For each cell, check all 4 neighbors
        3. Visit unvisited neighbors with open walls
        4. When exit is reached, reconstruct and return path

        Args:
            maze: The Maze object with generated structure

        Returns:
            List of direction strings representing shortest path

        Raises:
            Exception: If no path exists from entry to exit
                      (should not occur with valid maze)
        """
        queue: deque[tuple[int, int]] = deque()
        visited = set()
        parent = {}
        current_pos = maze.entry_coord
        queue.append(current_pos)
        visited.add(current_pos)
        while queue:
            current_pos = queue.popleft()

            north = (current_pos[0], current_pos[1] - 1)
            south = (current_pos[0], current_pos[1] + 1)
            west = (current_pos[0] - 1, current_pos[1])
            east = (current_pos[0] + 1, current_pos[1])

            neighbour = [north, south, west, east]
            valid_neighbour = []

            for neigh in neighbour:
                if neigh not in visited:
                    direction = get_direction(current_pos, neigh)
                    if direction:
                        x, y = current_pos
                        cell = maze.cells[y][x]
                        if cell.walls[direction] is False:
                            valid_neighbour.append(neigh)

            for neigh in valid_neighbour:
                queue.append(neigh)
                visited.add(neigh)
                parent[neigh] = current_pos
                if neigh == maze.exit_coord:
                    return self._reconstruct_path(parent, maze)
        raise Exception("No path found from entry to exit")
