"""Tests for the Sudoku solver module."""

import pytest

from solver import solve, has_unique_solution


# A known solvable puzzle (moderate difficulty)
SOLVABLE_PUZZLE = [
    [None, None, 4, None, 7, None, None, None, None],
    [6, None, None, 1, 9, 5, None, None, None],
    [None, 9, 8, None, None, None, None, 6, None],
    [8, None, None, None, 6, None, None, None, 3],
    [4, None, None, 8, None, 3, None, None, 1],
    [7, None, None, None, 2, None, None, None, 6],
    [None, 6, None, None, None, None, 2, 8, None],
    [None, None, None, 4, 1, 9, None, None, 5],
    [None, None, None, None, 8, None, None, 7, 9],
]

# A simple puzzle with a known solution
EASY_PUZZLE = [
    [5, 3, None, None, 7, None, None, None, None],
    [6, None, None, 1, 9, 5, None, None, None],
    [None, 9, 8, None, None, None, None, 6, None],
    [8, None, None, None, 6, None, None, None, 3],
    [4, None, None, 8, None, 3, None, None, 1],
    [7, None, None, None, 2, None, None, None, 6],
    [None, 6, None, None, None, None, 2, 8, None],
    [None, None, None, 4, 1, 9, None, None, 5],
    [None, None, None, None, 8, None, None, 7, 9],
]

EASY_SOLUTION = [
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

# An unsolvable grid (conflicting values in row 0)
UNSOLVABLE_PUZZLE = [
    [1, 1, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None, None],
    [None, None, None, None, None, None, None, None, None],
]


class TestSolve:
    def test_solves_easy_puzzle(self):
        result = solve(EASY_PUZZLE)
        assert result == EASY_SOLUTION

    def test_solves_solvable_puzzle(self):
        result = solve(SOLVABLE_PUZZLE)
        assert result is not None
        # Verify all cells are filled
        for row in result:
            assert all(cell is not None for cell in row)
        # Verify fixed cells preserved
        for r in range(9):
            for c in range(9):
                if SOLVABLE_PUZZLE[r][c] is not None:
                    assert result[r][c] == SOLVABLE_PUZZLE[r][c]

    def test_returns_none_for_unsolvable(self):
        result = solve(UNSOLVABLE_PUZZLE)
        assert result is None

    def test_does_not_mutate_input(self):
        original = [row[:] for row in EASY_PUZZLE]
        solve(EASY_PUZZLE)
        assert EASY_PUZZLE == original

    def test_timeout_raises(self):
        # An empty grid with a very short timeout should raise TimeoutError
        empty_grid = [[None] * 9 for _ in range(9)]
        with pytest.raises(TimeoutError):
            solve(empty_grid, timeout=0.0)

    def test_already_solved_grid(self):
        # A fully solved grid should be returned as-is
        result = solve(EASY_SOLUTION)
        assert result == EASY_SOLUTION


class TestHasUniqueSolution:
    def test_easy_puzzle_has_unique_solution(self):
        assert has_unique_solution(EASY_PUZZLE) is True

    def test_unsolvable_puzzle_not_unique(self):
        assert has_unique_solution(UNSOLVABLE_PUZZLE) is False

    def test_empty_grid_not_unique(self):
        # An empty grid has many solutions
        empty_grid = [[None] * 9 for _ in range(9)]
        assert has_unique_solution(empty_grid) is False

    def test_timeout_raises(self):
        empty_grid = [[None] * 9 for _ in range(9)]
        with pytest.raises(TimeoutError):
            has_unique_solution(empty_grid, timeout=0.0)
