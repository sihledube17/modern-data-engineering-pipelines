"""
Module 2: DuckDB & Polars Analytical Warehouse Pipeline
=======================================================

Loads validated `OrderEvent` records into an analytical Star Schema using Polars
and DuckDB in-process OLAP, computing customer lifetime value (LTV), currency-normalized
revenue aggregations, and window-function rankings.
"""

from __future__ import annotations
from pathlib import Path
from typing import Any
import duckdb
import polars as pl

from master_data_engineering.module_01_contracts import OrderEvent, process_batch


FX_TO_USD = {
    "USD": 1.00,
    "EUR": 1.08,
    "GBP": 1.27,
    "ZAR": 0.055,
}


def events_to_polars_df(events: list[OrderEvent]) -> pl.DataFrame:
    """Converts validated Pydantic OrderEvent models into a vectorized Polars DataFrame."""
    if not events:
        return pl.DataFrame(
            schema={
                "event_id": pl.Utf8,
                "user_id": pl.Utf8,
                "amount": pl.Float64,
                "currency": pl.Utf8,
                "amount_usd": pl.Float64,
                "status": pl.Utf8,
                "created_at": pl.Utf8,
                "total_items_qty": pl.Int64,
            }
        )

    rows: list[dict[str, Any]] = []
    for e in events:
        fx = FX_TO_USD.get(e.currency, 1.0)
        rows.append({
            "event_id": e.event_id,
            "user_id": e.user_id,
            "amount": float(e.amount),
            "currency": e.currency,
            "amount_usd": round(float(e.amount) * fx, 2),
            "status": e.status,
            "created_at": e.created_at.isoformat(),
            "total_items_qty": sum(i.qty for i in e.items),
        })

    return pl.DataFrame(rows)


def compute_revenue_summary_duckdb(df: pl.DataFrame) -> pl.DataFrame:
    """
    Executes an analytical SQL query via DuckDB over the Polars DataFrame,
    aggregating completed order volume, USD revenue, and window-ranked share by currency.
    """
    con = duckdb.connect(":memory:")
    con.execute("""
        CREATE TABLE orders_view (
            event_id VARCHAR,
            user_id VARCHAR,
            amount DOUBLE,
            currency VARCHAR,
            amount_usd DOUBLE,
            status VARCHAR,
            created_at VARCHAR,
            total_items_qty BIGINT
        )
    """)
    for row in df.iter_rows(named=True):
        con.execute(
            "INSERT INTO orders_view VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                row["event_id"],
                row["user_id"],
                row["amount"],
                row["currency"],
                row["amount_usd"],
                row["status"],
                str(row["created_at"]),
                row["total_items_qty"],
            ],
        )
    query = """
        SELECT
            currency,
            COUNT(*) AS order_count,
            SUM(total_items_qty) AS total_units,
            ROUND(SUM(amount), 2) AS gross_local_amount,
            ROUND(SUM(amount_usd), 2) AS total_revenue_usd,
            RANK() OVER (ORDER BY SUM(amount_usd) DESC) AS revenue_rank
        FROM orders_view
        WHERE status != 'refunded'
        GROUP BY currency
        ORDER BY total_revenue_usd DESC
    """
    res = con.execute(query)
    cols = [d[0] for d in res.description]
    rows = res.fetchall()
    return pl.DataFrame([dict(zip(cols, r)) for r in rows])


def run_end_to_end_pipeline(jsonl_path: Path) -> dict[str, Any]:
    """Executes ingestion validation, DLQ routing, Polars transformation, and DuckDB OLAP summary."""
    valid_events, dlq = process_batch(jsonl_path)
    orders_df = events_to_polars_df(valid_events)
    summary_df = compute_revenue_summary_duckdb(orders_df)
    return {
        "valid_count": len(valid_events),
        "dlq_count": len(dlq),
        "orders_df": orders_df,
        "summary_df": summary_df,
    }
