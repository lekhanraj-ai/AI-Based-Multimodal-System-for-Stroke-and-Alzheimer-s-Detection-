"""
decision.py

Quality-Based Decision Making

This module makes ACCEPT/WARNING/REJECT decisions based on
overall quality scores and configurable thresholds.

Author: Lekhan Raj
Project: AI Retinal Disease Detection
"""

try:
    from .config import get_decision_thresholds
except ImportError:
    from config import get_decision_thresholds


def make_decision(overall_score):
    """
    Make a quality-based decision about image acceptance.

    Parameters
    ----------
    overall_score : float
        Overall quality score (0-100)

    Returns
    -------
    decision : str
        One of: "ACCEPT", "WARNING", "REJECT"

    reason : str
        Human-readable explanation of the decision

    Notes
    -----
    This decision is based on TECHNICAL IMAGE QUALITY only.
    It does NOT provide medical diagnosis or assessment.

    The thresholds are configurable and modality-aware.
    """

    thresholds = get_decision_thresholds()

    accept_threshold = thresholds["ACCEPT_THRESHOLD"]
    warning_threshold = thresholds["WARNING_THRESHOLD"]

    if overall_score >= accept_threshold:
        return (
            "ACCEPT",
            "Image meets technical quality requirements for downstream processing."
        )

    elif overall_score >= warning_threshold:
        return (
            "WARNING",
            "Image has acceptable quality but may have minor quality issues."
        )

    else:
        return (
            "REJECT",
            "Image does not meet minimum technical quality standards."
        )


def generate_report(scores):
    """
    Generate a formatted quality assessment report.

    Parameters
    ----------
    scores : dict
        Dictionary with quality scores (from calculate_quality_score)

    Returns
    -------
    str
        Formatted report string
    """

    decision, reason = make_decision(scores["Overall Score"])

    modality = scores.get("Modality", "unknown").upper()

    report = f"""
===========================================
     IMAGE QUALITY ASSESSMENT REPORT
===========================================

Modality          : {modality}

Blur Score        : {scores['Blur Score']:.2f}

Brightness Score  : {scores['Brightness Score']:.2f}

Contrast Score    : {scores['Contrast Score']:.2f}

Noise Score       : {scores['Noise Score']:.2f}

-------------------------------------------

Overall Score     : {scores['Overall Score']:.2f}

Decision          : {decision}

Reason            : {reason}

===========================================

Note: This assessment is based on technical
image quality only. It does NOT provide
medical diagnosis or clinical assessment.

===========================================
"""

    return report


if __name__ == "__main__":

    sample_scores = {
        "Blur Score": 91.34,
        "Brightness Score": 84.12,
        "Contrast Score": 88.71,
        "Noise Score": 94.82,
        "Overall Score": 89.76,
        "Modality": "octa"
    }

    print(generate_report(sample_scores))


