# VoiceGuard – AI Voice Agent Safety & Compliance Monitoring System

## 1. Overview

VoiceGuard is a Python-based AI voice agent safety monitoring prototype designed to audit customer-service call transcripts and identify potential policy violations.

The system detects sensitive information disclosure, missing identity verification, missing recording consent, inappropriate language and unsupported financial guarantees.

It generates risk scores, classifies calls and recommends escalation for human review.

## 2. Key Features

- Automated transcript auditing.
- Five configurable policy violation rules.
- Risk classification: LOW, MEDIUM and HIGH.
- Batch processing of multiple call transcripts.
- Duplicate call ID detection within a batch.
- Compliance and performance metrics.
- Streamlit dashboard for audit visualization.
- JSON transcript upload and audit report download.
- Rotating application logs.
- Automated tests using Pytest.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14 | Core implementation |
| Streamlit | User interface |
| Pytest | Automated testing |
| JSON | Transcript input and report export |
| Python Logging | Audit event logging |
| Docker | Reproducible deployment |

## 4. Project Structure

```text
VoiceGuard/
├── src/
│   ├── policy_rules.py
│   ├── safety_engine.py
│   ├── processor.py
│   ├── metrics.py
│   └── audit_logger.py
├── tests/
│   ├── test_safety_engine.py
│   └── test_processor.py
├── data/
│   └── sample_calls.json
├── logs/
├── app.py
├── benchmark.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── README.md
└── SUBMISSION.md
```

## 5. System Architecture

The system follows a modular processing architecture:

1. JSON transcripts are uploaded or loaded from the sample dataset.
2. The Streamlit application passes call records to the batch processor.
3. The processor validates records and identifies duplicate IDs.
4. The safety engine checks agent messages against configured policy rules.
5. Detected violations receive severity scores.
6. Risk classification generates an audit result and recommended action.
7. Metrics and audit results are displayed and can be downloaded.

## 6. Risk Classification

| Severity | Score |
|---|---:|
| HIGH | 6 |
| MEDIUM | 3 |

| Total Score | Risk Level |
|---|---|
| 0–2 | LOW |
| 3–5 | MEDIUM |
| 6 or above | HIGH |

Each configured policy rule contributes to the call's risk score at most once.

## 7. Installation and Execution

### Option A: Run locally on Windows

Create and activate a virtual environment:

```powershell
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start VoiceGuard:

```powershell
python -m streamlit run app.py
```

Open `http://localhost:8501`.

### Option B: Run using Docker

Prerequisite: Docker Desktop must be installed and running.

Build and start the application with one command:

```powershell
docker compose up --build
```

Open `http://localhost:8501`.

Stop the application:

```powershell
docker compose down
```

## 8. Automated Testing

Run the test suite:

```powershell
python -m pytest -v
```

The verified test suite contains 22 passing tests covering policy detection, risk classification, invalid inputs, duplicate handling and safety edge cases.

## 9. Performance Benchmarking

Run benchmarks using synthetic transcripts:

```powershell
python benchmark.py --calls 10000
```

```powershell
python benchmark.py --calls 100000
```

The benchmark reports processing time, throughput, sampled P50/P95/P99 latency and record-integrity checks.

Verified results:

| Metric | 10,000 Calls | 100,000 Calls |
|---|---:|---:|
| Processing time | 0.3244 s | 3.5694 s |
| Throughput | 30,829.29/s | 28,016.16/s |
| P50 | 0.0232 ms | 0.0230 ms |
| P95 | 0.0570 ms | 0.0578 ms |
| P99 | 0.1022 ms | 0.1354 ms |
| Errors | 0 | 0 |

Environment: Windows 11, Python 3.14.0, 12 reported CPU cores.

## 10. Limitations

VoiceGuard currently uses deterministic, rule-based transcript analysis. It does not perform speech recognition, live call monitoring, semantic language understanding or actual identity verification.

Its benchmark uses synthetic transcripts and a sequential processor. Production deployment would require persistent audit storage, distributed processing, stronger policy evaluation and additional security controls.

**Note:** A COMPLIANT result means no configured prototype rule was triggered; it is not a guarantee of legal or regulatory compliance.