# PricingMotor

A deterministic, auditable, and high-speed pricing engine in Python — without AI/ML.

## Why It Exists

Calculating prices across multiple dimensions (stock level, demand/traffic, customer segment, promotions, cost basis) in milliseconds without errors is hard — especially when every price adjustment must remain transparent and traceable.

**PricingMotor** solves this with a 100% deterministic rule and formula engine, built-in margin and cost guardrails, reproducible What-If simulations, and a detailed calculation trace (`trace`). The project is successful when the core engine runs predictably in production with low latency and zero pricing or margin violations, and every calculated price can be fully explained after the fact.

## Core Principles

- **100% Deterministic:** Identical inputs and rule versions always produce the exact same output.
- **Full Explainability:** Every calculation produces a step-by-step `TraceStep` log showing which rule modified the price, why, and by how much.
- **Exact Financial Arithmetic:** Uses `Decimal` throughout to avoid floating-point rounding errors.
- **Zero-Dependency Core:** Built in pure Python with no external runtime dependencies.

## Development & Running

This project uses Poetry for dependency and environment management.

```bash
# Install dependencies
poetry install

# Run tests
poetry run pytest

# Type checking and linting
poetry run mypy src tests
poetry run ruff check .