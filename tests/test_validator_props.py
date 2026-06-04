"""Property-based tests for the Sudoku validator."""

import random

from hypothesis import given, settings, assume
from hypothesis import strategies as st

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
def grid_with_row_duplicate(draw: st.DrawFn) -> tuple[list[list[int]], set[tuple[int, int]]]:
    """Generate a complete grid with at least one duplicate in a row.

    Returns the grid and the set of cell positions that participate in duplicates.
    """
    grid = draw(valid_complete_grid())
    # Pick a row and two distinct columns, copy value from one to the other
    row = draw(st.integers(min_value=0, max_value=8))
    col_a, col_b = draw(
        st.tuples(
            st.integers(min_value=0, max_value=8),
            st.integers(min_value=0, max_value=8),
        ).filter(lambda t: t[0] != t[1])
    )
    # Set col_b to the same value as col_a, creating a row duplicate
    grid[row][col_b] = grid[row][col_a]

    # Compute ALL cells that participate in duplicates (not just the ones we introduced)
    expected_conflicts = _compute_all_conflicts(grid)
    return grid, expected_conflicts


@st.composite
def grid_with_col_duplicate(draw: st.DrawFn) -> tuple[list[list[int]], set[tuple[int, int]]]:
    """Generate a complete grid with at least one duplicate in a column."""
    grid = draw(valid_complete_grid())
    col = draw(st.integers(min_value=0, max_value=8))
    row_a, row_b = draw(
        st.tuples(
            st.integers(min_value=0, max_value=8),
            st.integers(min_value=0, max_value=8),
        ).filter(lambda t: t[0] != t[1])
    )
    grid[row_b][col] = grid[row_a][col]

    expected_conflicts = _compute_all_conflicts(grid)
    return grid, expected_conflicts


@st.composite
def grid_with_box_duplicate(draw: st.DrawFn) -> tuple[list[list[int]], set[tuple[int, int]]]:
    """Generate a complete grid with at least one duplicate in a 3x3 box."""
    grid = draw(valid_complete_grid())
    # Pick a box
    box_row = draw(st.integers(min_value=0, max_value=2))
    box_col = draw(st.integers(min_value=0, max_value=2))
    # Pick two distinct cells within that box
    cells_in_box = [
        (box_row * 3 + r, box_col * 3 + c) for r in range(3) for c in range(3)
    ]
    idx_a, idx_b = draw(
        st.tuples(
            st.integers(min_value=0, max_value=8),
            st.integers(min_value=0, max_value=8),
        ).filter(lambda t: t[0] != t[1])
    )
    r_a, c_a = cells_in_box[idx_a]
    r_b, c_b = cells_in_box[idx_b]
    grid[r_b][c_b] = grid[r_a][c_a]

    expected_conflicts = _compute_all_conflicts(grid)
    return grid, expected_conflicts


def _compute_all_conflicts(grid: list[list[int]]) -> set[tuple[int, int]]:
    """Recompute all conflicting cells in the grid (mirrors validator logic)."""
    conflicts: set[tuple[int, int]] = set()

    # Check rows
    for row in range(9):
        seen: dict[int, list[tuple[int, int]]] = {}
        for col in range(9):
            val = grid[row][col]
            if val is not None:
                seen.setdefault(val, []).append((row, col))
        for positions in seen.values():
            if len(positions) > 1:
                for pos in positions:
                    conflicts.add(pos)

    # Check columns
    for col in range(9):
        seen = {}
        for row in range(9):
            val = grid[row][col]
            if val is not None:
                seen.setdefault(val, []).append((row, col))
        for positions in seen.values():
            if len(positions) > 1:
                for pos in positions:
                    conflicts.add(pos)

    # Check boxes
    for box_r in range(3):
        for box_c in range(3):
            seen = {}
            for r in range(3):
                for c in range(3):
                    row, col = box_r * 3 + r, box_c * 3 + c
                    val = grid[row][col]
                    if val is not None:
                        seen.setdefault(val, []).append((row, col))
            for positions in seen.values():
                if len(positions) > 1:
                    for pos in positions:
                        conflicts.add(pos)

    return conflicts


# --- Property Tests ---


# Feature: sudoku-web-app, Property 7: Conflict identification correctness
@settings(max_examples=5, deadline=None)
@given(
    data=st.one_of(
        grid_with_row_duplicate(),
        grid_with_col_duplicate(),
        grid_with_box_duplicate(),
    )
)
def test_conflict_identification_correctness(
    data: tuple[list[list[int]], set[tuple[int, int]]],
) -> None:
    """Property 7: For any complete grid with at least one duplicate in a row, column,
    or 3x3 box, the Validator should return valid=False, and every cell participating
    in a duplicate should appear in the conflicts list.

    **Validates: Requirements 4.3**
    """
    grid, expected_conflicts = data

    # The grid should have at least one conflict
    assume(len(expected_conflicts) > 0)

    result = validate(grid)

    # (1) valid must be False since there's at least one duplicate
    assert result["valid"] is False, (
        f"Expected valid=False for grid with duplicates, got valid={result['valid']}"
    )

    # (2) Every cell participating in a duplicate must appear in the conflicts list
    actual_conflicts = set(map(tuple, result["conflicts"]))
    missing = expected_conflicts - actual_conflicts
    assert missing == set(), (
        f"Cells participating in duplicates missing from conflicts: {missing}"
    )
