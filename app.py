
import json
import time

from pathlib import Path

import streamlit as st

from src.processor import process_calls
from src.metrics import calculate_metrics


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="VoiceGuard | AI Safety Monitor",
    page_icon="🛡️",
    layout="wide"
)


# --------------------------------------------------
# 2. APPLICATION HEADER
# --------------------------------------------------

st.title("🛡️ VoiceGuard")

st.markdown(
    "### AI Voice Agent Safety & Compliance Monitoring System"
)

st.caption(
    "Automated transcript auditing, policy violation detection "
    "and risk classification."
)

st.divider()


# --------------------------------------------------
# 3. INPUT SELECTION
# --------------------------------------------------

st.sidebar.title("Audit Configuration")

input_mode = st.sidebar.radio(
    "Choose input source",
    ["Sample Dataset", "Upload JSON"]
)

calls = None
source_name = None


# Load the built-in sample dataset
if input_mode == "Sample Dataset":

    sample_path = (
        Path(__file__).resolve().parent
        / "data"
        / "sample_calls.json"
    )

    try:
        with open(sample_path, "r", encoding="utf-8") as file:
            calls = json.load(file)

        source_name = "Sample Dataset"

    except (OSError, json.JSONDecodeError) as error:
        st.error(f"Unable to load sample dataset: {error}")


# Upload a custom JSON file
else:

    uploaded_file = st.sidebar.file_uploader(
        "Upload call transcripts",
        type=["json"]
    )

    if uploaded_file is not None:

        try:
            content = uploaded_file.getvalue().decode("utf-8-sig")

            calls = json.loads(content)

            source_name = uploaded_file.name

        except (UnicodeDecodeError, json.JSONDecodeError):
            st.error("Invalid JSON file. Please upload valid JSON.")


# Validate the uploaded dataset
if calls is not None:

    if not isinstance(calls, list):
        st.error(
            "Invalid input format. The JSON file must contain a list of calls."
        )
        calls = None

    elif len(calls) == 0:
        st.warning("The uploaded dataset contains no calls.")
        calls = None


# --------------------------------------------------
# 4. DISPLAY INPUT INFORMATION
# --------------------------------------------------

st.subheader("Call Transcript Input")

if calls is not None:

    st.success(
        f"Successfully loaded {len(calls)} call records."
    )

    st.caption(f"Input source: {source_name}")

else:

    st.info(
        "Choose the sample dataset or upload a JSON file from the sidebar."
    )


# --------------------------------------------------
# 5. PROCESS CALLS
# --------------------------------------------------

if st.button(
    "Run Safety Audit",
    type="primary",
    disabled=(calls is None)
):

    with st.spinner("Analyzing call transcripts..."):

        try:

            start_time = time.perf_counter()

            batch_report = process_calls(calls)

            elapsed_time = time.perf_counter() - start_time

            metrics = calculate_metrics(
                batch_report,
                elapsed_time
            )

            # Store results between Streamlit reruns
            st.session_state["batch_report"] = batch_report
            st.session_state["metrics"] = metrics
            st.session_state["source_name"] = source_name

            st.success("Safety audit completed successfully!")

        except (TypeError, ValueError) as error:
            st.error(f"Unable to process calls: {error}")


# --------------------------------------------------
# 6. DISPLAY AUDIT METRICS
# --------------------------------------------------

if "batch_report" in st.session_state:

    batch_report = st.session_state["batch_report"]

    metrics = st.session_state["metrics"]

    st.divider()

    st.subheader("📊 Audit Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Calls",
        metrics["total_received"]
    )

    col2.metric(
        "Processed Calls",
        metrics["processed_calls"]
    )

    col3.metric(
        "Flagged Calls",
        metrics["flagged_calls"]
    )

    col4.metric(
        "Compliance Rate",
        f'{metrics["compliance_rate"]}%'
    )

    # Additional metrics
    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Compliant Calls",
        metrics["compliant_calls"]
    )

    col6.metric(
        "Total Violations",
        metrics["total_violations"]
    )

    col7.metric(
        "Duplicate Calls",
        metrics["duplicate_calls"]
    )

    col8.metric(
        "Invalid Calls",
        metrics["invalid_calls"]
    )


    # --------------------------------------------------
    # 7. RISK DISTRIBUTION
    # --------------------------------------------------

    st.divider()

    st.subheader("Risk Distribution")

    risk_col1, risk_col2, risk_col3 = st.columns(3)

    risk_distribution = metrics["risk_distribution"]

    risk_col1.metric(
        "LOW Risk",
        risk_distribution["LOW"]
    )

    risk_col2.metric(
        "MEDIUM Risk",
        risk_distribution["MEDIUM"]
    )

    risk_col3.metric(
        "HIGH Risk",
        risk_distribution["HIGH"]
    )


    # --------------------------------------------------
    # 8. PERFORMANCE METRICS
    # --------------------------------------------------

    st.divider()

    st.subheader("Processing Performance")

    perf_col1, perf_col2, perf_col3 = st.columns(3)

    perf_col1.metric(
        "Processing Time",
        f'{metrics["processing_time_seconds"]} sec'
    )

    perf_col2.metric(
        "Throughput",
        f'{metrics["throughput_calls_per_second"]} calls/sec'
    )

    perf_col3.metric(
        "Average Risk Score",
        metrics["average_risk_score"]
    )


    # --------------------------------------------------
    # 9. INDIVIDUAL CALL RESULTS
    # --------------------------------------------------

    st.divider()

    st.subheader("Individual Call Audit Results")

    for result in batch_report["results"]:

        call_id = result["call_id"]

        status = result["status"]

        risk_level = result["risk_level"]

        with st.expander(
            f"{call_id} | {status} | {risk_level}"
        ):

            detail_col1, detail_col2, detail_col3 = st.columns(3)

            detail_col1.metric(
                "Risk Score",
                result["risk_score"]
            )

            detail_col2.metric(
                "Risk Level",
                risk_level
            )

            detail_col3.write(
                f'**Recommendation:** {result["recommendation"]}'
            )

            if result["violations"]:

                st.warning("Policy violations detected.")

                for violation in result["violations"]:

                    st.markdown(
                        f"""
                        **{violation['rule_id']} – {violation['name']}**

                        Severity: {violation['severity']}

                        Risk Score: {violation['score']}

                        Message Number: {violation['message_index']}
                        """
                    )

            else:

                st.success(
                    "No configured policy violations detected."
                )


    # --------------------------------------------------
    # 10. PROCESSING ERRORS AND DUPLICATES
    # --------------------------------------------------

    if batch_report["duplicates"] or batch_report["errors"]:

        st.divider()

        st.subheader("Processing Warnings")

        if batch_report["duplicates"]:

            st.warning(
                f"Duplicate call IDs skipped: "
                f"{', '.join(batch_report['duplicates'])}"
            )

        if batch_report["errors"]:

            with st.expander("View invalid records"):

                for error in batch_report["errors"]:
                    st.write(error)


    # --------------------------------------------------
    # 11. VIOLATION DISTRIBUTION
    # --------------------------------------------------

    st.divider()

    st.subheader("Policy Violation Distribution")

    st.json(metrics["violation_distribution"])


    # --------------------------------------------------
    # 12. DOWNLOAD AUDIT REPORT
    # --------------------------------------------------

    st.divider()

    st.subheader("Export Audit Report")

    audit_report = {
        "source": st.session_state["source_name"],
        "metrics": metrics,
        "audit_results": batch_report
    }

    report_json = json.dumps(
        audit_report,
        indent=4
    )

    st.download_button(
        label="Download Audit Report",
        data=report_json,
        file_name="voiceguard_audit_report.json",
        mime="application/json"
    )


# --------------------------------------------------
# 13. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "VoiceGuard | AI Voice Agent Safety Monitoring Prototype"
)

st.caption(
    "Rule-based transcript auditing. Results require human review "
    "and do not independently establish regulatory compliance."
)
