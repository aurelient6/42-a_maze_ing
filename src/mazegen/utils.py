def get_direction(pos1: tuple, pos2: tuple) -> str | None:
    """
    Determine the cardinal direction from one position to an adjacent position.

    Compares two adjacent cell coordinates and returns the direction
    of movement. Returns None if positions are not adjacent or identical.

    Args:
        pos1: Tuple (x, y) of starting position
        pos2: Tuple (x, y) of target position (must be adjacent)

    Returns:
        'north' if pos2 is directly above pos1
        'south' if pos2 is directly below pos1
        'east' if pos2 is directly right of pos1
        'west' if pos2 is directly left of pos1
        None if positions are not adjacent

    Example:
        - get_direction((0, 0), (1, 0))
        'east'
        - get_direction((5, 3), (5, 2))
        'north'
        - get_direction((0, 0), (2, 0))
        None  # Not adjacent
    """
    x1, y1 = pos1
    x2, y2 = pos2

    if x2 == x1 + 1:
        return 'east'
    elif x2 == x1 - 1:
        return 'west'
    elif y2 == y1 + 1:
        return 'south'
    elif y2 == y1 - 1:
        return 'north'
    else:
        return None
