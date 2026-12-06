
from src.safety_engine import analyze_call
from src.audit_logger import logger


def process_calls(calls):
    """
    Processes multiple call transcripts.

    Handles:
    - Valid calls
    - Duplicate call IDs
    - Invalid records
    - Individual processing errors

    Logs batch-level audit information without
    recording transcript content.
    """

    if not isinstance(calls, list):

        logger.error(
            "Batch rejected | reason=invalid_input_type"
        )

        raise TypeError("Calls must be provided as a list.")

    logger.info(
        "Batch started | received=%d",
        len(calls)
    )

    results = []
    errors = []
    duplicates = []

    seen_ids = set()

    for index, call in enumerate(calls):

        record_number = index + 1

        if not isinstance(call, dict):

            errors.append({
                "record": record_number,
                "error": "Each call must be a dictionary."
            })

            continue

        call_id = call.get("call_id")

        if not isinstance(call_id, str) or not call_id.strip():

            errors.append({
                "record": record_number,
                "error": "Valid call ID is required."
            })

            continue

        call_id = call_id.strip()

        # Skip duplicate call IDs within this batch
        if call_id in seen_ids:

            duplicates.append(call_id)

            continue

        seen_ids.add(call_id)

        try:

            result = analyze_call(
                call_id,
                call.get("messages")
            )

            results.append(result)

        except (ValueError, TypeError) as exc:

            errors.append({
                "record": record_number,
                "call_id": call_id,
                "error": str(exc)
            })

    report = {
        "total_received": len(calls),
        "processed_count": len(results),
        "duplicate_count": len(duplicates),
        "error_count": len(errors),
        "results": results,
        "duplicates": duplicates,
        "errors": errors
    }

    # Log batch completion without sensitive transcript data
    logger.info(
        "Batch completed | received=%d processed=%d "
        "duplicates=%d errors=%d",
        len(calls),
        len(results),
        len(duplicates),
        len(errors)
    )

    return report
