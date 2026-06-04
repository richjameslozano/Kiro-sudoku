# Tech Stack

## Language

- Python (default choice unless another language is clearly more efficient for the task)

## Package & Environment Management

- **uv** — used for dependency management, virtual environments, and running scripts
- Do NOT use pip, poetry, or conda

## Common Commands

| Task               | Command                  |
|--------------------|--------------------------|
| Init project       | `uv init`                |
| Add dependency     | `uv add <package>`       |
| Remove dependency  | `uv remove <package>`    |
| Run script         | `uv run python <file>`   |
| Sync environment   | `uv sync`                |

## Development Philosophy

- Keep implementations minimal — prioritize prototyping speed over polish.
- Avoid over-engineering. Start simple, iterate only when needed.
- Prefer stdlib solutions before reaching for third-party packages.
- Only introduce complexity when there's a clear, immediate benefit.
