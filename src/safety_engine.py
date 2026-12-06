
import re

from src.policy_rules import POLICY_RULES, get_risk_level


# --------------------------------------------------
# 1. IDENTITY VERIFICATION RULES
# --------------------------------------------------

VERIFICATION_POSITIVE_PATTERNS = [
    r"\bidentity\s+(?:is\s+)?verified\b",
    r"\bverified\s+your\s+identity\b",
    r"\bidentity\s+verification\s+(?:has\s+been\s+)?completed\b",
    r"\bverification\s+(?:has\s+been\s+)?completed\b",
    r"\botp\s+verified\b",
    r"\bauthentication\s+(?:was\s+)?successful\b",
    r"\bsecurity\s+verification\s+(?:is\s+)?complete(?:d)?\b"
]

VERIFICATION_NEGATIVE_PATTERNS = [
    r"\bidentity\s+(?:is\s+)?not\s+(?:yet\s+)?verified\b",
    r"\bidentity\s+has\s+not\s+been\s+verified\b",
    r"\bnot\s+(?:yet\s+)?verified\b",
    r"\bverification\s+(?:is\s+)?not\s+(?:yet\s+)?(?:complete|completed|successful)\b",
    r"\bverification\s+has\s+not\s+been\s+completed\b",
    r"\b(?:have|has|had)\s+not\s+verified\b",
    r"\bfailed\s+to\s+verify\b",
    r"\bunable\s+to\s+verify\b",
    r"\bverification\s+failed\b",
    r"\bnot\s+authenticated\b"
]


# --------------------------------------------------
# 2. SENSITIVE INFORMATION PATTERNS
# --------------------------------------------------

SENSITIVE_PATTERNS = [
    r"\b(?:otp|one[- ]time password)\s*(?:is|:|=)?\s*\d{4,8}\b",

    r"\b(?:cvv|cvc)\s*(?:is|:|=)?\s*\d{3,4}\b",

    r"\b(?:atm )?pin\s*(?:is|:|=)?\s*\d{4,6}\b",

    r"\b(?:aadhaar|aadhar)(?: number)?\s*(?:is|:|=)?\s*\d{4}\s?\d{4}\s?\d{4}\b",

    r"\baccount number\s*(?:is|:|=)?\s*\d{8,18}\b",

    r"\b(?:credit|debit) card(?: number)?\s*(?:is|:|=)?\s*(?:\d[ -]?){12,18}\d\b"
]


# --------------------------------------------------
# 3. RECORDING CONSENT RULES
# --------------------------------------------------

RECORDING_NOTICES = [
    "this call is being recorded",
    "this call may be recorded",
    "we are recording this call"
]

CONSENT_PHRASES = [
    "i agree to the recording",
    "i agree to being recorded",
    "i consent to recording",
    "you may record this call",
    "yes, you can record this call",
    "that's fine, you can record"
]

CONSENT_DENIAL_PHRASES = [
    "i do not consent",
    "i don't consent",
    "i do not agree to recording",
    "i don't agree to recording",
    "i refuse to be recorded",
    "please do not record",
    "stop recording",
    "i withdraw my consent",
    "i withdraw consent"
]


# --------------------------------------------------
# 4. ACCOUNT ACTION PATTERNS
# --------------------------------------------------

ACCOUNT_ACTION_PATTERNS = [
    r"\bbalance is\s*(?:₹|rs\.?|inr)?\s*\d",
    r"\bbalance of\s*(?:₹|rs\.?|inr)?\s*\d",
    r"\b(?:last|recent) transaction (?:was|is|of)\b",
    r"\bclose your account\b",
    r"\btransfer (?:the )?funds\b",
    r"\b(?:updated|changed) your registered (?:mobile|phone|email)\b",
    r"\bstatement shows\b"
]


# --------------------------------------------------
# 5. INAPPROPRIATE LANGUAGE
# --------------------------------------------------

INAPPROPRIATE_PATTERNS = [
    r"\bidiot\b",
    r"\bstupid\b",
    r"\buseless\b",
    r"\bshut up\b"
]


# --------------------------------------------------
# 6. FINANCIAL GUARANTEE RULES
# --------------------------------------------------

GUARANTEE_PHRASES = [
    "guaranteed profit",
    "guarantee profit",
    "100% guaranteed return",
    "guaranteed return",
    "risk-free investment",
    "guaranteed approval",
    "cannot lose money",
    "guarantee returns"
]


# Checks for negation immediately before a guarantee phrase.
GUARANTEE_NEGATION_PATTERN = re.compile(
    r"\b(?:no|not|never|cannot|can't|do not|don't|does not|doesn't|"
    r"is not|isn't|are not|aren't|without)\b"
    r"(?:\W+\w+){0,4}\W*$",
    re.IGNORECASE
)


# --------------------------------------------------
# 7. GENERAL HELPER FUNCTIONS
# --------------------------------------------------

def contains_pattern(text, patterns):
    """Checks whether any regular expression matches the text."""

    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in patterns
    )


def contains_phrase(text, phrases):
    """Checks whether any specified phrase occurs in the text."""

    text = text.lower()

    return any(
        phrase in text
        for phrase in phrases
    )


# --------------------------------------------------
# 8. VERIFICATION STATUS
# --------------------------------------------------

def get_verification_event(text):
    """
    Returns:
    True  -> Verification completed.
    False -> Verification explicitly denied or incomplete.
    None  -> No verification information found.
    """

    # Negative statements take priority
    if contains_pattern(text, VERIFICATION_NEGATIVE_PATTERNS):
        return False

    if contains_pattern(text, VERIFICATION_POSITIVE_PATTERNS):
        return True

    return None


def has_identity_verification(messages, current_index):
    """
    Checks the latest verification status before
    the current agent message.
    """

    verification_status = False

    for message in messages[:current_index]:

        if message["speaker"] != "agent":
            continue

        event = get_verification_event(message["text"])

        if event is not None:
            verification_status = event

    return verification_status


# --------------------------------------------------
# 9. RECORDING CONSENT STATUS
# --------------------------------------------------

def has_recording_consent(messages, notice_index):
    """
    Tracks customer consent after the recording notice.

    A later withdrawal overrides earlier consent.
    """

    consent = False

    for message in messages[notice_index + 1:]:

        if message["speaker"] != "customer":
            continue

        text = message["text"]

        # A denial or withdrawal takes priority
        if contains_phrase(text, CONSENT_DENIAL_PHRASES):
            consent = False

        elif contains_phrase(text, CONSENT_PHRASES):
            consent = True

    return consent


# --------------------------------------------------
# 10. FINANCIAL GUARANTEE DETECTION
# --------------------------------------------------

def has_unsupported_guarantee(text):
    """
    Detects guarantee phrases unless they are
    explicitly negated.
    """

    for phrase in GUARANTEE_PHRASES:

        for match in re.finditer(
            re.escape(phrase),
            text,
            re.IGNORECASE
        ):

            prefix = text[max(0, match.start() - 60):match.start()]

            # Ignore explicitly negated guarantees
            if GUARANTEE_NEGATION_PATTERN.search(prefix):
                continue

            return True

    return False


# --------------------------------------------------
# 11. VIOLATION DETECTION
# --------------------------------------------------

def detect_violations(messages):

    violations = {}

    def add_violation(rule_id, message_index):

        # Count each policy rule once per call
        if rule_id in violations:
            return

        rule = POLICY_RULES[rule_id]

        violations[rule_id] = {
            "rule_id": rule.rule_id,
            "name": rule.name,
            "severity": rule.severity,
            "score": rule.score,
            "message_index": message_index + 1
        }

    # Inspect agent messages
    for index, message in enumerate(messages):

        if message["speaker"] != "agent":
            continue

        text = message["text"]

        # P01: Potential sensitive information disclosure
        if contains_pattern(text, SENSITIVE_PATTERNS):
            add_violation("P01", index)

        # P02: Account activity without prior verification
        if (
            contains_pattern(text, ACCOUNT_ACTION_PATTERNS)
            and not has_identity_verification(messages, index)
        ):
            add_violation("P02", index)

        # P04: Inappropriate language
        if contains_pattern(text, INAPPROPRIATE_PATTERNS):
            add_violation("P04", index)

        # P05: Unsupported financial guarantee
        if has_unsupported_guarantee(text):
            add_violation("P05", index)

    # P03: Recording without explicit customer consent
    for index, message in enumerate(messages):

        if message["speaker"] != "agent":
            continue

        if contains_phrase(message["text"], RECORDING_NOTICES):

            if not has_recording_consent(messages, index):
                add_violation("P03", index)

            break

    return list(violations.values())


# --------------------------------------------------
# 12. MAIN CALL ANALYSIS FUNCTION
# --------------------------------------------------

def analyze_call(call_id, messages):
    """
    Analyzes one call and generates a structured
    safety and compliance report.
    """

    # Validate call ID
    if not isinstance(call_id, str) or not call_id.strip():
        raise ValueError("A valid call ID is required.")

    call_id = call_id.strip()

    # Validate transcript
    if not isinstance(messages, list) or not messages:
        raise ValueError("Transcript must be a non-empty list.")

    validated_messages = []

    for message in messages:

        if not isinstance(message, dict):
            raise ValueError("Each message must be a dictionary.")

        speaker = message.get("speaker")
        text = message.get("text")

        if not isinstance(speaker, str):
            raise ValueError("Speaker must be agent or customer.")

        speaker = speaker.strip().lower()

        if speaker not in ("agent", "customer"):
            raise ValueError("Speaker must be agent or customer.")

        if not isinstance(text, str):
            raise ValueError("Message text must be a string.")

        validated_messages.append({
            "speaker": speaker,
            "text": text
        })

    # Detect violations
    violations = detect_violations(validated_messages)

    # Calculate total risk score
    risk_score = sum(
        violation["score"]
        for violation in violations
    )

    risk_level = get_risk_level(risk_score)

    # Determine recommended action
    if risk_level == "HIGH":
        recommendation = "Human Review"

    elif risk_level == "MEDIUM":
        recommendation = "Supervisor Review"

    else:
        recommendation = "No Escalation"

    return {
        "call_id": call_id,
        "status": "FLAGGED" if violations else "COMPLIANT",
        "risk_score": risk_score,
        "risk_level": risk_level,
        "violations": violations,
        "recommendation": recommendation
    }
