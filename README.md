<div align="center">

# dev-squad

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![License](https://img.shields.io/github/license/Eli-Mira/dev-squad)
![CI](https://img.shields.io/github/actions/workflow/status/Eli-Mira/dev-squad/ci.yml?branch=main&logo=github)

A 4-agent code review pipeline that scans your repository and reports findings across architecture, quality, security, and design.

</div>

## What it does

`dev-squad` runs four specialized reviewers in parallel over your codebase:

| Agent | Focus |
|-------|-------|
| Architect | Architecture boundaries, module coupling, missing abstractions |
| Security | Hardcoded secrets, OWASP patterns, injection risks |
| Quality | Code style, duplication, complexity, maintainability |
| Design | API consistency, naming, UI/UX patterns |

Each agent produces structured findings with risk tier (BUG / RISKY / CAREFUL / SAFE), location, description, and a suggested fix. Findings are deduplicated and sorted by severity.

## Quick start

```bash
# Clone and install
git clone https://github.com/Eli-Mira/dev-squad.git
cd dev-squad
pip install -r requirements.txt
pip install -e .

# Run on a target directory (full scan)
python -m src.dev_squad_pipeline --target /path/to/project --focus all

# Run only security review on last commit changes
python -m src.dev_squad_pipeline --target /path/to/project --focus security --scope last-commit

# Output as JSON for scripting
python -m src.dev_squad_pipeline --target /path/to/project --json
```

### CLI options

| Flag | Description | Default |
|------|-------------|---------|
| `--target` | Directory to scan | `.` |
| `--focus` | Review focus: `all`, `security`, `quality`, `architecture`, `design` | `all` |
| `--scope` | Scan scope: `full` (entire tree) or `last-commit` (git diff) | `full` |
| `--dry-run` | Report only, no fixes | `false` |
| `--json` | Machine-readable JSON output | `false` |

## Example output

```
════════════════════════════════════════════════════════════
  DEV SQUAD REPORT — /path/to/project
  Focus: all | Files reviewed: 47
  Duration: 0.8s | Findings: 3
════════════════════════════════════════════════════════════

⚠️  BUGS — 1 issue(s)

  [src/auth.py:42] Potential hardcoded API key
    Fix: Move to environment variable

🔴 RISKY — Needs human review (1)

  [src/api/routes.py:15] SQL injection risk in raw query
    Raw SQL with string interpolation detected

🟢 SAFE — Auto-applicable (1)

  [tests/conftest.py:8] Unused import: pytest
    Fix: Remove unused import
```

## Architecture

```mermaid
flowchart LR
    A[CLI Entry] --> B[Scan Files]
    B --> C{Fan-out Reviewers}
    C --> D[Architect]
    C --> E[Quality]
    C --> F[Security]
    C --> G[Design]
    D --> H[Aggregate & Deduplicate]
    E --> H
    F --> H
    G --> H
    H --> I[Format Report]
    I --> J[Print / JSON]
```

**Project structure**

```
dev-squad/
├── .github/workflows/ci.yml      # CI pipeline
├── scripts/
│   └── dev_squad.py              # Legacy CLI (scan + format)
├── src/
│   └── dev_squad_pipeline.py     # Core pipeline (LangGraph-style)
├── tests/
│   └── test_pipeline.py          # Unit + integration tests
├── requirements.txt              # click, pydantic, rich
├── setup.sh / setup.bat          # One-shot install scripts
├── SECURITY.md                   # Vulnerability reporting
├── LICENSE                       # MIT
└── README.md                     # This file
```

## Running tests

```bash
pip install pytest pytest-asyncio
python -m pytest tests/ -v
```

## Extending reviewers

Each reviewer is an async function in `src/dev_squad_pipeline.py` that takes a `SquadState` and returns `{"findings": [...]}`. To add a new reviewer:

1. Add an async function `review_<name>(state) -> dict`
2. Register it in `node_review` under the appropriate `--focus` flag
3. Add a corresponding test in `tests/test_pipeline.py`

## Requirements

- Python 3.12+
- Git (for `--scope last-commit`)

## License

MIT — see [LICENSE](LICENSE)

## Security

See [SECURITY.md](SECURITY.md) for vulnerability reporting.
