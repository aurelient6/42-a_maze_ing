"""parsing and validation of the congif file"""
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from .errors import ConfigError
from src.mazegen.pattern42 import get_pattern_42_cells

MANDATORY_KEYS = {"WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"}
TRUE_VALUES = {"yes", "1", "true", "on"}
FALSE_VALUES = {"no", "0", "false", "off"}


@dataclass(frozen=True)
class Appconfig:
    """
    data class is a class wich its attributes can't change
    """
    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: Optional[int] = None


def check_mandatory_keys(raw: dict[str, str]) -> None:
    missing = [key for key in MANDATORY_KEYS if key not in raw]
    if missing:
        raise ConfigError(f"Missing mandatory key(s): {', '.join(missing)}")


def parse_int(raw: dict[str, str], key: str) -> int:
    """
    Parse the value of (key) as an integer.

    Args:
        raw: Dictionary of raw KEY -> VALUE pairs.
        key: The key whose value should be converted to int.

    Returns:
        The parsed integer value.

    Raises:
        ConfigError: If the value is not a valid integer.
    """
    value = raw[key]
    try:
        return int(value)
    except ValueError as e:
        raise ConfigError(
            f"error: {key} must be an integer, got '{value}'"
        ) from e


def parse_positive_int(raw: dict[str, str], key: str) -> int:
    """
    Parse the value of (key) as a strictly positive integer.

    Args:
        raw: Dictionary of raw KEY -> VALUE pairs.
        key: The key whose value should be converted and checked.

    Returns:
        The parsed integer value, guaranteed to be > 0.

    Raises:
        ConfigError: If the value is not an integer, or is <= 0.
    """
    value = parse_int(raw, key)
    if value <= 0:
        raise ConfigError(f"{key} must be a postive integer: got {value}")
    return value


def parse_coordinates(raw: dict[str, str], key: str) -> tuple[int, int]:
    """
    Parse the value of (key) as an (x, y) coordinate pair.

    Expects a value formatted as "x,y" where both parts are
    non-negative integers.

    Args:
        raw: Dictionary of raw KEY -> VALUE pairs.
        key: The key whose value should be parsed as coordinates.

    Returns:
        A tuple (x, y) of non-negative integers.

    Raises:
        ConfigError: If the value is not formatted as "x,y", if either
        part is not an integer, or if either part is negative.
    """
    value = raw[key]
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key} must be formatted as x,y: got {value}")
    try:
        x, y = (int(part.strip()) for part in parts)
    except ValueError as e:
        raise ConfigError(
            f" {key} coordonates must be integer, got {value}"
        ) from e
    if x < 0 or y < 0:
        raise ConfigError(
            f"{key} coordinates must bot be negative, got {value}"
        )
    return x, y


def parse_bool(raw: dict[str, str], key: str) -> bool:
    """
    Parse the value of (key) as a boolean.

    Accepts several case-insensitive spellings: "true"/"false",
    "yes"/"no", "1"/"0", "on"/"off".

    Args:
        raw: Dictionary of raw KEY -> VALUE pairs.
        key: The key whose value should be converted to bool.

    Returns:
        True or False depending on the parsed value.

    Raises:
        ConfigError: If the value does not match any recognised boolean
        spelling.
    """
    value = raw[key].strip().lower()
    if value in TRUE_VALUES:
        return True
    if value in FALSE_VALUES:
        return False
    raise ConfigError(
        f"{key} must be a true/false or on/off or 1/0 statement, got {value}"
        )


def parse_optional_int(raw: dict[str, str], key: str) -> Optional[int]:
    """
    Parse the value of key as an optional positive integer.

    Used for keys that are not mandatory (ex: SEED): if the key is
    absent or its value is empty, None is returned instead of raising.

    Args:
        raw: Dictionary of raw KEY -> VALUE pairs.
        key: The key whose value should be parsed, if present.

    Returns:
        The parsed integer value, or None if the key is missing or blank.

    Raises:
        ConfigError: If the key is present with a non-empty value that is
        not a valid positive integer.
    """
    if key not in raw or not raw[key].strip():
        return None
    return parse_positive_int(raw, key)


def read_raw_pairs(path: str) -> dict[str, str]:
    """
    Read a configuration file into a dictionary of raw KEY -> VALUE pairs.

    Comments (lines starting with "#") and blank lines are ignored. Keys
    are upper-cased so that lower-case keys in the file are also accepted.

    Args:
        path: Path to the configuration file.

    Returns:
        A dictionary mapping each upper-cased key to its raw string value.

    Raises:
        ConfigError: If the file does not exist, cannot be read, or
        contains a line that is neither a comment/blank line nor a
        valid "KEY=VALUE" pair.
    """
    file_path = Path(path)
    if not file_path.is_file():
        raise ConfigError(f"configuration file not found: {path}")
    try:
        content = file_path.read_text(encoding="utf-8")
    except OSError as e:
        raise ConfigError(
            f"could not read configuraton file '{path}': '{e}'"
        ) from e
    pairs: dict[str, str] = {}
    for line_no, raw_line in enumerate(content.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ConfigError(
                f"{path}:{line_no}:"
                f"invalid syntax (expected KEY=VALUE:) {raw_line}"
            )
        key, _, value = line.partition("=")
        key = key.strip().upper()
        value = value.strip()
        if not key:
            raise ConfigError(
                f"{path}:{line_no}: empty key in line {raw_line}"
            )
        pairs[key] = value
    return pairs


def check_within_bounds(
            key: str,
            coord: tuple[int, int],
            width: int,
            height: int
        ) -> None:
    """
    Verify that a coordinate lies inside the maze grid.

    Args:
        key: Name of the configuration key being checked (used in the
            error message, ex: "ENTRY" or "EXIT").
        coord: The (x, y) coordinate to validate.
        width: Maze width in cells.
        height: Maze height in cells.

    Raises:
        ConfigError: If x is not in [0, width) or y is not in
        [0, height).
    """
    x, y = coord
    if not (0 <= x < width and 0 <= y < height):
        raise ConfigError(
            f"{key} {coord} is outside the {width}x{height} grid"
            f"(x must be in [0, {width - 1}], y must be in [0, {height - 1}]"
        )


def parse_config(path: str) -> Appconfig:
    raw = read_raw_pairs(path)
    check_mandatory_keys(raw)

    width = parse_positive_int(raw, "WIDTH")
    height = parse_positive_int(raw, "HEIGHT")
    entry = parse_coordinates(raw, "ENTRY")
    exit = parse_coordinates(raw, "EXIT")
    output_file = raw["OUTPUT_FILE"].strip()
    check_within_bounds("ENTRY", entry, width, height)
    check_within_bounds("EXIT", exit, width, height)
    if entry == exit:
        raise ConfigError("ENTRY and EXIT must be different cells")
    pattern_cells = set(get_pattern_42_cells(width, height))
    for key, coord in (("ENTRY", entry), ("EXIT", exit)):
        if coord in pattern_cells:
            raise ConfigError(
                f"{key} {coord} cannot overlap the 42 pattern"
            )
    if not output_file:
        raise ConfigError("OUTPUT_FILE must not be empty")
    perfect = parse_bool(raw, "PERFECT")
    seed = parse_optional_int(raw, "SEED")
    return Appconfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
    )
