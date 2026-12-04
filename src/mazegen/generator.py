import random

from .maze import Maze
from src.mazegen.utils import get_direction
from .pattern42 import pattern_42


class MazeGenerator:
    """
    Random maze generator.

    Modes:
    - Perfect: exactly one path between cells.
    - Pac-Man: multiple paths with very few dead-ends.
    """

    def __init__(self, seed: int | None = None) -> None:
        self.seed = seed

    def _break_wall(
        self,
        maze: Maze,
        pos1: tuple,
        pos2: tuple,
    ) -> None:
        """Opens a wall between two adjacent cells."""

        x1, y1 = pos1
        x2, y2 = pos2
        if x2 == x1 + 1:
            maze.cells[y1][x1].walls["east"] = False
            maze.cells[y2][x2].walls["west"] = False
        elif x2 == x1 - 1:
            maze.cells[y1][x1].walls["west"] = False
            maze.cells[y2][x2].walls["east"] = False
        elif y2 == y1 + 1:
            maze.cells[y1][x1].walls["south"] = False
            maze.cells[y2][x2].walls["north"] = False
        elif y2 == y1 - 1:
            maze.cells[y1][x1].walls["north"] = False
            maze.cells[y2][x2].walls["south"] = False

    def _close_wall(
        self,
        maze: Maze,
        pos1: tuple,
        pos2: tuple,
    ) -> None:
        """Closes a wall between two adjacent cells."""

        x1, y1 = pos1
        x2, y2 = pos2
        if x2 == x1 + 1:
            maze.cells[y1][x1].walls["east"] = True
            maze.cells[y2][x2].walls["west"] = True
        elif x2 == x1 - 1:
            maze.cells[y1][x1].walls["west"] = True
            maze.cells[y2][x2].walls["east"] = True
        elif y2 == y1 + 1:
            maze.cells[y1][x1].walls["south"] = True
            maze.cells[y2][x2].walls["north"] = True
        elif y2 == y1 - 1:
            maze.cells[y1][x1].walls["north"] = True
            maze.cells[y2][x2].walls["south"] = True

    def _is_valid(self, pos: tuple[int, int], maze: Maze) -> bool:
        """Checks whether a position is inside the maze."""
        x, y = pos
        return 0 <= x < maze.width and 0 <= y < maze.height

    def _get_neighbours(self, pos: tuple, maze: Maze) -> list[tuple]:
        """Returns all valid neighbouring cells."""

        x, y = pos
        neighbours = [
            (x, y - 1),
            (x, y + 1),
            (x - 1, y),
            (x + 1, y),
        ]
        return [
            neighbour
            for neighbour in neighbours
            if self._is_valid(neighbour, maze)
        ]

    def _get_walkable_neighbours(
        self,
        pos: tuple,
        maze: Maze,
    ) -> list[tuple]:
        """
            Returns neighbouring cells
            that can be reached without crossing a wall.
        """

        x, y = pos
        cell = maze.cells[y][x]

        neighbours = []

        if not cell.walls["north"] and y > 0:
            neighbours.append((x, y - 1))
        if not cell.walls["south"] and y < maze.height - 1:
            neighbours.append((x, y + 1))
        if not cell.walls["west"] and x > 0:
            neighbours.append((x - 1, y))
        if not cell.walls["east"] and x < maze.width - 1:
            neighbours.append((x + 1, y))

        return neighbours

    def _is_pattern42_cell(self, maze: Maze, pos: tuple) -> bool:
        """Checks whether a cell belongs to the pattern 42."""
        return pos in maze.pattern_42

    def _count_open_neighbours(
        self,
        maze: Maze,
        pos: tuple,
    ) -> int:
        """Counts the number of open paths from a cell."""
        return len(self._get_walkable_neighbours(pos, maze))

    def _is_dead_end(self, maze: Maze, pos: tuple) -> bool:
        """
        A dead-end has exactly one open path.

        Cells belonging to pattern 42 are not considered dead-ends.
        """
        if self._is_pattern42_cell(maze, pos):
            return False
        return self._count_open_neighbours(maze, pos) == 1

    def _get_dead_ends(self, maze: Maze) -> list[tuple]:
        """Returns all dead-ends in the maze."""

        dead_ends = []
        for y in range(maze.height):
            for x in range(maze.width):
                pos = (x, y)
                if self._is_dead_end(maze, pos):
                    dead_ends.append(pos)
        return dead_ends

    def _dfs(self, maze: Maze, visited: set) -> None:
        """
        Generates the main structure using DFS.

        Cells belonging to pattern 42 are considered already visited.
        """

        stack = []
        position = maze.entry_coord
        if position in maze.pattern_42:
            for y in range(maze.height):
                for x in range(maze.width):
                    if (x, y) not in maze.pattern_42:
                        position = (x, y)
                        break
                else:
                    continue
                break

        stack.append(position)
        visited.add(position)

        while stack:
            current_pos = stack[-1]
            neighbours = self._get_neighbours(
                current_pos,
                maze,
            )
            valid_neighbours = [
                neighbour
                for neighbour in neighbours
                if neighbour not in visited
                and neighbour not in maze.pattern_42
            ]

            if valid_neighbours:
                next_pos = random.choice(valid_neighbours)
                self._break_wall(
                    maze,
                    current_pos,
                    next_pos,
                )
                visited.add(next_pos)
                stack.append(next_pos)
            else:
                stack.pop()

    def _add_random_loops(self, maze: Maze) -> None:
        """
        Adds a few random loops.

        This phase is intentionally lightweight.
        Dead-end reduction is handled separately.
        """

        candidates = []
        for y in range(maze.height):
            for x in range(maze.width):
                current = (x, y)
                if current in maze.pattern_42:
                    continue

                for neighbour in self._get_neighbours(current, maze):
                    if neighbour in maze.pattern_42:
                        continue
                    direction = get_direction(current, neighbour)
                    if (
                        direction
                        and maze.cells[y][x].walls[direction]
                    ):
                        if current < neighbour:
                            candidates.append(
                                (current, neighbour)
                            )

        random.shuffle(candidates)
        for pos1, pos2 in candidates:
            if random.random() < 0.05:
                self._break_wall(maze, pos1, pos2)

    def _remove_dead_ends(
        self,
        maze: Maze,
        max_dead_ends: int = 2,
    ) -> None:
        """
        Reduces the number of dead-ends until the requested limit is reached.

        A dead-end is selected and a wall is opened towards a neighbouring
        cell. This progressively transforms dead-ends into alternative paths.
        """

        max_iterations = maze.width * maze.height * 4
        iterations = 0

        while iterations < max_iterations:
            iterations += 1
            dead_ends = self._get_dead_ends(maze)
            if len(dead_ends) <= max_dead_ends:
                return
            random.shuffle(dead_ends)
            changed = False

            for dead_end in dead_ends:
                if dead_end in maze.pattern_42:
                    continue

                neighbours = self._get_neighbours(
                    dead_end,
                    maze,
                )

                candidates = []
                for neighbour in neighbours:
                    if neighbour in maze.pattern_42:
                        continue
                    direction = get_direction(
                        dead_end,
                        neighbour,
                    )

                    if not direction:
                        continue
                    x, y = dead_end
                    if maze.cells[y][x].walls[direction]:
                        candidates.append(neighbour)

                if not candidates:
                    continue

                good_candidates = [
                    candidate
                    for candidate in candidates
                    if self._count_open_neighbours(
                        maze,
                        candidate,
                    ) >= 2
                ]
                if good_candidates:
                    candidates = good_candidates
                target = random.choice(candidates)
                self._break_wall(
                    maze,
                    dead_end,
                    target,
                )
                changed = True
                current_dead_ends = self._get_dead_ends(maze)
                if len(current_dead_ends) <= max_dead_ends:
                    return
                break

            if not changed:
                return

    def _has_3x3_open_area(self, maze: Maze) -> bool:
        """
        Checks whether the maze has any 3x3 completely open area.

        Scans the entire maze for 3x3 regions where all cells have
        all walls open (no internal walls).

        Args:
            maze: The Maze object to check

        Returns:
            True if any 3x3 open area exists, False otherwise
        """
        for y in range(maze.height - 2):
            for x in range(maze.width - 2):
                if self._is_open_3x3(maze, x, y):
                    return True
        return False

    def _is_open_3x3(self, maze: Maze, x: int, y: int) -> bool:
        """
        Checks whether a 3x3 area starting at (x,y) is completely open.

        A 3x3 area is considered "open" if all 9 cells have all their
        internal walls removed (all wall values are False).

        Args:
            maze: The Maze object to check
            x: X coordinate of top-left cell of 3x3 area
            y: Y coordinate of top-left cell of 3x3 area

        Returns:
            True if all cells in the 3x3 area are completely open
        """
        for dy in range(3):
            for dx in range(3):
                cell = maze.cells[y + dy][x + dx]
                if (cell.walls['north'] or cell.walls['east'] or
                        cell.walls['south'] or cell.walls['west']):
                    return False
        return True

    def _fix_3x3_open_areas(self, maze: Maze) -> None:
        """
        Closes at least one wall in every 3x3 open area.

        Scans the maze and for each completely open 3x3 area,
        randomly selects a cell and closes one of its walls.

        Args:
            maze: The Maze object to modify
        """
        for y in range(maze.height - 2):
            for x in range(maze.width - 2):
                if self._is_open_3x3(maze, x, y):
                    rand_dx = random.randint(0, 2)
                    rand_dy = random.randint(0, 2)

                    cell_x = x + rand_dx
                    cell_y = y + rand_dy
                    cell = maze.cells[cell_y][cell_x]

                    open_walls = [
                        direction for direction
                        in ['north', 'east', 'south', 'west']
                        if not cell.walls[direction]
                    ]

                    if open_walls:
                        wall_to_close = random.choice(open_walls)
                        cell.walls[wall_to_close] = True

    def generate(self, maze: Maze) -> None:
        """
        Generates the complete maze.

        For Pac-Man mode:
        - DFS to create the structure;
        - add loops;
        - targeted dead-end reduction;
        - fix 3x3 areas.
        """

        if self.seed is not None:
            random.seed(self.seed)
        pattern_42(maze)
        visited = set()
        if maze.pattern_42:
            visited.update(maze.pattern_42)
        self._dfs(maze, visited)
        if not maze.perfect:
            self._add_random_loops(maze)

            self._remove_dead_ends(
                maze,
                max_dead_ends=2,
            )

            self._remove_dead_ends(
                maze,
                max_dead_ends=2,
            )

        while self._has_3x3_open_area(maze):
            self._fix_3x3_open_areas(maze)
