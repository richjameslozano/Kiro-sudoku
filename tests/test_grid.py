"""Unit tests for grid data model and cell input logic."""

from grid import Grid, GivensMask, set_cell, clear_cell


def _empty_grid() -> Grid:
    """Create an empty 9x9 grid."""
    return [[None] * 9 for _ in range(9)]


def _all_false_givens() -> GivensMask:
    """Create a givens mask with no given cells."""
    return [[False] * 9 for _ in range(9)]


class TestSetCell:
    def test_set_valid_digit_in_empty_cell(self):
        grid = _empty_grid()
        givens = _all_false_givens()
        result = set_cell(grid, givens, 0, 0, 5)
        assert result[0][0] == 5

    def test_set_replaces_existing_user_value(self):
        grid = _empty_grid()
        grid[3][4] = 7
        givens = _all_false_givens()
        result = set_cell(grid, givens, 3, 4, 2)
        assert result[3][4] == 2

    def test_set_does_not_modify_original_grid(self):
        grid = _empty_grid()
        givens = _all_false_givens()
        set_cell(grid, givens, 0, 0, 5)
        assert grid[0][0] is None

    def test_set_rejects_given_cell(self):
        grid = _empty_grid()
        grid[1][1] = 9
        givens = _all_false_givens()
        givens[1][1] = True
        result = set_cell(grid, givens, 1, 1, 3)
        assert result[1][1] == 9

    def test_set_rejects_value_zero(self):
        grid = _empty_grid()
        givens = _all_false_givens()
        result = set_cell(grid, givens, 0, 0, 0)
        assert result[0][0] is None

    def test_set_rejects_value_ten(self):
        grid = _empty_grid()
        givens = _all_false_givens()
        result = set_cell(grid, givens, 0, 0, 10)
        assert result[0][0] is None

    def test_set_rejects_negative_value(self):
        grid = _empty_grid()
        givens = _all_false_givens()
        result = set_cell(grid, givens, 0, 0, -1)
        assert result[0][0] is None

    def test_set_all_valid_digits(self):
        grid = _empty_grid()
        givens = _all_false_givens()
        for digit in range(1, 10):
            result = set_cell(grid, givens, 0, 0, digit)
            assert result[0][0] == digit


class TestClearCell:
    def test_clear_user_cell_with_value(self):
        grid = _empty_grid()
        grid[2][3] = 6
        givens = _all_false_givens()
        result = clear_cell(grid, givens, 2, 3)
        assert result[2][3] is None

    def test_clear_already_empty_cell(self):
        grid = _empty_grid()
        givens = _all_false_givens()
        result = clear_cell(grid, givens, 0, 0)
        assert result[0][0] is None

    def test_clear_does_not_modify_original_grid(self):
        grid = _empty_grid()
        grid[0][0] = 5
        givens = _all_false_givens()
        clear_cell(grid, givens, 0, 0)
        assert grid[0][0] == 5

    def test_clear_rejects_given_cell(self):
        grid = _empty_grid()
        grid[4][4] = 8
        givens = _all_false_givens()
        givens[4][4] = True
        result = clear_cell(grid, givens, 4, 4)
        assert result[4][4] == 8
