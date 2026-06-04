"""Property-based tests for the Sudoku solver."""

import random

from hypothesis import given, settings, assume
from hypothesis import strategies as st

from solver import solve
from validator import validate


# --- Strategies ---


def _make_valid_complete_grid(seed: int) -> list[list[int]]:
    """Generate a valid complete 9x9 Sudoku grid using backtracking with a seeded RNG."""
    rng = random.Random(seed)
    grid: list[list[int | None]] = [[None] * 9 for _ in range(9)]

    def candidates(row: int, col: int) -> list[int]:
        used: set[int] = set()
        for c in range(9):
            v = grid[row][c]
            if v is not None:
                used.add(v)
        for r in range(9):
            v = grid[r][col]
            if v is not None:
                used.add(v)
        box_r, box_c = 3 * (row // 3), 3 * (col // 3)
        for r in range(box_r, box_r + 3):
            for c in range(box_c, box_c + 3):
                v = grid[r][c]
                if v is not None:
                    used.add(v)
        return [d for d in range(1, 10) if d not in used]

    def backtrack() -> bool:
        for r in range(9):
            for c in range(9):
                if grid[r][c] is None:
                    cands = candidates(r, c)
                    rng.shuffle(cands)
                    for val in cands:
                        grid[r][c] = val
                        if backtrack():
                            return True
                        grid[r][c] = None
                    return False
        return True

    backtrack()
    return grid  # type: ignore[return-value]


@st.composite
def valid_complete_grid(draw: st.DrawFn) -> list[list[int]]:
    """Strategy that produces a valid complete Sudoku grid."""
    seed = draw(st.integers(min_value=0, max_value=2**32 - 1))
    return _make_valid_complete_grid(seed)


@st.composite
def solvable_partial_grid(draw: st.DrawFn) -> list[list[int | None]]:
    """Strategy that produces a solvable partial grid by removing cells from a valid complete grid.

    Removes between 20 and 50 cells from a valid complete grid, guaranteeing solvability
    since the original complete grid is a valid solution.
    """
    grid = draw(valid_complete_grid())
    num_to_remove = draw(st.integers(min_value=20, max_value=50))

    # Get all 81 cell positions and pick a random subset to clear
    all_positions = [(r, c) for r in range(9) for c in range(9)]
    seed = draw(st.integers(min_value=0, max_value=2**32 - 1))
    rng = random.Random(seed)
    rng.shuffle(all_positions)
    positions_to_remove = all_positions[:num_to_remove]

    partial: list[list[int | None]] = [row[:] for row in grid]
    for r, c in positions_to_remove:
        partial[r][c] = None

    return partial


# --- Property Tests ---


# Feature: sudoku-web-app, Property 11: Solver output is a valid complete grid
@settings(max_examples=5, deadline=None)
@given(grid=solvable_partial_grid())
def test_solver_output_is_valid_complete_grid(grid: list[list[int | None]]) -> None:
    """Property 11: For any solvable grid, when the Solver returns a solution,
    that solution should pass the Validator with valid=true and complete=true.

    **Validates: Requirements 5.5**
    """
    solution = solve(grid)

    # The grid is derived from a valid complete grid, so it must be solvable
    assume(solution is not None)

    result = validate(solution)

    assert result["valid"] is True, (
        f"Expected valid=True for solver output, got valid={result['valid']}. "
        f"Conflicts: {result['conflicts']}"
    )
    assert result["complete"] is True, (
        f"Expected complete=True for solver output, got complete={result['complete']}"
    )


# Feature: sudoku-web-app, Property 9: Solver preserves fixed cells
@settings(max_examples=5, deadline=None)
@given(grid=solvable_partial_grid())
def test_solver_preserves_fixed_cells(grid: list[list[int | None]]) -> None:
    """Property 9: For any solvable grid with given cells and user-entered values,
    the Solver's solution should contain the exact same values at every position
    that was fixed (non-empty) in the input grid.

    **Validates: Requirements 5.1, 5.2**
    """
    # Ensure grid has at least one fixed cell and at least one empty cell
    fixed_cells = [(r, c) for r in range(9) for c in range(9) if grid[r][c] is not None]
    empty_cells = [(r, c) for r in range(9) for c in range(9) if grid[r][c] is None]
    assume(len(fixed_cells) > 0)
    assume(len(empty_cells) > 0)

    result = solve(grid)

    # The grid is solvable (derived from a valid complete grid)
    assert result is not None, "Expected solver to find a solution for a solvable grid"

    # Every fixed cell in the input must be preserved in the output
    for r, c in fixed_cells:
        assert result[r][c] == grid[r][c], (
            f"Fixed cell at ({r}, {c}) was changed: "
            f"input={grid[r][c]}, output={result[r][c]}"
        )


# --- Strategy for Property 10 ---


@st.composite
def grid_with_contradiction(draw: st.DrawFn) -> list[list[int | None]]:
    """Generate a grid with at least one contradiction (duplicate in same row, col, or box).

    Strategy:
    - Start with a valid complete grid
    - Randomly blank out some cells to make it partial
    - Introduce a contradiction by placing two identical digits in the same row, col, or box
    """
    grid = draw(valid_complete_grid())

    # Blank out some cells to make it a partial grid
    num_to_blank = draw(st.integers(min_value=20, max_value=50))
    all_positions = [(r, c) for r in range(9) for c in range(9)]
    seed = draw(st.integers(min_value=0, max_value=2**32 - 1))
    rng = random.Random(seed)
    rng.shuffle(all_positions)
    positions_to_blank = all_positions[:num_to_blank]

    partial: list[list[int | None]] = [row[:] for row in grid]
    for r, c in positions_to_blank:
        partial[r][c] = None

    # Introduce a contradiction: pick a type (row, col, or box)
    contradiction_type = draw(st.sampled_from(["row", "col", "box"]))

    if contradiction_type == "row":
        row = draw(st.integers(min_value=0, max_value=8))
        col_a = draw(st.integers(min_value=0, max_value=7))
        col_b = draw(st.integers(min_value=col_a + 1, max_value=8))
        digit = draw(st.integers(min_value=1, max_value=9))
        partial[row][col_a] = digit
        partial[row][col_b] = digit

    elif contradiction_type == "col":
        col = draw(st.integers(min_value=0, max_value=8))
        row_a = draw(st.integers(min_value=0, max_value=7))
        row_b = draw(st.integers(min_value=row_a + 1, max_value=8))
        digit = draw(st.integers(min_value=1, max_value=9))
        partial[row_a][col] = digit
        partial[row_b][col] = digit

    else:  # box
        box_row = draw(st.integers(min_value=0, max_value=2))
        box_col = draw(st.integers(min_value=0, max_value=2))
        cells_in_box = [
            (box_row * 3 + r, box_col * 3 + c) for r in range(3) for c in range(3)
        ]
        idx_a = draw(st.integers(min_value=0, max_value=7))
        idx_b = draw(st.integers(min_value=idx_a + 1, max_value=8))
        r_a, c_a = cells_in_box[idx_a]
        r_b, c_b = cells_in_box[idx_b]
        digit = draw(st.integers(min_value=1, max_value=9))
        partial[r_a][c_a] = digit
        partial[r_b][c_b] = digit

    return partial


# Feature: sudoku-web-app, Property 10: Unsolvable grid detection
@settings(max_examples=5, deadline=None)
@given(grid=grid_with_contradiction())
def test_unsolvable_grid_detection(grid: list[list[int | None]]) -> None:
    """Property 10: For any grid that contains a contradiction (a duplicate digit in a
    row, column, or 3x3 box among the fixed cells), the Solver should return None
    (no solution found).

    **Validates: Requirements 5.3**
    """
    result = solve(grid)
    assert result is None, (
        f"Expected solve() to return None for a grid with contradictions, "
        f"but got a solution"
    )
