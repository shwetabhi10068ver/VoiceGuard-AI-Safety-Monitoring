
from collections import Counter
from math import isfinite


def calculate_metrics(batch_report, elapsed_seconds=0.0):
    """
    Calculates performance and compliance metrics
    from the batch processor output.
    """

    if not isinstance(batch_report, dict):
        raise TypeError("Batch report must be a dictionary.")

    if (
        isinstance(elapsed_seconds, bool)
        or not isinstance(elapsed_seconds, (int, float))
        or not isfinite(elapsed_seconds)
        or elapsed_seconds < 0
    ):
        raise ValueError("Elapsed time must be a valid non-negative number.")

    results = batch_report.get("results")

    if not isinstance(results, list):
        raise ValueError("Batch report must contain a results list.")

    # Count different call statuses
    status_counts = Counter()
    risk_counts = Counter()
    violation_counts = Counter()

    total_risk_score = 0

    for result in results:

        if not isinstance(result, dict):
            raise ValueError("Invalid call result.")

        status = result.get("status")
        risk_level = result.get("risk_level")
        risk_score = result.get("risk_score")
        violations = result.get("violations")

        if status not in ("COMPLIANT", "FLAGGED"):
            raise ValueError("Invalid call status.")

        if risk_level not in ("LOW", "MEDIUM", "HIGH"):
            raise ValueError("Invalid risk level.")

        if (
            isinstance(risk_score, bool)
            or not isinstance(risk_score, int)
            or risk_score < 0
        ):
            raise ValueError("Invalid risk score.")

        if not isinstance(violations, list):
            raise ValueError("Violations must be a list.")

        status_counts[status] += 1
        risk_counts[risk_level] += 1
        total_risk_score += risk_score

        for violation in violations:

            if not isinstance(violation, dict):
                raise ValueError("Invalid violation record.")

            rule_id = violation.get("rule_id")

            if not isinstance(rule_id, str):
                raise ValueError("Invalid violation rule ID.")

            violation_counts[rule_id] += 1

    # Calculate call statistics
    processed = len(results)
    compliant = status_counts["COMPLIANT"]
    flagged = status_counts["FLAGGED"]

    if processed > 0:
        compliance_rate = (compliant / processed) * 100
        flag_rate = (flagged / processed) * 100
        average_risk = total_risk_score / processed
    else:
        compliance_rate = 0
        flag_rate = 0
        average_risk = 0

    # Calculate processing throughput
    if elapsed_seconds > 0:
        throughput = processed / elapsed_seconds
    else:
        throughput = 0

    return {
        "total_received": batch_report.get("total_received", processed),
        "processed_calls": processed,
        "compliant_calls": compliant,
        "flagged_calls": flagged,
        "duplicate_calls": batch_report.get("duplicate_count", 0),
        "invalid_calls": batch_report.get("error_count", 0),

        "compliance_rate": round(compliance_rate, 2),
        "flag_rate": round(flag_rate, 2),

        "risk_distribution": {
            level: risk_counts[level]
            for level in ("LOW", "MEDIUM", "HIGH")
        },

        "violation_distribution": dict(
            sorted(violation_counts.items())
        ),

        "total_violations": sum(violation_counts.values()),
        "average_risk_score": round(average_risk, 2),

        "processing_time_seconds": round(elapsed_seconds, 4),
        "throughput_calls_per_second": round(throughput, 2)
    }
