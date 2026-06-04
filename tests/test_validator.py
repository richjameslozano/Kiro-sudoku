"""Unit tests for the Sudoku validator."""

from validator import validate


# A valid, complete Sudoku grid
VALID_GRID = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9],
]


def test_valid_complete_grid():
    """A valid complete grid should return valid=True, complete=True, no conflicts."""
    result = validate(VALID_GRID)
    assert result["valid"] is True
    assert result["complete"] is True
    assert result["conflicts"] == []


def test_incomplete_grid():
    """A grid with None cells should return complete=False."""
    grid = [row[:] for row in VALID_GRID]
    grid[0][0] = None
    result = validate(grid)
    assert result["complete"] is False
    # Still valid since no duplicates
    assert result["valid"] is True
    assert result["conflicts"] == []


def test_row_conflict():
    """Duplicate in a row should be detected."""
    grid = [row[:] for row in VALID_GRID]
    # Put a duplicate 3 in row 0 (col 0 was 5, change to 3 to match col 1)
    grid[0][0] = 3  # row 0 now has two 3s (col 0 and col 1)
    result = validate(grid)
    assert result["valid"] is False
    assert (0, 0) in result["conflicts"]
    assert (0, 1) in result["conflicts"]


def test_column_conflict():
    """Duplicate in a column should be detected."""
    grid = [row[:] for row in VALID_GRID]
    # col 0 has: 5,6,1,8,4,7,9,2,3 — change row 1 col 0 to 5 (duplicate with row 0)
    grid[1][0] = 5
    result = validate(grid)
    assert result["valid"] is False
    assert (0, 0) in result["conflicts"]
    assert (1, 0) in result["conflicts"]


def test_box_conflict():
    """Duplicate in a 3x3 box should be detected."""
    grid = [row[:] for row in VALID_GRID]
    # Top-left box: 5,3,4 / 6,7,2 / 1,9,8
    # Change (1,1) from 7 to 5 — duplicates with (0,0) in same box
    grid[1][1] = 5
    result = validate(grid)
    assert result["valid"] is False
    assert (0, 0) in result["conflicts"]
    assert (1, 1) in result["conflicts"]


def test_all_empty_grid():
    """A grid of all None should be valid but incomplete."""
    grid = [[None] * 9 for _ in range(9)]
    result = validate(grid)
    assert result["valid"] is True
    assert result["complete"] is False
    assert result["conflicts"] == []


def test_multiple_conflicts():
    """Multiple conflicts across different groups are all reported."""
    grid = [row[:] for row in VALID_GRID]
    # Introduce two separate row conflicts
    grid[0][0] = 3  # duplicate with (0,1) in row 0
    grid[2][0] = 9  # duplicate with (2,1) in row 2
    result = validate(grid)
    assert result["valid"] is False
    assert (0, 0) in result["conflicts"]
    assert (0, 1) in result["conflicts"]
    assert (2, 0) in result["conflicts"]
    assert (2, 1) in result["conflicts"]


def test_conflicts_are_sorted():
    """Conflicts list should be sorted by (row, col)."""
    grid = [row[:] for row in VALID_GRID]
    grid[8][0] = 5  # duplicate in col 0 with row 0
    result = validate(grid)
    assert result["conflicts"] == sorted(result["conflicts"])
