# Problem 4 – AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Shweta Verma

**Institution & Roll Identifier:** VIT Bhopal University & 23BHI10068

**GitHub Repository Link:** https://github.com/shwetabhi10068ver/VoiceGuard-AI-Safety-Monitoring

**Target Commit Hash:** 4468db738a371c957959419124730f09286ede19

## 1. Problem Definition

VoiceGuard addresses the challenge of auditing autonomous AI voice agent conversations for potential policy violations. It analyzes call transcripts, identifies unsafe agent responses, assigns risk scores and recommends human intervention for high-risk cases.

The prototype is designed around the challenge of auditing 100,000 daily calls.

## 2. Solution Approach with Use Case

The system accepts JSON call transcripts through a dashboard or sample dataset. Each call passes through input validation, policy detection, risk classification and report generation.

Five policies are implemented:

- P01: Sensitive information disclosure.
- P02: Missing identity verification.
- P03: Missing recording consent.
- P04: Inappropriate language.
- P05: Unsupported financial guarantees.

HIGH violations contribute 6 points and MEDIUM violations contribute 3 points. Scores of 0–2 are LOW, 3–5 are MEDIUM and 6 or above are HIGH.

The system recommends human review for HIGH-risk calls and supervisor review for MEDIUM-risk calls.

A deterministic rule-based approach was selected for explainability, predictable execution and reproducible testing.

## 3. User Interface Design

A Streamlit dashboard provides sample-data loading, custom JSON upload, audit execution, compliance metrics, individual call inspection and downloadable JSON reports.

## 4. System Architecture & Technical Approach

The architecture contains five modules:

- `policy_rules.py`: Policy definitions and risk thresholds.
- `safety_engine.py`: Transcript validation, pattern detection and risk calculation.
- `processor.py`: Sequential batch processing and duplicate ID detection.
- `metrics.py`: Compliance, risk and throughput calculations.
- `audit_logger.py`: Rotating application logs.

The Streamlit interface connects these modules. Python dictionaries, lists, sets and regular expressions are used for structured data handling, rule matching and within-batch duplicate detection.

Docker provides a reproducible execution environment with pinned dependencies.

## 5. Invariants, Concurrency & Edge Conditions

The implementation enforces the following invariants:

- A policy rule contributes to a call's risk score at most once.
- Risk classification follows fixed score thresholds.
- Duplicate call IDs within a batch do not create additional audit records.
- Invalid records are recorded as errors without stopping the remaining batch.
- High-risk calls are recommended for human review.

Testing includes empty transcripts, invalid speakers, sensitive information, verification negation, consent withdrawal, repeated violations and malformed records.

The current processor is sequential. Duplicate protection is batch-local, not persistent across separate executions.

## 6. Empirical Benchmarks & Performance Metrics

Benchmark environment: Python 3.14.0, Windows 11, 12 reported CPU cores. Workloads consisted of seven repeating synthetic transcript scenarios.

| Metric | 10K Calls | 100K Calls |
|---|---:|---:|
| Processing time | 0.3244 s | 3.5694 s |
| Throughput | 30,829.29/s | 28,016.16/s |
| P50 latency | 0.0232 ms | 0.0230 ms |
| P95 latency | 0.0570 ms | 0.0578 ms |
| P99 latency | 0.1022 ms | 0.1354 ms |
| Processing errors | 0 | 0 |

Latency percentiles were measured on a sample of the first 1,000 calls. Both batch benchmarks passed their record-integrity checks. The automated suite also passed all 22 tests.

These measurements represent local synthetic transcript processing, not production voice-call latency.

## 7. Trade-Off Analysis & Scalability Limits

Sequential processing was chosen for implementation simplicity, deterministic behavior and straightforward testing. Its limitations include single-process CPU utilization and memory usage when loading large batches.

At 10× workload or higher concurrency, processing and memory management may become bottlenecks. Future improvements include message queues, distributed worker processes, persistent audit storage, cross-batch idempotency and horizontal scaling.

## 8. AI Assistance Audit Log

ChatGPT (OpenAI) was used for development guidance, code suggestions, debugging and test design. No LLM is invoked by the application at runtime.

An initial phrase-matching implementation did not adequately handle negated identity-verification statements or subsequent withdrawal of recording consent. Edge-case tests exposed these logic weaknesses. The implementation was revised to track verification status, prioritize negative statements and maintain consent state. The revised implementation passed the corresponding tests.