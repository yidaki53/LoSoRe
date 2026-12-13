# Infographic Generation

**Professional infographic generation from structured facts** — no AI slop, just clean, accurate visualizations.

---

## Overview

Transform structured data (YAML/JSON) into production-ready infographics using a **principled design system**:

- **Pixel-perfect layout** with 8px baseline grid
- **Professional typography** (Inter + JetBrains Mono)
- **Colorblind-safe palettes** with semantic meaning
- **Auto-layout** for charts, timelines, flowcharts, comparisons
- **Multi-output**: PNG, SVG, PDF, MP4, HTML

---

## Installation

```bash
# Clone the repo
git clone <repo-url>
cd infographic-gen

# Install with UV (uses uv.lock for reproducible builds)
uv sync

# Install dev tools (optional)
uv sync --extra dev
```

---

## Quick Start

```bash
# Render a static infographic
infographic-gen render facts.yaml --template executive-summary --output result.png

# Create an animated explainer
infographic-gen animate facts.yaml --scene timeline --output video.mp4

# Preview in terminal (rich + SVG)
infographic-gen preview facts.yaml
```

---

## Fact Schema

Input facts are structured YAML/JSON files following the `FactBundle` schema:

```yaml
title: "Liero Recovery Progress"
subtitle: "48/295 functions verified (16.3%)"
sections:
  - type: summary
    label: "Verification Rate"
    value: "16.3%"
    trend: "up"
    delta: "+3.1%"
  - type: bar_chart
    data:
      - label: "Verified"
        value: 48
        color: "#4ADE80"
      - label: "Remaining"
        value: 247
        color: "#FCA5A5"
  - type: timeline
    milestones:
      - { date: "2024-11-15", label: "Initial recovery", value: 39 }
      - { date: "2024-11-27", label: "Relaxed oracle", value: 45 }
      - { date: "2024-11-29", label: "Single-byte AX fix", value: 48 }
```

See `examples/facts/` for complete examples.

---

## Development

```bash
# Install in editable mode with dev deps
uv pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Run tests
pytest

# Format code
ruff check --fix
black .
```

---

## CI/CD

GitHub Actions automatically:
- Runs tests on PRs
- Renders visual regression tests
- Publishes artifacts to releases
- Lints and types checks

---

## Design Philosophy

> "Good infographics don't decorate — they **reveal**."

- **No AI slop**: Every element is intentional, data-driven
- **Accessibility first**: WCAG AA contrast, alt text generation
- **Semantic clarity**: Visual hierarchy matches information hierarchy
- **Reproducible**: Same input → same output (no randomness)
- **Extensible**: Add new visualizations via plugins

---

## License

MIT