
import pytest

from src.processor import process_calls


def test_batch_processing():

    calls = [
        {
            "call_id": "CALL_001",
            "messages": [
                {"speaker": "customer", "text": "Hello"},
                {"speaker": "agent", "text": "Welcome!"}
            ]
        },
        {
            "call_id": "CALL_002",
            "messages": [
                {"speaker": "customer", "text": "Hello"},
                {"speaker": "agent", "text": "Your OTP is 123456"}
            ]
        },
        {
            "call_id": "CALL_001",
            "messages": []
        }
    ]

    report = process_calls(calls)

    assert report["total_received"] == 3
    assert report["processed_count"] == 2
    assert report["duplicate_count"] == 1
    assert report["error_count"] == 0


def test_invalid_records():

    calls = [
        None,
        {},
        {
            "call_id": "CALL_BAD",
            "messages": []
        },
        {
            "call_id": "CALL_GOOD",
            "messages": [
                {"speaker": "customer", "text": "Hello"},
                {"speaker": "agent", "text": "Welcome!"}
            ]
        }
    ]

    report = process_calls(calls)

    assert report["processed_count"] == 1
    assert report["error_count"] == 3
    assert report["total_received"] == 4


def test_non_list_input():

    with pytest.raises(TypeError):
        process_calls(None)
