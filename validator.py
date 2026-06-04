"""Sudoku grid validator - checks rows, columns, and boxes for constraint violations."""


def validate(grid: list[list[int | None]]) -> dict:
    """Validate a 9x9 Sudoku grid.

    Returns {"valid": bool, "complete": bool, "conflicts": list[tuple[int, int]]}
    - valid: True if no duplicate values exist in any row, column, or 3x3 box
    - complete: True if all cells are filled (no None values)
    - conflicts: list of (row, col) tuples for all cells participating in duplicates
    """
    conflicts: set[tuple[int, int]] = set()
    complete = True

    for row in range(9):
        for col in range(9):
            if grid[row][col] is None:
                complete = False

    # Check rows
    for row in range(9):
        _find_duplicates([(row, col) for col in range(9)], grid, conflicts)

    # Check columns
    for col in range(9):
        _find_duplicates([(row, col) for row in range(9)], grid, conflicts)

    # Check 3x3 boxes
    for box_row in range(3):
        for box_col in range(3):
            cells = [
                (box_row * 3 + r, box_col * 3 + c)
                for r in range(3)
                for c in range(3)
            ]
            _find_duplicates(cells, grid, conflicts)

    valid = len(conflicts) == 0
    return {"valid": valid, "complete": complete, "conflicts": sorted(conflicts)}


def _find_duplicates(
    positions: list[tuple[int, int]],
    grid: list[list[int | None]],
    conflicts: set[tuple[int, int]],
) -> None:
    """Find all cells with duplicate values in the given group of positions."""
    seen: dict[int, list[tuple[int, int]]] = {}
    for row, col in positions:
        val = grid[row][col]
        if val is not None:
            seen.setdefault(val, []).append((row, col))
    for val, cells in seen.items():
        if len(cells) > 1:
            for cell in cells:
                conflicts.add(cell)
