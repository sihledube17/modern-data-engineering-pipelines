from pathlib import Path
import pytest
from pydantic import ValidationError

from master_data_engineering.module_01_contracts import OrderEvent, OrderItem, process_batch

RAW_BATCH_PATH = Path(__file__).parent.parent / "data" / "raw" / "events_batch_01.jsonl"


def test_order_item_validation():
    item = OrderItem(sku="GPU-H100", qty=2)
    assert item.sku == "GPU-H100"
    assert item.qty == 2

    with pytest.raises(ValidationError):
        OrderItem(sku="", qty=1)

    with pytest.raises(ValidationError):
        OrderItem(sku="GPU-H100", qty=0)


def test_currency_and_amount_normalization():
    event = OrderEvent(
        event_id="evt_999",
        user_id="usr_1",
        amount="$1,250.75",
        currency="zar",
        status="completed",
        created_at="2026-11-10T06:00:00Z",
        items=[{"sku": "RACK-4U", "qty": "2"}],
    )
    assert event.amount == 1250.75
    assert event.currency == "ZAR"
    assert event.items[0].qty == 2


def test_process_batch_splits_valid_and_dlq():
    valid_events, dlq = process_batch(RAW_BATCH_PATH)

    # Out of 10 events in events_batch_01.jsonl:
    # Valid (4): evt_1001, evt_1002, evt_1005, evt_1008
    # Invalid (6): evt_1003 (empty user_id), evt_1004 (negative amount),
    #              evt_1006 (invalid status), evt_1007 (empty items list),
    #              evt_1009 ("free" amount), evt_1010 (bad timestamp)
    assert len(valid_events) == 4
    assert len(dlq) == 6

    valid_ids = [e.event_id for e in valid_events]
    assert valid_ids == ["evt_1001", "evt_1002", "evt_1005", "evt_1008"]

    # Check DLQ structure
    for failed in dlq:
        assert "raw_record" in failed
        assert "error" in failed
        assert isinstance(failed["error"], str)
        assert len(failed["error"]) > 0
