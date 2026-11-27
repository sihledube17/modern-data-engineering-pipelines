# Master Data & AI Engineering — Hands-On Lab & Curriculum

> **The Golden Rule of This Lab:**
> Relying on AI to generate entire applications builds products, not **engineers**. In this workspace, **you write the code, SQL queries, schemas, and pipeline logic yourself**. I act as your **Staff Engineer Mentor & Code Reviewer**: I will explain concepts from first principles, give you real-world specs and broken/messy data, review your code line-by-line, and challenge your architectural decisions.

---

## Curriculum & Project Progression

### Module 0: The Engineer's Toolchain (Completed)
- [x] Install and configure **Git**, **uv** (modern Python package & environment manager), and **Python 3.12+**.
- [x] Initialize a production-grade Python data project (`pyproject.toml`, virtual environment, `pytest`, `ruff`).
- [x] Spin up **DuckDB** (embedded analytical engine) and **Polars** for local data warehousing.

### Module 1: Production Python for Data Ingestion (Current Step)
- [ ] **1.1 Data Contracts & Validation:** Parse messy, real-world nested JSON API payloads using `Pydantic` without silent data corruption.
- [ ] **1.2 Resilient API Ingestion:** Build a paginated, rate-limited, retry-safe extractor in Python (`httpx` + `tenacity` / backoff) with idempotency keys.
- [ ] **1.3 Columnar Storage Under the Hood:** Write raw data to **Parquet** files using `PyArrow` / `Polars`, understanding row groups, compression (Snappy/Zstd), and schema evolution.

### Module 2: Analytical SQL & Data Modeling (The Core of Data Engineering)
- [ ] **2.1 Analytical SQL Mastery:** Window functions (`ROW_NUMBER`, `RANK`, `LAG`, `LEAD`, rolling frames), CTEs, and `QUALIFY`.
- [ ] **2.2 Dimensional Modeling (Kimball):** Design a Star Schema (`fact_` and `dim_` tables) from raw transactional data, handling grain definitions and Slowly Changing Dimensions (SCD Type 2).
- [ ] **2.3 Query Performance & Internals:** Read query plans (`EXPLAIN ANALYZE`), understand hash joins vs. merge joins, partitioning, and indexing.

### Module 3: Modern Transformation & Orchestration (`dbt` + Dagster/Airflow)
- [ ] **3.1 Modular Transformations with `dbt`:** Build staging (`stg_`), intermediate (`int_`), and mart (`fct_` / `dim_`) layers with automated schema & data quality tests.
- [ ] **3.2 Pipeline Orchestration:** Schedule, partition, and backfill your ingestion + `dbt` pipeline using **Dagster** (or Airflow).

### Module 4: Distributed Compute & Lakehouse Architecture
- [ ] **4.1 High-Performance Dataframes:** Process multi-million-row datasets with **Polars** (lazy evaluation, streaming) and **PySpark**.
- [ ] **4.2 Open Table Formats:** Implement **Delta Lake / Apache Iceberg** tables—time travel, ACID merges (`MERGE INTO`), and compaction.

### Module 5: AI Engineering From First Principles (No Magic Abstractions)
- [ ] **5.1 Feature & Embedding Pipelines:** Build an incremental document/data chunking and vectorization pipeline without heavy wrapper frameworks.
- [ ] **5.2 Hybrid Search & Vector Indexing:** Implement BM25 + Cosine/HNSW vector search in **PostgreSQL (`pgvector`)** or DuckDB, plus cross-encoder reranking from scratch.
- [ ] **5.3 Deterministic AI Systems & Evals:** Build an evaluation harness measuring retrieval recall/precision and structured extraction accuracy.
