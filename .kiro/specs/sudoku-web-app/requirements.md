# Requirements Document

## Introduction

A web-based Sudoku puzzle application built with Python. The application allows users to play Sudoku puzzles in their browser and includes an auto-solve feature that can complete any valid puzzle. The app prioritizes simplicity and ease of running — a single command should launch the web server and serve the game.

## Glossary

- **App**: The Python web application that serves the Sudoku game interface and handles puzzle logic
- **Grid**: A 9×9 Sudoku board consisting of 81 cells arranged in 9 rows and 9 columns
- **Cell**: A single position in the Grid that holds a value from 1–9 or is empty
- **Given_Cell**: A Cell whose value is pre-filled at puzzle start and cannot be modified by the user
- **Solver**: The component that implements the backtracking algorithm to find a valid solution for a Grid
- **Puzzle_Generator**: The component that creates new Sudoku puzzles with a unique solution
- **Validator**: The component that checks whether a Grid satisfies all Sudoku constraints (no duplicate values in any row, column, or 3×3 box)

## Requirements

### Requirement 1: Serve Web Interface

**User Story:** As a user, I want to open the Sudoku game in my browser, so that I can play without installing anything.

#### Acceptance Criteria

1. WHEN the App is started, THE App SHALL serve an HTML page accessible at http://localhost on a configurable port that defaults to 8080 if not specified
2. THE App SHALL render a 9×9 Grid where the borders between 3×3 boxes are visually thicker than the borders between individual Cells within a box
3. THE App SHALL display Given_Cell values as non-editable text rendered in bold font weight, while user-entered values are rendered in normal font weight
4. IF the configured port is already in use, THEN THE App SHALL display an error message indicating the port conflict and exit

### Requirement 2: Puzzle Generation

**User Story:** As a user, I want to get a new Sudoku puzzle, so that I can start a fresh game.

#### Acceptance Criteria

1. WHEN the user requests a new puzzle, THE Puzzle_Generator SHALL produce a Grid with exactly one valid solution within 5 seconds
2. THE Puzzle_Generator SHALL provide puzzles with a minimum of 17 and a maximum of 40 Given_Cells
3. WHEN a new puzzle is generated, THE App SHALL clear all user-entered Cell values and validation indicators from the Grid and display the new puzzle's Given_Cells
4. IF the Puzzle_Generator fails to produce a valid puzzle within 5 seconds, THEN THE App SHALL display an error message indicating puzzle generation failed and retain the current Grid state

### Requirement 3: Cell Input

**User Story:** As a user, I want to enter numbers into empty cells, so that I can attempt to solve the puzzle.

#### Acceptance Criteria

1. WHEN the user selects an empty Cell or a Cell previously filled by the user, THE App SHALL allow the user to enter a digit from 1 to 9, replacing any existing user-entered value in that Cell
2. WHEN the user enters a value in a Cell, THE App SHALL store that value in the Grid state and display it in the corresponding Cell position
3. WHEN the user selects a Given_Cell, THE App SHALL not provide an input mechanism for that Cell and SHALL retain the Cell's pre-filled value unchanged
4. WHEN the user deletes the content of a user-filled Cell (e.g., via backspace or delete key), THE App SHALL remove the value and return the Cell to an empty state
5. IF the user attempts to enter a character that is not a digit from 1 to 9, THEN THE App SHALL reject the input and leave the Cell value unchanged

### Requirement 4: Validation

**User Story:** As a user, I want to know if my solution is correct, so that I can confirm I solved the puzzle.

#### Acceptance Criteria

1. WHEN the user requests validation, THE Validator SHALL check whether every row, column, and 3×3 box contains exactly the digits 1 through 9 with no duplicates
2. WHEN validation completes and the Grid is valid and complete, THE App SHALL display a success message to the user
3. IF validation detects constraint violations, THEN THE App SHALL visually highlight each Cell that participates in a duplicate value within its row, column, or 3×3 box
4. IF the user requests validation and the Grid contains one or more empty Cells, THEN THE App SHALL indicate that the puzzle is incomplete without performing full constraint checking on unfilled positions

### Requirement 5: Auto-Solve

**User Story:** As a user, I want the application to solve the puzzle for me, so that I can see the correct solution when I'm stuck.

#### Acceptance Criteria

1. WHEN the user triggers auto-solve, THE Solver SHALL find a valid solution for the current Grid using a backtracking algorithm, treating all Given_Cells and user-entered values as fixed constraints that cannot be changed
2. WHEN the Solver finds a solution, THE App SHALL fill all empty Cells with the solved values while preserving all Given_Cells and user-entered values unchanged
3. IF the current Grid state has no valid solution (due to user errors), THEN THE App SHALL display an error message indicating the puzzle cannot be solved in its current state and SHALL leave the Grid unchanged
4. IF the Solver does not find a solution within 5 seconds, THEN THE App SHALL stop the solve attempt and display an error message indicating the operation timed out
5. WHEN the Solver completes successfully, THE Validator SHALL confirm the resulting Grid contains exactly the digits 1 through 9 in every row, column, and 3×3 box with no duplicates

### Requirement 6: Minimal Startup

**User Story:** As a user, I want to start the app with a single command, so that I can begin playing immediately.

#### Acceptance Criteria

1. THE App SHALL start with a single terminal command using `uv run` with no prior manual setup steps required beyond having `uv` installed
2. WHEN the App starts successfully, THE App SHALL print the served URL (including port number) to the terminal within 10 seconds of the command being executed
3. THE App SHALL require no external database or service dependencies beyond Python and its packages managed by `uv`
4. IF the configured port is unavailable at startup, THEN THE App SHALL exit with an error message indicating the port conflict
