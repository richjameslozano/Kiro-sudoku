"""Grid data model and cell input logic for the Sudoku application."""

# Type aliases for the grid representation
Grid = list[list[int | None]]  # 9 rows × 9 columns, each cell is 1-9 or None
GivensMask = list[list[bool]]  # True = given cell (immutable), False = user-editable


def set_cell(
    grid: Grid, givens: GivensMask, row: int, col: int, value: int
) -> Grid:
    """Set a cell value in the grid.

    Enforces:
    - Given cells cannot be modified (returns grid unchanged)
    - Only digits 1-9 are accepted (returns grid unchanged for invalid values)

    Returns a new grid with the cell updated, or the original grid if the
    operation is rejected.
    """
    if givens[row][col]:
        return grid
    if not isinstance(value, int) or value < 1 or value > 9:
        return grid
    new_grid = [row_data[:] for row_data in grid]
    new_grid[row][col] = value
    return new_grid


def clear_cell(grid: Grid, givens: GivensMask, row: int, col: int) -> Grid:
    """Clear a user-editable cell (set to None).

    Given cells cannot be cleared (returns grid unchanged).

    Returns a new grid with the cell cleared, or the original grid if the
    cell is a given.
    """
    if givens[row][col]:
        return grid
    new_grid = [row_data[:] for row_data in grid]
    new_grid[row][col] = None
    return new_grid
