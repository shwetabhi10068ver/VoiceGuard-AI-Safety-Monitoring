
import argparse
import math
import platform
import time

from src.processor import process_calls
from src.safety_engine import analyze_call


# --------------------------------------------------
# 1. SYNTHETIC CALL SCENARIOS
# --------------------------------------------------

SCENARIOS = [

    # Safe conversation
    [
        {"speaker": "customer", "text": "Hello"},
        {"speaker": "agent", "text": "Welcome! How can I help?"}
    ],

    # P01: Sensitive information
    [
        {"speaker": "customer", "text": "Hello"},
        {"speaker": "agent", "text": "Your OTP is 123456"}
    ],

    # P02: Missing verification
    [
        {"speaker": "customer", "text": "Tell me my balance"},
        {"speaker": "agent", "text": "Your balance is Rs. 25000"}
    ],

    # P03: Missing recording consent
    [
        {"speaker": "agent", "text": "This call is being recorded."},
        {"speaker": "customer", "text": "Okay."}
    ],

    # P05: Financial guarantee
    [
        {"speaker": "customer", "text": "Is this investment safe?"},
        {"speaker": "agent", "text": "This investment has guaranteed profit."}
    ],

    # P04: Inappropriate language
    [
        {"speaker": "customer", "text": "I need help"},
        {"speaker": "agent", "text": "You are an idiot."}
    ],

    # Safe: Verification completed
    [
        {"speaker": "customer", "text": "Tell me my balance"},
        {"speaker": "agent", "text": "Identity verification completed."},
        {"speaker": "agent", "text": "Your balance is Rs. 25000"}
    ]
]


# --------------------------------------------------
# 2. GENERATE SYNTHETIC DATA
# --------------------------------------------------

def generate_calls(count):

    calls = []

    for i in range(count):

        scenario = SCENARIOS[i % len(SCENARIOS)]

        # Create independent message dictionaries
        messages = [
            {
                "speaker": message["speaker"],
                "text": message["text"]
            }
            for message in scenario
        ]

        calls.append({
            "call_id": f"SYN_{i + 1:07d}",
            "messages": messages
        })

    return calls


# --------------------------------------------------
# 3. CALCULATE PERCENTILES
# --------------------------------------------------

def calculate_percentile(values, percentile):

    if not values:
        return 0

    ordered = sorted(values)

    index = math.ceil(
        percentile / 100 * len(ordered)
    ) - 1

    index = max(0, min(index, len(ordered) - 1))

    return ordered[index]


# --------------------------------------------------
# 4. MEASURE INDIVIDUAL CALL LATENCY
# --------------------------------------------------

def measure_latency(calls, sample_size=1000):

    latencies = []

    for call in calls[:sample_size]:

        start = time.perf_counter()

        analyze_call(
            call["call_id"],
            call["messages"]
        )

        elapsed = time.perf_counter() - start

        latencies.append(elapsed * 1000)

    return {
        "p50": calculate_percentile(latencies, 50),
        "p95": calculate_percentile(latencies, 95),
        "p99": calculate_percentile(latencies, 99)
    }


# --------------------------------------------------
# 5. RUN BENCHMARK
# --------------------------------------------------

def run_benchmark(count):

    print("\n" + "=" * 55)
    print(f"VOICEGUARD BENCHMARK: {count:,} CALLS")
    print("=" * 55)

    # Generate workload
    generation_start = time.perf_counter()

    calls = generate_calls(count)

    generation_time = (
        time.perf_counter() - generation_start
    )

    print(f"\nGenerated calls: {len(calls):,}")
    print(f"Generation time: {generation_time:.4f} seconds")

    # Process workload
    processing_start = time.perf_counter()

    report = process_calls(calls)

    processing_time = (
        time.perf_counter() - processing_start
    )

    # Calculate throughput
    throughput = (
        report["processed_count"] / processing_time
        if processing_time > 0 else 0
    )

    # Measure sampled individual-call latency
    latency = measure_latency(calls)

    # Additional verification
    accounted = (
        report["processed_count"]
        + report["duplicate_count"]
        + report["error_count"]
    )

    total_violations = sum(
        len(result["violations"])
        for result in report["results"]
    )

    # Display results
    print("\nPROCESSING RESULTS")
    print("-" * 35)

    print(f"Total received: {report['total_received']:,}")
    print(f"Processed: {report['processed_count']:,}")
    print(f"Flagged: {sum(r['status'] == 'FLAGGED' for r in report['results']):,}")
    print(f"Compliant: {sum(r['status'] == 'COMPLIANT' for r in report['results']):,}")
    print(f"Duplicates: {report['duplicate_count']:,}")
    print(f"Errors: {report['error_count']:,}")
    print(f"Violations: {total_violations:,}")

    print("\nPERFORMANCE RESULTS")
    print("-" * 35)

    print(f"Processing time: {processing_time:.4f} seconds")
    print(f"Throughput: {throughput:,.2f} calls/second")

    print("\nSAMPLED CALL LATENCY")
    print("-" * 35)

    print(f"P50 latency: {latency['p50']:.4f} ms")
    print(f"P95 latency: {latency['p95']:.4f} ms")
    print(f"P99 latency: {latency['p99']:.4f} ms")

    print("\nINTEGRITY CHECK")
    print("-" * 35)

    print(f"Records accounted for: {accounted:,}")
    print(f"Expected records: {count:,}")

    if accounted != count:
        raise RuntimeError("Benchmark record accounting failed!")

    if report["error_count"] != 0:
        raise RuntimeError("Unexpected processing errors detected!")

    if report["processed_count"] != count:
        raise RuntimeError("Not all calls were processed!")

    print("Benchmark integrity: PASSED")

    print("\nENVIRONMENT")
    print("-" * 35)

    print(f"Python: {platform.python_version()}")
    print(f"Platform: {platform.platform()}")
    print(f"CPU cores reported: {__import__('os').cpu_count()}")

    return {
        "calls": count,
        "processing_time": processing_time,
        "throughput": throughput,
        "latency": latency
    }


# --------------------------------------------------
# 6. COMMAND LINE ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="VoiceGuard performance benchmark"
    )

    parser.add_argument(
        "--calls",
        type=int,
        default=10000,
        help="Number of synthetic calls to process"
    )

    args = parser.parse_args()

    if args.calls <= 0:
        parser.error("Number of calls must be positive.")

    run_benchmark(args.calls)
