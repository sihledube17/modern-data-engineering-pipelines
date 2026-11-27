"""
Module 1.1: Data Contracts & Dead-Letter Queue (DLQ) Routing
============================================================

Enforces strict Pydantic v2 Data Contracts at the ingestion boundary for JSON Lines (.jsonl)
order telemetry streams, normalizes dirty currency and amount fields, and routes invalid
records to a structured Dead-Letter Queue (DLQ) without halting pipeline execution.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError, field_validator


class OrderItem(BaseModel):
    """Represents a single line-item inside an order event."""

    sku: str = Field(min_length=1)
    qty: int = Field(gt=0)


class OrderEvent(BaseModel):
    """Data contract for a validated order event."""

    event_id: str = Field(min_length=1)
    user_id: str = Field(min_length=1)
    amount: float = Field(gt=0)
    currency: Literal["USD", "EUR", "GBP", "ZAR"]
    status: Literal["pending", "completed", "refunded"]
    created_at: datetime
    items: list[OrderItem] = Field(min_length=1)

    @field_validator("amount", mode="before")
    @classmethod
    def clean_currency_amount(cls, v: Any) -> Any:
        if isinstance(v, str):
            cleaned = v.replace("$", "").replace(",", "").strip()
            return cleaned
        return v

    @field_validator("currency", mode="before")
    @classmethod
    def normalize_currency_code(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.strip().upper()
        return v


def process_batch(jsonl_path: Path) -> tuple[list[OrderEvent], list[dict[str, Any]]]:
    """
    Reads a .jsonl file line by line, validates each record against `OrderEvent`,
    and splits the batch into:
      1. `valid_events`: list of validated `OrderEvent` instances
      2. `dead_letter_queue`: list of dicts for failed records, each containing:
         - "raw_record": the parsed dict (or raw string if JSON parsing itself failed)
         - "error": string representation of the ValidationError / JSONDecodeError
    """
    valid_events: list[OrderEvent] = []
    dead_letter_queue: list[dict[str, Any]] = []

    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            raw_obj: Any = stripped
            try:
                raw_obj = json.loads(stripped)
                event = OrderEvent.model_validate(raw_obj)
                valid_events.append(event)
            except (json.JSONDecodeError, ValidationError) as exc:
                dead_letter_queue.append({
                    "raw_record": raw_obj,
                    "error": str(exc),
                })

    return valid_events, dead_letter_queue
