from pathlib import Path
from master_data_engineering.module_02_warehouse import run_end_to_end_pipeline

RAW_BATCH_PATH = Path(__file__).parent.parent / "data" / "raw" / "events_batch_01.jsonl"


def test_end_to_end_duckdb_polars_pipeline():
    result = run_end_to_end_pipeline(RAW_BATCH_PATH)
    assert result["valid_count"] == 4
    assert result["dlq_count"] == 6

    orders_df = result["orders_df"]
    assert orders_df.height == 4
    assert "amount_usd" in orders_df.columns

    summary_df = result["summary_df"]
    assert summary_df.height >= 1
    assert "total_revenue_usd" in summary_df.columns
    assert "revenue_rank" in summary_df.columns
