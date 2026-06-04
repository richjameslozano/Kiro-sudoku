# Implementation Plan: Sudoku Web App

## Overview

Build a browser-based Sudoku application with a Python backend using the stdlib `http.server` module. The backend handles puzzle generation, validation, and solving via JSON APIs. The frontend is a single HTML page with vanilla JS/CSS. The project uses `uv` for package management and prioritizes minimal, prototype-speed implementation.

## Tasks

- [x] 1. Initialize project and implement core data structures
  - [x] 1.1 Initialize project with uv and create directory structure
    - Run `uv init` to create the project
    - Add dev dependencies: `uv add --dev hypothesis pytest`
    - Create source files: `app.py`, `solver.py`, `generator.py`, `validator.py`
    - Create `tests/` directory with `__init__.py`
    - _Requirements: 6.1, 6.3_

  - [x] 1.2 Implement grid data model and cell input logic
    - Define `Grid` type alias (`list[list[int | None]]`) and `GivensMask` type alias (`list[list[bool]]`)
    - Implement `set_cell(grid, givens, row, col, value)` function that enforces given-cell immutability and digit validation (1-9 only)
    - Implement `clear_cell(grid, givens, row, col)` function that clears user-editable cells
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

- [x] 2. Implement Solver
  - [x] 2.1 Implement backtracking solver with timeout
    - Implement `solve(grid, timeout=5.0)` function that returns a solved grid or `None`
    - Implement `has_unique_solution(grid, timeout=5.0)` function for puzzle generation
    - Use `time.time()` deadline checks at each recursion level
    - Raise `TimeoutError` when exceeding the timeout
    - _Requirements: 5.1, 5.2, 5.3, 5.4_

  - [x] 2.2 Write property test: Solver preserves fixed cells
    - **Property 9: Solver preserves fixed cells**
    - **Validates: Requirements 5.1, 5.2**

  - [x] 2.3 Write property test: Unsolvable grid detection
    - **Property 10: Unsolvable grid detection**
    - **Validates: Requirements 5.3**

  - [x] 2.4 Write property test: Solver output is a valid complete grid
    - **Property 11: Solver output is a valid complete grid**
    - **Validates: Requirements 5.5**

- [x] 3. Implement Validator
  - [x] 3.1 Implement validation logic
    - Implement `validate(grid)` function returning `{"valid": bool, "complete": bool, "conflicts": list[tuple[int, int]]}`
    - Check rows, columns, and 3×3 boxes for duplicate values
    - Detect incomplete grids (cells with `None`)
    - Return all conflicting cell positions
    - _Requirements: 4.1, 4.2, 4.3, 4.4_

  - [x] 3.2 Write property test: Validator accepts all valid complete grids
    - **Property 6: Validator accepts all valid complete grids**
    - **Validates: Requirements 4.1**

  - [x] 3.3 Write property test: Conflict identification correctness
    - **Property 7: Conflict identification correctness**
    - **Validates: Requirements 4.3**

  - [x] 3.4 Write property test: Incomplete grid detection
    - **Property 8: Incomplete grid detection**
    - **Validates: Requirements 4.4**

- [x] 4. Implement Puzzle Generator
  - [x] 4.1 Implement puzzle generation with unique solution guarantee
    - Implement `generate_puzzle(timeout=5.0)` returning `(grid, givens_mask)`
    - Fill diagonal 3×3 boxes with random permutations
    - Solve the remainder using the solver with randomized candidates
    - Remove cells one-at-a-time, verifying unique solvability after each removal
    - Stop when givens count is between 17 and 40
    - Raise `TimeoutError` if exceeding the timeout
    - _Requirements: 2.1, 2.2, 2.4_

  - [x] 4.2 Write property test: Generated puzzle has a unique solution
    - **Property 1: Generated puzzle has a unique solution**
    - **Validates: Requirements 2.1**

  - [x] 4.3 Write property test: Generated puzzle given count is within bounds
    - **Property 2: Generated puzzle given count is within bounds**
    - **Validates: Requirements 2.2**

- [x] 5. Checkpoint - Core logic complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement HTTP server and API routes
  - [x] 6.1 Implement request handler and server startup
    - Create `SudokuHandler` subclass of `BaseHTTPRequestHandler`
    - Implement `do_GET` to serve the HTML page at `/`
    - Implement `do_POST` to route `/api/new-puzzle`, `/api/validate`, `/api/solve`
    - Parse JSON request bodies, return JSON responses with appropriate status codes
    - Handle errors: invalid JSON (400), unknown routes (404), server errors (500)
    - _Requirements: 1.1, 1.4, 6.1, 6.2, 6.3_

  - [x] 6.2 Implement main entry point with port configuration
    - Parse port from command-line argument (default 8080)
    - Start `HTTPServer` on the configured port
    - Print served URL to stdout on successful start
    - Catch `OSError` for port conflicts, print error, and exit with non-zero code
    - _Requirements: 1.1, 1.4, 6.1, 6.2, 6.4_

- [x] 7. Implement Frontend
  - [x] 7.1 Create the HTML/CSS/JS frontend page
    - Build a single `index.html` file with embedded CSS and JS
    - Render 9×9 grid with thicker borders between 3×3 boxes
    - Style given cells as bold and non-editable; user cells as normal weight and editable
    - Handle keyboard input: accept digits 1-9, reject other characters, handle backspace/delete
    - Add buttons: "New Puzzle", "Validate", "Solve"
    - _Requirements: 1.2, 1.3, 3.1, 3.2, 3.3, 3.4, 3.5_

  - [x] 7.2 Wire frontend to backend APIs
    - Implement `fetchNewPuzzle()` that calls `POST /api/new-puzzle` and updates the grid
    - Implement `validateGrid()` that calls `POST /api/validate` and displays results/highlights conflicts
    - Implement `solveGrid()` that calls `POST /api/solve` and fills in the solution
    - Display success/error messages for all operations
    - Clear validation indicators when a new puzzle is generated
    - _Requirements: 2.3, 2.4, 4.2, 4.3, 4.4, 5.2, 5.3, 5.4_

- [x] 8. Checkpoint - Full integration complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 9. Cell input property tests
  - [x] 9.1 Write property test: Cell input round-trip
    - **Property 3: Cell input round-trip**
    - **Validates: Requirements 3.1, 3.2**

  - [x] 9.2 Write property test: Given cell immutability
    - **Property 4: Given cell immutability**
    - **Validates: Requirements 3.3**

  - [x] 9.3 Write property test: Invalid input rejection
    - **Property 5: Invalid input rejection**
    - **Validates: Requirements 3.4, 3.5**

- [x] 10. Final checkpoint
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties from the design document
- The project uses `uv` for all package management — no pip/poetry/conda
- All Python logic uses stdlib where possible; only dev dependencies are hypothesis and pytest
- Frontend is a single HTML file served by the Python backend

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["1.2", "3.1"] },
    { "id": 2, "tasks": ["2.1", "3.2", "3.3", "3.4"] },
    { "id": 3, "tasks": ["2.2", "2.3", "2.4", "4.1", "9.1", "9.2", "9.3"] },
    { "id": 4, "tasks": ["4.2", "4.3", "6.1"] },
    { "id": 5, "tasks": ["6.2", "7.1"] },
    { "id": 6, "tasks": ["7.2"] }
  ]
}
```
