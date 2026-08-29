"""
config.py

Modality-Aware Quality Assessment Configuration

This module defines quality thresholds for different retinal image modalities.

Key Points:
-----------
1. Quality metrics are normalized to 0-100 scale
2. Thresholds are modality-specific (OCT-A, OCT-B, Fundus)
3. All thresholds are configurable
4. ACCEPT/WARNING/REJECT decisions are threshold-based
5. WARNING policy is configurable (approve or reject warnings)

Supported Modalities
--------------------
- octa   : OCT Angiography (vascular information)
- octb   : OCT B-Scan (structural information)
- fundus : Color Fundus Photography (color, full field)

Author: Lekhan Raj
Project: AI Retinal Disease Detection
"""

SUPPORTED_MODALITIES = {"octa", "octb", "fundus"}

# =============================================================================
# DECISION THRESHOLDS
# =============================================================================

DECISION_THRESHOLDS = {
    "ACCEPT_THRESHOLD": 70,    # >= 70: ACCEPT
    "WARNING_THRESHOLD": 50,   # >= 50 and < 70: WARNING
    "REJECT_THRESHOLD": 50,    # < 50: REJECT
}

# Set to "approve" to accept WARNING images, "reject" to reject them
WARNING_POLICY = "approve"

# =============================================================================
# MODALITY-SPECIFIC METRIC CONFIGURATIONS
# =============================================================================

QUALITY_CONFIG = {

    # =========================================================================
    # OCT-A (Angiography - Vascular Information)
    # =========================================================================

    "octa": {

        "description": "OCT Angiography",

        # -----------------------------------------------------------------------
        # BLUR METRIC
        # -----------------------------------------------------------------------
        # Laplacian variance-based blur detection
        # Note: Thresholds are highly content and device dependent
        # These are heuristic guidelines, not medical standards
        #
        # Typical ranges:
        # - Very blurry: < 50
        # - Blurry: 50-100
        # - Acceptable: 100-200
        # - Sharp: > 200
        #
        # Normalization: blur_normalized = min((blur / blur_max) * 100, 100)
        "blur": {
            "enabled": True,
            "weight": 0.25,
            # Raw blur threshold (before normalization)
            "raw_threshold_acceptable": 80,
        },

        # -----------------------------------------------------------------------
        # BRIGHTNESS METRIC
        # -----------------------------------------------------------------------
        # Mean grayscale intensity
        # Range: 0 (black) to 255 (white)
        # Ideal range: moderate intensity (preserve vessel information)
        #
        # Normalization: Gaussian centered at ideal_brightness
        "brightness": {
            "enabled": True,
            "weight": 0.15,
            "ideal_brightness": 130,
            "acceptable_range": (80, 180),  # Min and max acceptable brightness
        },

        # -----------------------------------------------------------------------
        # CONTRAST METRIC
        # -----------------------------------------------------------------------
        # Standard deviation of intensity
        # Indicates spread of pixel values
        # Range: 0 (uniform) to ~100+ (high contrast)
        #
        # OCT-A requires reasonable contrast to see vessels
        "contrast": {
            "enabled": True,
            "weight": 0.25,
            "acceptable_range": (20, 100),  # Min and max acceptable contrast
        },

        # -----------------------------------------------------------------------
        # NOISE METRIC
        # -----------------------------------------------------------------------
        # High-frequency residual (original - Gaussian blurred)
        # This is NOT a true noise measurement but a technical quality indicator
        # Lower is better (less high-frequency content)
        #
        # Normalization: noise_score = max(0, 100 - (noise / noise_max) * 100)
        "noise": {
            "enabled": True,
            "weight": 0.35,
            "raw_threshold_acceptable": 15,  # Raw noise values > this = high noise
        },

        # -----------------------------------------------------------------------
        # COMBINED SCORING
        # -----------------------------------------------------------------------
        "overall": {
            # Weights must sum to 1.0
            "blur_weight": 0.25,
            "brightness_weight": 0.15,
            "contrast_weight": 0.25,
            "noise_weight": 0.35,
        }

    },

    # =========================================================================
    # OCT-B (B-Scan - Structural Information)
    # =========================================================================

    "octb": {

        "description": "OCT B-Scan",

        "blur": {
            "enabled": True,
            "weight": 0.25,
            "raw_threshold_acceptable": 100,  # Higher tolerance than OCTA
        },

        "brightness": {
            "enabled": True,
            "weight": 0.15,
            "ideal_brightness": 140,  # Slightly brighter for structural details
            "acceptable_range": (85, 185),
        },

        "contrast": {
            "enabled": True,
            "weight": 0.25,
            "acceptable_range": (25, 100),  # Needs good contrast for layers
        },

        "noise": {
            "enabled": True,
            "weight": 0.35,
            "raw_threshold_acceptable": 15,
        },

        "overall": {
            "blur_weight": 0.25,
            "brightness_weight": 0.15,
            "contrast_weight": 0.25,
            "noise_weight": 0.35,
        }

    },

    # =========================================================================
    # FUNDUS (Color Fundus Photography)
    # =========================================================================

    "fundus": {

        "description": "Color Fundus Photography",

        # -----------------------------------------------------------------------
        # BLUR METRIC
        # -----------------------------------------------------------------------
        # Fundus blur detection from RGB image converted to grayscale
        # Fundus images typically have more visible structure than OCT
        # So blur thresholds can be higher
        "blur": {
            "enabled": True,
            "weight": 0.25,
            "raw_threshold_acceptable": 120,  # Higher tolerance for Fundus
        },

        # -----------------------------------------------------------------------
        # BRIGHTNESS METRIC
        # -----------------------------------------------------------------------
        # For Fundus: should preserve color, but assess overall luminance
        # Typical Fundus images are moderately bright
        # Too dark: vessel detail lost; Too bright: overexposed
        "brightness": {
            "enabled": True,
            "weight": 0.15,
            "ideal_brightness": 125,  # Typical Fundus brightness
            "acceptable_range": (70, 180),  # Slightly wider range for Fundus
        },

        # -----------------------------------------------------------------------
        # CONTRAST METRIC
        # -----------------------------------------------------------------------
        # Fundus has natural color variation (vessels, optic disc, macula)
        # Requires good contrast to see clinically relevant structures
        "contrast": {
            "enabled": True,
            "weight": 0.25,
            "acceptable_range": (25, 100),
        },

        # -----------------------------------------------------------------------
        # NOISE METRIC
        # -----------------------------------------------------------------------
        # Fundus can tolerate slightly more high-frequency content
        # due to color and texture details
        "noise": {
            "enabled": True,
            "weight": 0.35,
            "raw_threshold_acceptable": 16,  # Slightly higher than OCT
        },

        "overall": {
            "blur_weight": 0.25,
            "brightness_weight": 0.15,
            "contrast_weight": 0.25,
            "noise_weight": 0.35,
        }

    }

}


def get_config(modality: str) -> dict:
    """
    Get quality configuration for a specific modality.

    Parameters
    ----------
    modality : str
        One of: "octa", "octb", "fundus"

    Returns
    -------
    dict
        Configuration dictionary for the modality

    Raises
    ------
    ValueError
        If modality is not supported
    """
    modality = modality.lower().strip()

    if modality not in QUALITY_CONFIG:
        raise ValueError(
            f"Unsupported modality: {modality}. "
            f"Supported: {', '.join(QUALITY_CONFIG.keys())}"
        )

    return QUALITY_CONFIG[modality]


def get_decision_thresholds() -> dict:
    """
    Get global decision thresholds.

    Returns
    -------
    dict
        Thresholds and warning policy
    """
    return {
        "ACCEPT_THRESHOLD": DECISION_THRESHOLDS["ACCEPT_THRESHOLD"],
        "WARNING_THRESHOLD": DECISION_THRESHOLDS["WARNING_THRESHOLD"],
        "REJECT_THRESHOLD": DECISION_THRESHOLDS["REJECT_THRESHOLD"],
        "WARNING_POLICY": WARNING_POLICY,
    }
