# Modern Data Engineering Pipelines (Polars, DuckDB & Pydantic v2)

[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://github.com/sihledube17/modern-data-engineering-pipelines)
[![Polars](https://img.shields.io/badge/Polars-Vectorized_DataFrames-CD792C?logo=polars&logoColor=white)](https://github.com/sihledube17/modern-data-engineering-pipelines)
[![DuckDB](https://img.shields.io/badge/DuckDB-In_Process_OLAP-FFF000?logo=duckdb&logoColor=black)](https://github.com/sihledube17/modern-data-engineering-pipelines)
[![Pydantic v2](https://img.shields.io/badge/Pydantic_v2-Data_Contracts-E92063?logo=pydantic&logoColor=white)](https://github.com/sihledube17/modern-data-engineering-pipelines)
[![Pytest](https://img.shields.io/badge/Pytest-Passing-0A9EDC?logo=pytest&logoColor=white)](https://github.com/sihledube17/modern-data-engineering-pipelines)

A high-performance Python 3.12+ Data Engineering pipeline suite demonstrating **strict ingestion Data Contracts (`Pydantic v2`)**, **Dead-Letter Queue (DLQ) fault isolation**, **vectorized DataFrame transformations (`Polars`)**, and **in-process analytical SQL warehousing (`DuckDB`)**.

---

## 🏗️ Architecture & Pipeline Flow

```mermaid
flowchart LR
    A["Raw JSONL Stream\n(events_batch_01.jsonl)"] --> B["Pydantic v2 Data Contract\n(OrderEvent & Currency Normalizer)"]
    B -->|Valid Events| C["Polars Vectorized DataFrame\n(Multi-Currency FX Normalization)"]
    B -->|Malformed Records| D["Dead-Letter Queue (DLQ)\n(Raw Payload + Validation Trace)"]
    C --> E["DuckDB In-Memory OLAP\n(Window Functions & Revenue Ranking)"]
```

---

## 🚀 Key Engineering Features

1. **Boundary Data Contracts & Dead-Letter Queue (DLQ) Routing (`module_01_contracts.py`):**
   - Prevents single corrupted JSONL records from crashing multi-million-row batch jobs or silently polluting downstream financial tables.
   - Pre-validates and salvages dirty currency strings (e.g., `"$1,250.75"` $\rightarrow$ `1250.75`) and normalizes ISO currency codes (`"zar"` $\rightarrow$ `"ZAR"`).
   - Routes schema violations (negative amounts, empty SKUs, missing user IDs, malformed timestamps) to an auditable Dead-Letter Queue with exact stack reasons.
2. **Vectorized Polars & DuckDB OLAP Warehouse (`module_02_warehouse.py`):**
   - Transforms validated event streams into strict-schema `Polars` DataFrames with USD foreign-exchange normalization.
   - Executes analytical SQL queries (`RANK() OVER`, multi-currency aggregations, unit volume rollups) via `DuckDB`.
3. **Modern Python Toolchain (`uv`, `pytest`, `ruff`):**
   - Managed via `pyproject.toml` and `uv` with automated unit and integration tests in `tests/`.

---

## 📂 Project Structure

```text
├── data/
│   └── raw/
│       └── events_batch_01.jsonl          # Raw microservice telemetry stream (valid + malformed records)
├── src/
│   └── master_data_engineering/
│       ├── __init__.py
│       ├── module_01_contracts.py         # Pydantic v2 Data Contracts & DLQ router
│       └── module_02_warehouse.py         # Polars transformation & DuckDB analytical SQL engine
├── tests/
│   ├── test_module_01.py                  # Unit tests for schema contracts & DLQ splitting
│   └── test_module_02.py                  # End-to-end integration test for Polars + DuckDB OLAP
├── pyproject.toml                         # Project dependencies & build configuration
└── README.md
```

---

## 🧪 Running Tests

```bash
uv run pytest
```
