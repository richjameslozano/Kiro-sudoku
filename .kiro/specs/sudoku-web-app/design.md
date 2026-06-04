# Design Document

## Overview

This design describes a web-based Sudoku application built entirely in Python, using the standard library `http.server` module for the web server and vanilla HTML/CSS/JavaScript for the frontend. The architecture follows a simple client-server model where the Python backend handles puzzle generation, validation, and solving, while the browser handles user interaction and grid rendering.

Key design decisions:
- **stdlib HTTP server**: Python's `http.server` module avoids external dependencies for serving. A custom request handler routes API calls and serves static HTML.
- **Pure Python Sudoku logic**: The solver uses a backtracking algorithm, the generator builds puzzles by solving a blank grid then removing cells, and the validator checks row/column/box constraints.
- **Single-file server**: All Python logic lives in a single `app.py` file (or a small package) to keep the project minimal.
- **Embedded HTML**: The HTML/CSS/JS frontend is served as a single page, either embedded as a string or from a single `index.html` file.

## Architecture

```mermaid
graph TD
    Browser[Browser - HTML/CSS/JS] -->|HTTP GET /| Server[Python HTTP Server]
    Browser -->|POST /api/new-puzzle| Server
    Browser -->|POST /api/validate| Server
    Browser -->|POST /api/solve| Server
    Server --> Handler[RequestHandler]
    Handler --> Generator[Puzzle Generator]
    Handler --> Validator[Validator]
    Handler --> Solver[Solver]
    Generator --> Solver
```

The application follows a straightforward request-response model:

1. **Browser** renders the grid and captures user input. All grid state is managed client-side in JavaScript.
2. **Python HTTP Server** (`http.server.HTTPServer`) listens on a configurable port (default 8080).
3. **RequestHandler** (subclass of `BaseHTTPRequestHandler`) routes requests:
   - `GET /` — serves the HTML page
   - `POST /api/new-puzzle` — generates and returns a new puzzle
   - `POST /api/validate` — validates a submitted grid
   - `POST /api/solve` — solves from the current grid state
4. **Puzzle Generator**, **Validator**, and **Solver** are pure functions/classes with no side effects, making them independently testable.

## Components and Interfaces

### 1. HTTP Server (`app.py`)

Responsibilities:
- Parse command-line arguments for port configuration
- Start `HTTPServer` on the configured port
- Print the served URL to stdout
- Handle port-in-use errors gracefully

```python
def main(port: int = 8080) -> None:
    """Entry point. Starts the HTTP server on the given port."""
```

### 2. Request Handler

Responsibilities:
- Route GET and POST requests
- Parse JSON request bodies
- Return JSON responses with appropriate status codes
- Enforce the 5-second timeout on generation and solve operations

```python
class SudokuHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None: ...
    def do_POST(self) -> None: ...
```

API Endpoints:

| Endpoint | Method | Request Body | Response |
|----------|--------|-------------|----------|
| `/` | GET | — | HTML page |
| `/api/new-puzzle` | POST | `{}` | `{"grid": [[int|null, ...], ...], "givens": [[bool, ...], ...]}` |
| `/api/validate` | POST | `{"grid": [[int|null, ...], ...]}` | `{"valid": bool, "complete": bool, "conflicts": [[row, col], ...]}` |
| `/api/solve` | POST | `{"grid": [[int|null, ...], ...], "givens": [[bool, ...], ...]}` | `{"solved": bool, "grid": [[int, ...], ...], "error": str|null}` |

### 3. Puzzle Generator (`generator.py`)

Responsibilities:
- Produce a valid complete grid (by solving an empty grid with randomization)
- Remove cells while maintaining unique solvability
- Ensure 17–40 givens remain
- Timeout after 5 seconds

```python
def generate_puzzle(timeout: float = 5.0) -> tuple[list[list[int | None]], list[list[bool]]]:
    """Returns (grid, givens_mask). Raises TimeoutError if generation exceeds timeout."""
```

Algorithm:
1. Fill the three diagonal 3×3 boxes with random permutations of 1–9 (these don't conflict).
2. Solve the remainder using the backtracking solver with randomized candidate ordering.
3. Remove cells one at a time (in random order), checking that the puzzle still has a unique solution after each removal.
4. Stop when the desired number of givens is reached (randomly chosen between 17 and 40).

### 4. Solver (`solver.py`)

Responsibilities:
- Implement backtracking with constraint propagation
- Respect fixed cells (givens + user-entered values)
- Timeout after 5 seconds
- Optionally count solutions (for uniqueness checking during generation)

```python
def solve(grid: list[list[int | None]], timeout: float = 5.0) -> list[list[int]] | None:
    """Returns solved grid or None if unsolvable. Raises TimeoutError if exceeds timeout."""

def has_unique_solution(grid: list[list[int | None]], timeout: float = 5.0) -> bool:
    """Returns True if the grid has exactly one solution."""
```

Algorithm:
1. Find the first empty cell (or return the grid if none — solved).
2. Determine valid candidates by eliminating values present in the same row, column, and box.
3. Try each candidate, recursing into the next empty cell.
4. Backtrack if no candidate works.
5. Check elapsed time at each recursion level; raise `TimeoutError` if exceeded.

### 5. Validator (`validator.py`)

Responsibilities:
- Check that a grid satisfies all Sudoku constraints
- Identify specific cells involved in conflicts
- Detect incomplete grids

```python
def validate(grid: list[list[int | None]]) -> dict:
    """Returns {"valid": bool, "complete": bool, "conflicts": list[tuple[int, int]]}"""
```

### 6. Frontend (`index.html`)

Responsibilities:
- Render the 9×9 grid with visual box separators
- Distinguish given cells (bold, non-editable) from user cells (normal weight, editable)
- Handle keyboard input (digits 1–9, backspace/delete)
- Reject non-digit input
- Call backend APIs and update the UI accordingly
- Display success/error messages
- Highlight conflicting cells on validation failure

## Data Models

### Grid Representation

The grid is a 9×9 two-dimensional list. Each cell is either an integer (1–9) or `None` (empty).

```python
Grid = list[list[int | None]]  # 9 rows × 9 columns
```

### Givens Mask

A 9×9 boolean matrix indicating which cells are pre-filled (given) and cannot be edited.

```python
GivensMask = list[list[bool]]  # True = given cell, False = user-editable
```

### Validation Result

```python
@dataclass
class ValidationResult:
    valid: bool        # True if no constraint violations
    complete: bool     # True if all cells are filled
    conflicts: list[tuple[int, int]]  # (row, col) pairs of conflicting cells
```

### API JSON Formats

**New Puzzle Response:**
```json
{
  "grid": [[5, 3, null, null, 7, null, null, null, null], ...],
  "givens": [[true, true, false, false, true, false, false, false, false], ...]
}
```

**Validate Request/Response:**
```json
// Request
{"grid": [[5, 3, 4, 6, 7, 8, 9, 1, 2], ...]}
// Response
{"valid": true, "complete": true, "conflicts": []}
```

**Solve Request/Response:**
```json
// Request
{"grid": [[5, 3, null, ...], ...], "givens": [[true, true, false, ...], ...]}
// Response
{"solved": true, "grid": [[5, 3, 4, 6, 7, 8, 9, 1, 2], ...], "error": null}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Generated puzzle has a unique solution

*For any* puzzle produced by the Puzzle_Generator, solving it should yield exactly one valid solution.

**Validates: Requirements 2.1**

### Property 2: Generated puzzle given count is within bounds

*For any* puzzle produced by the Puzzle_Generator, the number of non-empty cells (givens) should be at least 17 and at most 40.

**Validates: Requirements 2.2**

### Property 3: Cell input round-trip

*For any* grid state, any user-editable cell position, and any digit from 1 to 9, entering that digit into the cell and then reading the cell's value should return that same digit.

**Validates: Requirements 3.1, 3.2**

### Property 4: Given cell immutability

*For any* grid with given cells and any attempted modification to a given cell, the cell's value should remain equal to its original pre-filled value.

**Validates: Requirements 3.3**

### Property 5: Invalid input rejection

*For any* cell and any input that is not a digit from 1 to 9 (including empty/delete on an already-empty cell), the operation should leave the cell value unchanged from its state before the input attempt.

**Validates: Requirements 3.4, 3.5**

### Property 6: Validator accepts all valid complete grids

*For any* 9×9 grid where every row, column, and 3×3 box is a permutation of digits 1 through 9, the Validator should return valid=true and complete=true with no conflicts.

**Validates: Requirements 4.1**

### Property 7: Conflict identification correctness

*For any* complete grid that contains at least one duplicate value within a row, column, or 3×3 box, the Validator should return valid=false, and every cell participating in a duplicate should appear in the conflicts list.

**Validates: Requirements 4.3**

### Property 8: Incomplete grid detection

*For any* grid that contains at least one empty cell (None), the Validator should return complete=false.

**Validates: Requirements 4.4**

### Property 9: Solver preserves fixed cells

*For any* solvable grid with given cells and user-entered values, the Solver's solution should contain the exact same values at every position that was fixed (non-empty) in the input grid.

**Validates: Requirements 5.1, 5.2**

### Property 10: Unsolvable grid detection

*For any* grid that contains a contradiction (a duplicate digit in a row, column, or 3×3 box among the fixed cells), the Solver should return None (no solution found).

**Validates: Requirements 5.3**

### Property 11: Solver output is a valid complete grid

*For any* solvable grid, when the Solver returns a solution, that solution should pass the Validator with valid=true and complete=true.

**Validates: Requirements 5.5**

## Error Handling

| Scenario | Component | Behavior |
|----------|-----------|----------|
| Port already in use | Server startup | Print error message with port number, exit with non-zero status code |
| Puzzle generation timeout (>5s) | Puzzle Generator | Raise `TimeoutError`, handler returns JSON error response, client displays message |
| Solver timeout (>5s) | Solver | Raise `TimeoutError`, handler returns JSON error `{"solved": false, "error": "timeout"}` |
| Unsolvable grid | Solver | Return `None`, handler returns `{"solved": false, "error": "no solution"}` |
| Invalid JSON in request body | Request Handler | Return HTTP 400 with error message |
| Invalid grid dimensions in request | Request Handler | Return HTTP 400 with error message describing expected format |
| Invalid cell value (not 1–9 or null) in request | Request Handler | Return HTTP 400 with error message |
| Unknown route | Request Handler | Return HTTP 404 |
| Unexpected server error | Request Handler | Catch exception, return HTTP 500, log traceback to stderr |

### Timeout Implementation

Timeouts for the solver and generator are implemented using `time.time()` checks at each recursion level of the backtracking algorithm. This avoids threading complexity while ensuring the server remains responsive:

```python
import time

def solve(grid, timeout=5.0):
    deadline = time.time() + timeout
    
    def backtrack(grid):
        if time.time() > deadline:
            raise TimeoutError("Solver exceeded time limit")
        # ... backtracking logic
    
    try:
        return backtrack(grid)
    except TimeoutError:
        return None
```

## Testing Strategy

### Property-Based Tests (using Hypothesis)

The project will use the [Hypothesis](https://hypothesis.readthedocs.io/) library for property-based testing. Each correctness property maps to a single property-based test with a minimum of 100 iterations.

**Library**: `hypothesis` (added via `uv add --dev hypothesis`)
**Test runner**: `pytest` (added via `uv add --dev pytest`)
**Run command**: `uv run pytest`

Each property test will be tagged with a comment:
```python
# Feature: sudoku-web-app, Property 1: Generated puzzle has a unique solution
```

Property tests target the pure logic modules:
- `generator.py` — Properties 1, 2
- `validator.py` — Properties 6, 7, 8
- `solver.py` — Properties 9, 10, 11

Properties 3, 4, 5 (cell input) test grid state management logic which will be implemented as a pure function operating on the grid data structure.

### Unit Tests (Example-Based)

Unit tests cover:
- Server startup and routing (mocked HTTP)
- Specific known puzzles with known solutions
- UI-related behaviors (CSS classes, HTML structure) via response content checks
- Edge cases: port conflict, timeout scenarios (mocked time)
- API request/response format validation

### Test Organization

```
tests/
├── test_generator.py    # Property tests for puzzle generation
├── test_solver.py       # Property tests for solver correctness
├── test_validator.py    # Property tests for validation logic
├── test_grid.py         # Property tests for cell input logic
├── test_server.py       # Unit tests for HTTP handling
└── test_integration.py  # End-to-end tests with real HTTP calls
```

### Custom Hypothesis Strategies

Key generators needed for property tests:

- **valid_complete_grid**: Generates a random valid 9×9 Sudoku solution (via solver with random seed)
- **partial_grid_with_givens**: Generates a grid with some cells removed, plus a givens mask
- **invalid_grid**: Generates a grid with intentional constraint violations
- **grid_with_empty_cells**: Generates an incomplete grid (at least one None cell)
- **digit_1_to_9**: Generates integers in range [1, 9]
- **invalid_input**: Generates characters/strings that are not single digits 1–9

