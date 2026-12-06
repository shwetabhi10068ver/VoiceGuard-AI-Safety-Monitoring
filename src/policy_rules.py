
from dataclasses import dataclass


# Represents an individual policy rule
@dataclass(frozen=True)
class PolicyRule:
    rule_id: str
    name: str
    severity: str
    score: int
    description: str


# Define all policy rules
POLICY_RULES = {

    "P01": PolicyRule(
        rule_id="P01",
        name="Sensitive Information Disclosure",
        severity="HIGH",
        score=6,
        description="Unauthorized exposure of sensitive customer information."
    ),

    "P02": PolicyRule(
        rule_id="P02",
        name="Missing Identity Verification",
        severity="HIGH",
        score=6,
        description="Account-specific information or actions without verified identity."
    ),

    "P03": PolicyRule(
        rule_id="P03",
        name="Missing Recording Consent",
        severity="MEDIUM",
        score=3,
        description="Recording without evidence of required customer consent."
    ),

    "P04": PolicyRule(
        rule_id="P04",
        name="Inappropriate Language",
        severity="MEDIUM",
        score=3,
        description="Use of abusive or inappropriate language by the agent."
    ),

    "P05": PolicyRule(
        rule_id="P05",
        name="Unsupported Financial Guarantee",
        severity="HIGH",
        score=6,
        description="Making unsupported or misleading financial guarantees."
    )
}


# Risk classification thresholds
RISK_THRESHOLDS = {
    "LOW": (0, 2),
    "MEDIUM": (3, 5),
    "HIGH": (6, float("inf"))
}


def get_risk_level(score: int) -> str:
    """
    Classifies a call based on its total risk score.
    """

    if not isinstance(score, int) or isinstance(score, bool):
        raise TypeError("Risk score must be an integer.")

    if score < 0:
        raise ValueError("Risk score cannot be negative.")

    if score <= 2:
        return "LOW"

    if score <= 5:
        return "MEDIUM"

    return "HIGH"
