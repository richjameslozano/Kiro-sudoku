"""Sudoku solver using backtracking algorithm."""

import time


def solve(grid: list[list[int | None]], timeout: float = 5.0) -> list[list[int]] | None:
    """Returns solved grid or None if unsolvable. Raises TimeoutError if exceeds timeout."""
    deadline = time.time() + timeout

    # Quick contradiction check before starting
    if _has_contradiction(grid):
        return None

    # Deep copy the grid to avoid mutating the input
    work = [row[:] for row in grid]

    def backtrack() -> bool:
        if time.time() > deadline:
            raise TimeoutError("Solver exceeded time limit")

        # Find the first empty cell
        for r in range(9):
            for c in range(9):
                if work[r][c] is None:
                    for val in _candidates(work, r, c):
                        work[r][c] = val
                        if backtrack():
                            return True
                        work[r][c] = None
                    return False
        # No empty cells — solved
        return True

    try:
        if backtrack():
            return work  # type: ignore[return-value]
        return None
    except TimeoutError:
        raise


def has_unique_solution(grid: list[list[int | None]], timeout: float = 5.0) -> bool:
    """Returns True if the grid has exactly one solution."""
    deadline = time.time() + timeout

    # Quick contradiction check
    if _has_contradiction(grid):
        return False

    count = [0]
    work = [row[:] for row in grid]

    def backtrack() -> None:
        if time.time() > deadline:
            raise TimeoutError("Solver exceeded time limit")

        # Find the first empty cell
        for r in range(9):
            for c in range(9):
                if work[r][c] is None:
                    for val in _candidates(work, r, c):
                        work[r][c] = val
                        backtrack()
                        if count[0] >= 2:
                            work[r][c] = None
                            return
                        work[r][c] = None
                    return
        # No empty cells — found a solution
        count[0] += 1

    backtrack()
    return count[0] == 1


def _has_contradiction(grid: list[list[int | None]]) -> bool:
    """Check if the grid has any duplicate values in rows, columns, or boxes."""
    # Check rows
    for r in range(9):
        seen: set[int] = set()
        for c in range(9):
            v = grid[r][c]
            if v is not None:
                if v in seen:
                    return True
                seen.add(v)

    # Check columns
    for c in range(9):
        seen = set()
        for r in range(9):
            v = grid[r][c]
            if v is not None:
                if v in seen:
                    return True
                seen.add(v)

    # Check 3x3 boxes
    for box_r in range(0, 9, 3):
        for box_c in range(0, 9, 3):
            seen = set()
            for r in range(box_r, box_r + 3):
                for c in range(box_c, box_c + 3):
                    v = grid[r][c]
                    if v is not None:
                        if v in seen:
                            return True
                        seen.add(v)

    return False


def _candidates(grid: list[list[int | None]], row: int, col: int) -> list[int]:
    """Return valid candidate values for a cell by eliminating values in same row, col, and box."""
    used: set[int] = set()

    # Row
    for c in range(9):
        v = grid[row][c]
        if v is not None:
            used.add(v)

    # Column
    for r in range(9):
        v = grid[r][col]
        if v is not None:
            used.add(v)

    # 3x3 box
    box_r, box_c = 3 * (row // 3), 3 * (col // 3)
    for r in range(box_r, box_r + 3):
        for c in range(box_c, box_c + 3):
            v = grid[r][c]
            if v is not None:
                used.add(v)

    return [d for d in range(1, 10) if d not in used]
