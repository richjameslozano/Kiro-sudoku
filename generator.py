"""Sudoku puzzle generator with unique solution guarantee."""

import random
import time

from solver import has_unique_solution


def generate_puzzle(timeout: float = 5.0) -> tuple[list[list[int | None]], list[list[bool]]]:
    """Returns (grid, givens_mask). Raises TimeoutError if generation exceeds timeout."""
    deadline = time.time() + timeout

    # Step 1: Fill the three diagonal 3x3 boxes with random permutations
    grid: list[list[int | None]] = [[None] * 9 for _ in range(9)]
    for box in range(3):
        digits = list(range(1, 10))
        random.shuffle(digits)
        start = box * 3
        idx = 0
        for r in range(start, start + 3):
            for c in range(start, start + 3):
                grid[r][c] = digits[idx]
                idx += 1

    # Step 2: Solve the remainder using backtracking with randomized candidates
    if not _solve_randomized(grid, deadline):
        raise TimeoutError("Puzzle generation exceeded time limit")

    # Step 3: Remove cells one at a time, verifying unique solvability
    target_givens = random.randint(17, 40)
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    current_givens = 81
    for r, c in cells:
        if current_givens <= target_givens:
            break

        if time.time() > deadline:
            raise TimeoutError("Puzzle generation exceeded time limit")

        # Try removing this cell
        removed_value = grid[r][c]
        if removed_value is None:
            continue

        grid[r][c] = None

        # Check remaining timeout for uniqueness check
        remaining = deadline - time.time()
        if remaining <= 0:
            raise TimeoutError("Puzzle generation exceeded time limit")

        try:
            if has_unique_solution(grid, timeout=remaining):
                current_givens -= 1
            else:
                # Put it back — removing this cell would create multiple solutions
                grid[r][c] = removed_value
        except TimeoutError:
            # Not enough time to verify — keep the cell and raise timeout
            grid[r][c] = removed_value
            raise TimeoutError("Puzzle generation exceeded time limit")

    # Build the givens mask
    givens_mask: list[list[bool]] = [
        [grid[r][c] is not None for c in range(9)] for r in range(9)
    ]

    return grid, givens_mask


def _solve_randomized(grid: list[list[int | None]], deadline: float) -> bool:
    """Solve the grid in-place using backtracking with randomized candidate ordering."""
    if time.time() > deadline:
        raise TimeoutError("Puzzle generation exceeded time limit")

    # Find the first empty cell
    for r in range(9):
        for c in range(9):
            if grid[r][c] is None:
                candidates = _candidates(grid, r, c)
                random.shuffle(candidates)
                for val in candidates:
                    grid[r][c] = val
                    if _solve_randomized(grid, deadline):
                        return True
                    grid[r][c] = None
                return False

    # No empty cells — solved
    return True


def _candidates(grid: list[list[int | None]], row: int, col: int) -> list[int]:
    """Return valid candidate values for a cell."""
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
