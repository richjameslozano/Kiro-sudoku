"""Unit tests for the puzzle generator."""

from generator import generate_puzzle
from solver import has_unique_solution
from validator import validate


def test_generate_puzzle_returns_valid_puzzle():
    """Generated puzzle should have a unique solution."""
    grid, givens_mask = generate_puzzle()

    # Verify unique solution
    assert has_unique_solution(grid)


def test_generate_puzzle_givens_count_in_bounds():
    """Generated puzzle should have between 17 and 40 givens."""
    grid, givens_mask = generate_puzzle()

    givens_count = sum(1 for r in range(9) for c in range(9) if givens_mask[r][c])
    assert 17 <= givens_count <= 40


def test_generate_puzzle_givens_mask_matches_grid():
    """Givens mask should be True exactly where grid has a value."""
    grid, givens_mask = generate_puzzle()

    for r in range(9):
        for c in range(9):
            if givens_mask[r][c]:
                assert grid[r][c] is not None
            else:
                assert grid[r][c] is None


def test_generate_puzzle_grid_dimensions():
    """Generated grid should be 9x9."""
    grid, givens_mask = generate_puzzle()

    assert len(grid) == 9
    assert all(len(row) == 9 for row in grid)
    assert len(givens_mask) == 9
    assert all(len(row) == 9 for row in givens_mask)


def test_generate_puzzle_given_values_are_valid_digits():
    """All given values should be digits 1-9."""
    grid, givens_mask = generate_puzzle()

    for r in range(9):
        for c in range(9):
            if grid[r][c] is not None:
                assert 1 <= grid[r][c] <= 9


def test_generate_puzzle_timeout():
    """Should raise TimeoutError with an extremely short timeout."""
    import pytest

    with pytest.raises(TimeoutError):
        generate_puzzle(timeout=0.0)
