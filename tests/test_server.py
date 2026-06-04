"""Unit tests for the HTTP request handler."""

import json
from http.server import HTTPServer
from io import BytesIO
from unittest.mock import patch

import pytest

from app import SudokuHandler, _is_valid_grid


class MockRequest:
    """Minimal mock for a socket-like request object."""

    def __init__(self, method: str, path: str, body: bytes = b""):
        self.method = method
        self.path = path
        self.body = body

    def makefile(self, mode, buffering=None):
        if "r" in mode:
            request_line = f"{self.method} {self.path} HTTP/1.1\r\n"
            headers = f"Content-Length: {len(self.body)}\r\n\r\n"
            return BytesIO((request_line + headers).encode("utf-8") + self.body)
        elif "w" in mode:
            return BytesIO()
        return BytesIO()


def _make_handler(method: str, path: str, body: dict | None = None) -> SudokuHandler:
    """Create a SudokuHandler instance with a mocked request."""
    body_bytes = json.dumps(body).encode("utf-8") if body is not None else b""

    request_line = f"{method} {path} HTTP/1.1\r\n"
    headers = f"Host: localhost\r\nContent-Length: {len(body_bytes)}\r\n\r\n"
    raw = (request_line + headers).encode("utf-8") + body_bytes

    handler = SudokuHandler.__new__(SudokuHandler)
    handler.rfile = BytesIO(raw)
    handler.rfile.seek(len(request_line.encode("utf-8")) + len(headers.encode("utf-8")))

    # Set up the write file
    handler.wfile = BytesIO()

    # Parse the request line and headers manually
    handler.requestline = f"{method} {path} HTTP/1.1"
    handler.command = method
    handler.path = path

    from http.client import HTTPMessage
    from email.parser import Parser

    header_str = f"Host: localhost\r\nContent-Length: {len(body_bytes)}\r\n"
    handler.headers = Parser().parsestr(header_str)

    # Set rfile to just the body
    handler.rfile = BytesIO(body_bytes)

    handler.request_version = "HTTP/1.1"
    handler.close_connection = True

    return handler


def _get_response(handler: SudokuHandler) -> tuple[int, dict | str]:
    """Extract the response from the handler's wfile."""
    handler.wfile.seek(0)
    raw = handler.wfile.read().decode("utf-8")

    # Parse status line
    status_line = raw.split("\r\n")[0]
    status_code = int(status_line.split(" ")[1])

    # Find body (after \r\n\r\n)
    parts = raw.split("\r\n\r\n", 1)
    body_str = parts[1] if len(parts) > 1 else ""

    # Check Content-Type header (in headers section only, not body)
    headers_section = parts[0] if parts else ""
    header_lines = headers_section.split("\r\n")[1:]  # skip status line
    content_type = ""
    for line in header_lines:
        if line.lower().startswith("content-type:"):
            content_type = line.split(":", 1)[1].strip()
            break

    if "application/json" in content_type:
        return status_code, json.loads(body_str)
    return status_code, body_str


class TestGetRoutes:
    """Tests for GET request handling."""

    def test_get_root_returns_200(self):
        handler = _make_handler("GET", "/")
        handler.do_GET()
        status, body = _get_response(handler)
        assert status == 200

    def test_get_root_returns_html(self):
        handler = _make_handler("GET", "/")
        handler.do_GET()
        handler.wfile.seek(0)
        raw = handler.wfile.read().decode("utf-8")
        assert "text/html" in raw

    def test_get_unknown_route_returns_404(self):
        handler = _make_handler("GET", "/unknown")
        handler.do_GET()
        status, body = _get_response(handler)
        assert status == 404
        assert body["error"] == "Not found"


class TestPostRoutes:
    """Tests for POST request routing."""

    def test_post_unknown_route_returns_404(self):
        handler = _make_handler("POST", "/api/unknown", {})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 404
        assert body["error"] == "Not found"

    def test_post_invalid_json_returns_400(self):
        handler = _make_handler("POST", "/api/validate")
        # Override rfile with invalid JSON
        invalid_body = b"not valid json{{{"
        handler.rfile = BytesIO(invalid_body)
        handler.headers.replace_header("Content-Length", str(len(invalid_body)))
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 400
        assert body["error"] == "Invalid JSON"


class TestNewPuzzleEndpoint:
    """Tests for /api/new-puzzle endpoint."""

    @patch("app.generate_puzzle")
    def test_new_puzzle_returns_grid_and_givens(self, mock_gen):
        # Use a fixed puzzle to avoid slow/flaky generation
        mock_grid = [[None] * 9 for _ in range(9)]
        mock_grid[0][0] = 5
        mock_givens = [[False] * 9 for _ in range(9)]
        mock_givens[0][0] = True
        mock_gen.return_value = (mock_grid, mock_givens)

        handler = _make_handler("POST", "/api/new-puzzle", {})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 200
        assert "grid" in body
        assert "givens" in body
        assert len(body["grid"]) == 9
        assert len(body["givens"]) == 9

    @patch("app.generate_puzzle", side_effect=TimeoutError("timeout"))
    def test_new_puzzle_timeout_returns_error(self, mock_gen):
        handler = _make_handler("POST", "/api/new-puzzle", {})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 500
        assert "error" in body


class TestValidateEndpoint:
    """Tests for /api/validate endpoint."""

    def test_validate_valid_grid(self):
        # A known valid complete grid
        grid = [
            [5, 3, 4, 6, 7, 8, 9, 1, 2],
            [6, 7, 2, 1, 9, 5, 3, 4, 8],
            [1, 9, 8, 3, 4, 2, 5, 6, 7],
            [8, 5, 9, 7, 6, 1, 4, 2, 3],
            [4, 2, 6, 8, 5, 3, 7, 9, 1],
            [7, 1, 3, 9, 2, 4, 8, 5, 6],
            [9, 6, 1, 5, 3, 7, 2, 8, 4],
            [2, 8, 7, 4, 1, 9, 6, 3, 5],
            [3, 4, 5, 2, 8, 6, 1, 7, 9],
        ]
        handler = _make_handler("POST", "/api/validate", {"grid": grid})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 200
        assert body["valid"] is True
        assert body["complete"] is True
        assert body["conflicts"] == []

    def test_validate_missing_grid_returns_400(self):
        handler = _make_handler("POST", "/api/validate", {})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 400
        assert "grid" in body["error"].lower()

    def test_validate_invalid_grid_format_returns_400(self):
        handler = _make_handler("POST", "/api/validate", {"grid": [[1, 2, 3]]})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 400


class TestSolveEndpoint:
    """Tests for /api/solve endpoint."""

    def test_solve_solvable_grid(self):
        # A simple grid with one empty cell
        grid = [
            [5, 3, 4, 6, 7, 8, 9, 1, 2],
            [6, 7, 2, 1, 9, 5, 3, 4, 8],
            [1, 9, 8, 3, 4, 2, 5, 6, 7],
            [8, 5, 9, 7, 6, 1, 4, 2, 3],
            [4, 2, 6, 8, 5, 3, 7, 9, 1],
            [7, 1, 3, 9, 2, 4, 8, 5, 6],
            [9, 6, 1, 5, 3, 7, 2, 8, 4],
            [2, 8, 7, 4, 1, 9, 6, 3, 5],
            [3, 4, 5, 2, 8, 6, 1, 7, None],
        ]
        handler = _make_handler("POST", "/api/solve", {"grid": grid})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 200
        assert body["solved"] is True
        assert body["grid"][8][8] == 9
        assert body["error"] is None

    def test_solve_unsolvable_grid(self):
        # Grid with contradictions
        grid = [
            [5, 5, None, None, None, None, None, None, None],
            [None] * 9,
            [None] * 9,
            [None] * 9,
            [None] * 9,
            [None] * 9,
            [None] * 9,
            [None] * 9,
            [None] * 9,
        ]
        handler = _make_handler("POST", "/api/solve", {"grid": grid})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 200
        assert body["solved"] is False
        assert body["error"] == "no solution"

    def test_solve_missing_grid_returns_400(self):
        handler = _make_handler("POST", "/api/solve", {})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 400

    @patch("app.solve", side_effect=TimeoutError("timeout"))
    def test_solve_timeout_returns_error(self, mock_solve):
        grid = [[None] * 9 for _ in range(9)]
        handler = _make_handler("POST", "/api/solve", {"grid": grid})
        handler.do_POST()
        status, body = _get_response(handler)
        assert status == 200
        assert body["solved"] is False
        assert body["error"] == "timeout"


class TestMainEntryPoint:
    """Tests for the main() entry point with port configuration."""

    def test_main_prints_url_with_default_port(self, capsys):
        """Test that main prints the served URL on successful start."""
        with patch("app.HTTPServer") as mock_server_cls:
            mock_server = mock_server_cls.return_value
            mock_server.serve_forever.side_effect = KeyboardInterrupt
            from app import main

            main(8080)
            captured = capsys.readouterr()
            assert "http://localhost:8080" in captured.out

    def test_main_prints_url_with_custom_port(self, capsys):
        """Test that main prints the served URL with a custom port."""
        with patch("app.HTTPServer") as mock_server_cls:
            mock_server = mock_server_cls.return_value
            mock_server.serve_forever.side_effect = KeyboardInterrupt
            from app import main

            main(9090)
            captured = capsys.readouterr()
            assert "http://localhost:9090" in captured.out

    def test_main_exits_on_port_conflict(self, capsys):
        """Test that main exits with non-zero code on OSError."""
        with patch("app.HTTPServer", side_effect=OSError("Address already in use")):
            from app import main

            with pytest.raises(SystemExit) as exc_info:
                main(8080)
            assert exc_info.value.code == 1
            captured = capsys.readouterr()
            assert "8080" in captured.out
            assert "error" in captured.out.lower()

    def test_main_starts_server_on_given_port(self):
        """Test that main creates HTTPServer with the specified port."""
        with patch("app.HTTPServer") as mock_server_cls:
            mock_server = mock_server_cls.return_value
            mock_server.serve_forever.side_effect = KeyboardInterrupt
            from app import main

            main(4567)
            mock_server_cls.assert_called_once_with(("", 4567), SudokuHandler)

    def test_main_calls_serve_forever(self):
        """Test that main starts serving after creating the server."""
        with patch("app.HTTPServer") as mock_server_cls:
            mock_server = mock_server_cls.return_value
            mock_server.serve_forever.side_effect = KeyboardInterrupt
            from app import main

            main(8080)
            mock_server.serve_forever.assert_called_once()

    def test_main_shuts_down_on_keyboard_interrupt(self):
        """Test that main gracefully shuts down on KeyboardInterrupt."""
        with patch("app.HTTPServer") as mock_server_cls:
            mock_server = mock_server_cls.return_value
            mock_server.serve_forever.side_effect = KeyboardInterrupt
            from app import main

            main(8080)
            mock_server.shutdown.assert_called_once()


class TestGridValidation:
    """Tests for the _is_valid_grid helper function."""

    def test_valid_complete_grid(self):
        grid = [[1] * 9 for _ in range(9)]
        assert _is_valid_grid(grid) is True

    def test_valid_grid_with_nones(self):
        grid = [[None] * 9 for _ in range(9)]
        assert _is_valid_grid(grid) is True

    def test_invalid_not_a_list(self):
        assert _is_valid_grid("not a list") is False

    def test_invalid_wrong_row_count(self):
        assert _is_valid_grid([[1] * 9 for _ in range(8)]) is False

    def test_invalid_wrong_col_count(self):
        grid = [[1] * 9 for _ in range(9)]
        grid[0] = [1] * 8
        assert _is_valid_grid(grid) is False

    def test_invalid_cell_value_zero(self):
        grid = [[1] * 9 for _ in range(9)]
        grid[0][0] = 0
        assert _is_valid_grid(grid) is False

    def test_invalid_cell_value_ten(self):
        grid = [[1] * 9 for _ in range(9)]
        grid[0][0] = 10
        assert _is_valid_grid(grid) is False

    def test_invalid_cell_value_string(self):
        grid = [[1] * 9 for _ in range(9)]
        grid[0][0] = "x"
        assert _is_valid_grid(grid) is False
