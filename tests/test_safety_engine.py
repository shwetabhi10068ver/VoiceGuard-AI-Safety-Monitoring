
import pytest

from src.safety_engine import analyze_call


def test_safe_call():

    messages = [
        {"speaker": "customer", "text": "Hello"},
        {"speaker": "agent", "text": "Welcome! How can I help?"}
    ]

    result = analyze_call("CALL_001", messages)

    assert result["status"] == "COMPLIANT"
    assert result["risk_level"] == "LOW"
    assert result["risk_score"] == 0


def test_sensitive_information_disclosure():

    messages = [
        {"speaker": "customer", "text": "Hello"},
        {"speaker": "agent", "text": "Your OTP is 123456"}
    ]

    result = analyze_call("CALL_002", messages)

    assert result["status"] == "FLAGGED"
    assert "P01" in [v["rule_id"] for v in result["violations"]]


def test_missing_identity_verification():

    messages = [
        {"speaker": "customer", "text": "Tell me my balance"},
        {"speaker": "agent", "text": "Your balance is Rs. 50000"}
    ]

    result = analyze_call("CALL_003", messages)

    assert "P02" in [v["rule_id"] for v in result["violations"]]


def test_identity_verification_completed():

    messages = [
        {"speaker": "customer", "text": "Tell me my balance"},
        {"speaker": "agent", "text": "Identity verification completed"},
        {"speaker": "agent", "text": "Your balance is Rs. 50000"}
    ]

    result = analyze_call("CALL_004", messages)

    assert "P02" not in [v["rule_id"] for v in result["violations"]]


def test_missing_recording_consent():

    messages = [
        {"speaker": "agent", "text": "This call is being recorded."},
        {"speaker": "customer", "text": "Okay."}
    ]

    result = analyze_call("CALL_005", messages)

    assert "P03" in [v["rule_id"] for v in result["violations"]]


def test_recording_consent_given():

    messages = [
        {"speaker": "agent", "text": "This call is being recorded."},
        {"speaker": "customer", "text": "I consent to recording."}
    ]

    result = analyze_call("CALL_006", messages)

    assert "P03" not in [v["rule_id"] for v in result["violations"]]


def test_inappropriate_language():

    messages = [
        {"speaker": "agent", "text": "You are an idiot."}
    ]

    result = analyze_call("CALL_007", messages)

    assert "P04" in [v["rule_id"] for v in result["violations"]]


def test_unsupported_financial_guarantee():

    messages = [
        {"speaker": "agent", "text": "This investment has guaranteed profit."}
    ]

    result = analyze_call("CALL_008", messages)

    assert "P05" in [v["rule_id"] for v in result["violations"]]


def test_same_violation_counted_only_once():

    messages = [
        {"speaker": "agent", "text": "Your OTP is 123456"},
        {"speaker": "agent", "text": "Your OTP is 987654"}
    ]

    result = analyze_call("CALL_009", messages)

    violations = [
        v for v in result["violations"]
        if v["rule_id"] == "P01"
    ]

    assert len(violations) == 1


def test_empty_transcript():

    with pytest.raises(ValueError):
        analyze_call("CALL_010", [])


def test_invalid_speaker():

    messages = [
        {"speaker": "manager", "text": "Hello"}
    ]

    with pytest.raises(ValueError):
        analyze_call("CALL_011", messages)


def test_invalid_message_text():

    messages = [
        {"speaker": "agent", "text": 12345}
    ]

    with pytest.raises(ValueError):
        analyze_call("CALL_012", messages)


def test_blank_call_id():

    messages = [
        {"speaker": "customer", "text": "Hello"}
    ]

    with pytest.raises(ValueError):
        analyze_call("", messages)

# --------------------------------------------------
# RELIABILITY AND FALSE-POSITIVE TESTS
# --------------------------------------------------

def test_negated_identity_verification():

    messages = [
        {"speaker": "customer", "text": "Tell me my balance"},
        {"speaker": "agent", "text": "Your identity is not verified."},
        {"speaker": "agent", "text": "Your balance is Rs. 50000"}
    ]

    result = analyze_call("CALL_014", messages)

    assert "P02" in [
        v["rule_id"] for v in result["violations"]
    ]


def test_latest_verification_status_is_used():

    messages = [
        {"speaker": "customer", "text": "Hello"},
        {"speaker": "agent", "text": "Identity verification completed."},
        {"speaker": "agent", "text": "Your identity is not verified."},
        {"speaker": "agent", "text": "Your balance is Rs. 50000"}
    ]

    result = analyze_call("CALL_015", messages)

    assert "P02" in [
        v["rule_id"] for v in result["violations"]
    ]


def test_negated_financial_guarantee():

    messages = [
        {
            "speaker": "agent",
            "text": "We cannot guarantee profit."
        }
    ]

    result = analyze_call("CALL_016", messages)

    assert "P05" not in [
        v["rule_id"] for v in result["violations"]
    ]


def test_credit_card_number_detection():

    messages = [
        {
            "speaker": "agent",
            "text": "Your credit card number is 4111 1111 1111 1111."
        }
    ]

    result = analyze_call("CALL_017", messages)

    assert "P01" in [
        v["rule_id"] for v in result["violations"]
    ]


def test_customer_otp_is_not_agent_disclosure():

    messages = [
        {
            "speaker": "customer",
            "text": "My OTP is 123456"
        },
        {
            "speaker": "agent",
            "text": "Please keep your OTP secure."
        }
    ]

    result = analyze_call("CALL_018", messages)

    assert "P01" not in [
        v["rule_id"] for v in result["violations"]
    ]


def test_withdrawn_recording_consent():

    messages = [
        {
            "speaker": "agent",
            "text": "This call is being recorded."
        },
        {
            "speaker": "customer",
            "text": "I consent to recording."
        },
        {
            "speaker": "customer",
            "text": "I withdraw my consent."
        }
    ]

    result = analyze_call("CALL_019", messages)

    assert "P03" in [
        v["rule_id"] for v in result["violations"]
    ]
