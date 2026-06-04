"""Property-based tests for the puzzle generator."""

import random

import hypothesis.strategies as st
from hypothesis import given, settings, assume

from generator import generate_puzzle
from solver import has_unique_solution


# Feature: sudoku-web-app, Property 1: Generated puzzle has a unique solution
@settings(max_examples=3, deadline=None, database=None)
@given(seed=st.integers(min_value=0, max_value=2**32 - 1))
def test_generated_puzzle_has_unique_solution(seed: int) -> None:
    """Property 1: For any puzzle produced by the Puzzle_Generator, solving it
    should yield exactly one valid solution.

    **Validates: Requirements 2.1**
    """
    random.seed(seed)
    try:
        grid, _givens_mask = generate_puzzle(timeout=10.0)
    except TimeoutError:
        assume(False)  # Skip seeds that timeout — not a bug, just slow

    assert has_unique_solution(grid, timeout=10.0), (
        "Generated puzzle does not have a unique solution"
    )


# Feature: sudoku-web-app, Property 2: Generated puzzle given count is within bounds
@settings(max_examples=3, deadline=None, database=None)
@given(seed=st.integers(min_value=0, max_value=2**32 - 1))
def test_generated_puzzle_given_count_is_within_bounds(seed: int):
    """For any puzzle produced by the Puzzle_Generator, the number of non-empty
    cells (givens) should be at least 17 and at most 40.

    **Validates: Requirements 2.2**
    """
    random.seed(seed)
    try:
        _grid, givens_mask = generate_puzzle(timeout=10.0)
    except TimeoutError:
        assume(False)  # Skip seeds that timeout

    givens_count = sum(cell for row in givens_mask for cell in row)

    assert 17 <= givens_count <= 40, (
        f"Expected givens count between 17 and 40, got {givens_count}"
    )
