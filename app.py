"""Sudoku web application - HTTP server entry point."""

import json
import os
import sys
import traceback
from http.server import BaseHTTPRequestHandler, HTTPServer

from generator import generate_puzzle
from solver import solve
from validator import validate


class SudokuHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the Sudoku web application."""

    def do_GET(self) -> None:
        """Serve the HTML page at /."""
        if self.path == "/":
            self._serve_html()
        else:
            self._send_json_response(404, {"error": "Not found"})

    def do_POST(self) -> None:
        """Route POST requests to API handlers."""
        routes = {
            "/api/new-puzzle": self._handle_new_puzzle,
            "/api/validate": self._handle_validate,
            "/api/solve": self._handle_solve,
        }

        handler = routes.get(self.path)
        if handler is None:
            self._send_json_response(404, {"error": "Not found"})
            return

        try:
            body = self._parse_json_body()
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json_response(400, {"error": "Invalid JSON"})
            return

        try:
            handler(body)
        except Exception:
            traceback.print_exc()
            self._send_json_response(500, {"error": "Internal server error"})

    def _serve_html(self) -> None:
        """Serve index.html if it exists, otherwise a placeholder."""
        html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
        try:
            with open(html_path, "r", encoding="utf-8") as f:
                content = f.read()
        except FileNotFoundError:
            content = "<html><body><h1>Sudoku</h1><p>Frontend not yet available.</p></body></html>"

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content.encode("utf-8"))))
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def _handle_new_puzzle(self, body: dict) -> None:
        """Generate a new puzzle and return it."""
        try:
            grid, givens = generate_puzzle()
        except TimeoutError:
            self._send_json_response(500, {
                "error": "Puzzle generation timed out. Please try again."
            })
            return

        self._send_json_response(200, {"grid": grid, "givens": givens})

    def _handle_validate(self, body: dict) -> None:
        """Validate the submitted grid."""
        grid = body.get("grid")
        if grid is None:
            self._send_json_response(400, {"error": "Missing 'grid' field"})
            return

        if not _is_valid_grid(grid):
            self._send_json_response(400, {"error": "Invalid grid format. Expected 9x9 array of integers 1-9 or null."})
            return

        result = validate(grid)
        # Convert conflict tuples to lists for JSON serialization
        result["conflicts"] = [list(c) for c in result["conflicts"]]
        self._send_json_response(200, result)

    def _handle_solve(self, body: dict) -> None:
        """Solve the submitted grid."""
        grid = body.get("grid")
        if grid is None:
            self._send_json_response(400, {"error": "Missing 'grid' field"})
            return

        if not _is_valid_grid(grid):
            self._send_json_response(400, {"error": "Invalid grid format. Expected 9x9 array of integers 1-9 or null."})
            return

        givens = body.get("givens")

        try:
            solution = solve(grid)
        except TimeoutError:
            self._send_json_response(200, {"solved": False, "grid": None, "error": "timeout"})
            return

        if solution is None:
            self._send_json_response(200, {"solved": False, "grid": None, "error": "no solution"})
            return

        self._send_json_response(200, {"solved": True, "grid": solution, "error": None})

    def _parse_json_body(self) -> dict:
        """Read and parse the JSON request body."""
        content_length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(content_length)
        if not raw:
            return {}
        return json.loads(raw.decode("utf-8"))

    def _send_json_response(self, status: int, data: dict) -> None:
        """Send a JSON response with the given status code."""
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        """Suppress default request logging to keep output clean."""
        pass


def _is_valid_grid(grid) -> bool:
    """Validate that the grid is a 9x9 list of int (1-9) or None."""
    if not isinstance(grid, list) or len(grid) != 9:
        return False
    for row in grid:
        if not isinstance(row, list) or len(row) != 9:
            return False
        for cell in row:
            if cell is not None and (not isinstance(cell, int) or cell < 1 or cell > 9):
                return False
    return True


def main(port: int = 8080) -> None:
    """Entry point. Starts the HTTP server on the given port."""
    try:
        server = HTTPServer(("", port), SudokuHandler)
    except OSError as e:
        print(f"Error: cannot start server on port {port} - {e}")
        sys.exit(1)

    print(f"Serving on http://localhost:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    port = 8080
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"Error: invalid port number '{sys.argv[1]}'")
            sys.exit(1)
    main(port)
