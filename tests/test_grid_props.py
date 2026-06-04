"""Property-based tests for grid cell input logic."""

from hypothesis import given, settings
from hypothesis import strategies as st

from grid import Grid, GivensMask, set_cell, clear_cell


# --- Strategies ---


@st.composite
def any_grid(draw: st.DrawFn) -> Grid:
    """Generate an arbitrary 9x9 grid (cells are None or 1-9)."""
    cell = st.one_of(st.none(), st.integers(min_value=1, max_value=9))
    rows = draw(st.lists(st.lists(cell, min_size=9, max_size=9), min_size=9, max_size=9))
    return rows


@st.composite
def editable_givens(draw: st.DrawFn, row: int, col: int) -> GivensMask:
    """Generate a givens mask where the target cell (row, col) is user-editable (False).

    Other cells can be randomly True or False.
    """
    mask = draw(
        st.lists(
            st.lists(st.booleans(), min_size=9, max_size=9),
            min_size=9,
            max_size=9,
        )
    )
    mask[row][col] = False
    return mask


def grid_positions():
    """Generate valid (row, col) positions on the 9x9 grid."""
    return st.tuples(st.integers(0, 8), st.integers(0, 8))


def cell_values():
    """Generate valid cell values (1-9 or None)."""
    return st.one_of(st.integers(1, 9), st.none())


def invalid_set_values():
    """Generate values that are NOT valid digits 1-9.

    Includes: 0, negative ints, ints > 9, floats, strings, None, booleans, lists.
    """
    return st.one_of(
        st.integers(max_value=0),           # 0 and negatives
        st.integers(min_value=10),          # > 9
        st.floats(),                        # floats (not int)
        st.text(),                          # strings
        st.just(None),                      # None
        st.lists(st.integers()),            # lists
    )


# --- Property Tests ---


# Feature: sudoku-web-app, Property 3: Cell input round-trip
@settings(max_examples=10, deadline=None)
@given(
    grid=any_grid(),
    row=st.integers(min_value=0, max_value=8),
    col=st.integers(min_value=0, max_value=8),
    digit=st.integers(min_value=1, max_value=9),
    data=st.data(),
)
def test_cell_input_round_trip(
    grid: Grid,
    row: int,
    col: int,
    digit: int,
    data: st.DataObject,
) -> None:
    """Property 3: For any grid state, any user-editable cell position, and any digit
    from 1 to 9, entering that digit into the cell and then reading the cell's value
    should return that same digit.

    **Validates: Requirements 3.1, 3.2**
    """
    givens = data.draw(editable_givens(row, col))

    result = set_cell(grid, givens, row, col, digit)

    assert result[row][col] == digit, (
        f"Expected cell ({row}, {col}) to be {digit} after set_cell, "
        f"got {result[row][col]}"
    )


# Feature: sudoku-web-app, Property 5: Invalid input rejection
class TestInvalidInputRejection:
    """Property 5: Invalid input rejection

    For any cell and any input that is not a digit from 1 to 9
    (including empty/delete on an already-empty cell), the operation
    should leave the cell value unchanged from its state before the
    input attempt.

    **Validates: Requirements 3.4, 3.5**
    """

    @given(
        pos=grid_positions(),
        initial_value=cell_values(),
        invalid_value=invalid_set_values(),
    )
    @settings(max_examples=10)
    def test_set_cell_with_invalid_value_leaves_cell_unchanged(
        self, pos, initial_value, invalid_value
    ):
        """set_cell with an invalid value should not change the cell.

        **Validates: Requirements 3.4, 3.5**
        """
        row, col = pos
        grid: Grid = [[None] * 9 for _ in range(9)]
        grid[row][col] = initial_value
        givens: GivensMask = [[False] * 9 for _ in range(9)]

        result = set_cell(grid, givens, row, col, invalid_value)

        assert result[row][col] == initial_value

    @given(pos=grid_positions())
    @settings(max_examples=10)
    def test_clear_cell_on_empty_cell_leaves_cell_unchanged(self, pos):
        """clear_cell on an already-empty cell should leave it as None.

        **Validates: Requirements 3.4, 3.5**
        """
        row, col = pos
        grid: Grid = [[None] * 9 for _ in range(9)]
        givens: GivensMask = [[False] * 9 for _ in range(9)]

        # Cell is already None
        assert grid[row][col] is None

        result = clear_cell(grid, givens, row, col)

        assert result[row][col] is None


# --- Property 4: Given cell immutability ---


def grid_with_given_cell():
    """Generate a grid position and a given value for that cell."""
    return st.tuples(
        st.integers(min_value=0, max_value=8),  # row
        st.integers(min_value=0, max_value=8),  # col
        st.integers(min_value=1, max_value=9),  # original given value
    )


# Feature: sudoku-web-app, Property 4: Given cell immutability
class TestGivenCellImmutability:
    """Property 4: Given cell immutability

    For any grid with given cells and any attempted modification to a given
    cell, the cell's value should remain equal to its original pre-filled value.

    **Validates: Requirements 3.3**
    """

    @given(
        data=grid_with_given_cell(),
        new_value=st.integers(min_value=1, max_value=9),
    )
    @settings(max_examples=10)
    def test_given_cell_immutable_on_set(self, data, new_value):
        """set_cell on a given cell should not change its value.

        **Validates: Requirements 3.3**
        """
        row, col, original_value = data

        # Build a grid with the given cell populated
        grid: Grid = [[None] * 9 for _ in range(9)]
        grid[row][col] = original_value

        # Mark that cell as given
        givens: GivensMask = [[False] * 9 for _ in range(9)]
        givens[row][col] = True

        # Attempt to overwrite the given cell
        result = set_cell(grid, givens, row, col, new_value)

        # The cell must retain its original value
        assert result[row][col] == original_value

    @given(data=grid_with_given_cell())
    @settings(max_examples=10)
    def test_given_cell_immutable_on_clear(self, data):
        """clear_cell on a given cell should not change its value.

        **Validates: Requirements 3.3**
        """
        row, col, original_value = data

        # Build a grid with the given cell populated
        grid: Grid = [[None] * 9 for _ in range(9)]
        grid[row][col] = original_value

        # Mark that cell as given
        givens: GivensMask = [[False] * 9 for _ in range(9)]
        givens[row][col] = True

        # Attempt to clear the given cell
        result = clear_cell(grid, givens, row, col)

        # The cell must retain its original value
        assert result[row][col] == original_value
