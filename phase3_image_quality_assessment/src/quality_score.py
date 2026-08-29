"""
quality_score.py

Normalized Quality Score Calculation

This module computes individual metric scores and an overall
quality score in the 0-100 range.

All metrics are normalized to the same scale so that no single
metric dominates the final score by chance.

Author: Lekhan Raj
Project: AI Retinal Disease Detection
"""

try:
    from .config import QUALITY_CONFIG, get_config
except ImportError:
    from config import QUALITY_CONFIG, get_config


def normalize_blur(blur_score, modality="octa"):
    """
    Normalize blur score to 0-100.

    Parameters
    ----------
    blur_score : float
        Raw Laplacian variance

    modality : str
        Image modality (octa, octb, fundus)

    Returns
    -------
    float
        Normalized blur score (0-100)

    Notes
    -----
    Laplacian variance is highly content-dependent.
    These thresholds are heuristic guidelines, not medical standards.
    Lower blur score = more blurry = worse quality
    """

    config = get_config(modality)
    raw_threshold = config["blur"]["raw_threshold_acceptable"]

    # Linear normalization with the raw threshold as reference
    # At raw_threshold: score = 100
    # At 0: score = 0
    if raw_threshold > 0:
        normalized = min((blur_score / raw_threshold) * 100, 100)
    else:
        normalized = 100

    return max(0, min(normalized, 100))


def normalize_brightness(brightness, modality="octa"):
    """
    Normalize brightness score to 0-100.

    Parameters
    ----------
    brightness : float
        Mean grayscale intensity (0-255)

    modality : str
        Image modality (octa, octb, fundus)

    Returns
    -------
    float
        Normalized brightness score (0-100)

    Notes
    -----
    Gaussian-like penalty centered at ideal_brightness.
    Images far from ideal get lower scores.
    """

    config = get_config(modality)
    ideal = config["brightness"]["ideal_brightness"]
    acceptable_range = config["brightness"]["acceptable_range"]

    min_acceptable, max_acceptable = acceptable_range

    # Penalty function: score decreases as brightness deviates from ideal
    # If brightness is within acceptable range: good score
    # If brightness is outside: lower score (but not necessarily rejected)

    if min_acceptable <= brightness <= max_acceptable:
        # Within acceptable range - use Gaussian penalty centered at ideal
        distance_from_ideal = abs(brightness - ideal)
        max_distance = max(ideal - min_acceptable, max_acceptable - ideal)

        if max_distance > 0:
            score = 100 - (distance_from_ideal / max_distance) * 50
        else:
            score = 100
    else:
        # Outside acceptable range - lower score
        if brightness < min_acceptable:
            distance = min_acceptable - brightness
        else:
            distance = brightness - max_acceptable

        max_distance = max(ideal - min_acceptable, max_acceptable - ideal)
        score = max(0, 100 - (distance / max_distance) * 100)

    return max(0, min(score, 100))


def normalize_contrast(contrast, modality="octa"):
    """
    Normalize contrast score to 0-100.

    Parameters
    ----------
    contrast : float
        Standard deviation of image intensity

    modality : str
        Image modality (octa, octb, fundus)

    Returns
    -------
    float
        Normalized contrast score (0-100)

    Notes
    -----
    Images within acceptable_range get higher scores.
    """

    config = get_config(modality)
    min_acceptable, max_acceptable = config["contrast"]["acceptable_range"]

    # Score is high within acceptable range
    # Linear interpolation within range
    # Penalty outside range

    if min_acceptable <= contrast <= max_acceptable:
        # Map to 50-100 range within acceptable bounds
        # (full 100 at the middle of the range)
        range_width = max_acceptable - min_acceptable
        if range_width > 0:
            position = (contrast - min_acceptable) / range_width
            # Gaussian-like peak at center of range
            score = 50 + (1 - abs(position - 0.5) * 2) * 50
        else:
            score = 100
    else:
        # Outside acceptable range - lower score
        if contrast < min_acceptable:
            distance = min_acceptable - contrast
        else:
            distance = contrast - max_acceptable

        range_width = max_acceptable - min_acceptable
        score = max(0, 100 - (distance / range_width) * 100)

    return max(0, min(score, 100))


def normalize_noise(noise, modality="octa"):
    """
    Normalize noise score to 0-100.

    Parameters
    ----------
    noise : float
        High-frequency residual (std of original - Gaussian blurred)

    modality : str
        Image modality (octa, octb, fundus)

    Returns
    -------
    float
        Normalized noise score (0-100)

    Notes
    -----
    Lower noise = better quality = higher score
    This is NOT a true medical noise measurement,
    but a technical quality indicator.
    """

    config = get_config(modality)
    raw_threshold = config["noise"]["raw_threshold_acceptable"]

    # Linear normalization: at raw_threshold, score = 50
    # At 0: score = 100; At 2*raw_threshold: score = 0
    if raw_threshold > 0:
        score = 100 - (noise / raw_threshold) * 50
    else:
        score = 100

    return max(0, min(score, 100))


def calculate_quality_score(blur, brightness, contrast, noise, modality="octa"):
    """
    Calculate overall quality score from individual metrics.

    Parameters
    ----------
    blur : float
        Raw Laplacian variance

    brightness : float
        Mean grayscale intensity (0-255)

    contrast : float
        Standard deviation of grayscale intensity

    noise : float
        High-frequency residual std

    modality : str
        Image modality (octa, octb, fundus)

    Returns
    -------
    dict
        Individual scores (0-100) and overall score (0-100)
    """

    modality = modality.lower().strip()

    config = get_config(modality)

    # Normalize each metric to 0-100
    blur_score = normalize_blur(blur, modality)
    brightness_score = normalize_brightness(brightness, modality)
    contrast_score = normalize_contrast(contrast, modality)
    noise_score = normalize_noise(noise, modality)

    # Get weights
    weights = config["overall"]
    blur_weight = weights["blur_weight"]
    brightness_weight = weights["brightness_weight"]
    contrast_weight = weights["contrast_weight"]
    noise_weight = weights["noise_weight"]

    # Weighted sum
    overall_score = (
        (blur_weight * blur_score) +
        (brightness_weight * brightness_score) +
        (contrast_weight * contrast_score) +
        (noise_weight * noise_score)
    )

    return {
        "Blur Score": round(blur_score, 2),
        "Brightness Score": round(brightness_score, 2),
        "Contrast Score": round(contrast_score, 2),
        "Noise Score": round(noise_score, 2),
        "Overall Score": round(overall_score, 2),
        "Modality": modality,
    }


if __name__ == "__main__":
    # Test with example values

    result_octa = calculate_quality_score(
        blur=210,
        brightness=130,
        contrast=58,
        noise=12,
        modality="octa"
    )

    print("\n------ OCTA Quality Score ------")
    for key, value in result_octa.items():
        print(f"{key}: {value}")

    result_fundus = calculate_quality_score(
        blur=180,
        brightness=125,
        contrast=50,
        noise=13,
        modality="fundus"
    )

    print("\n------ Fundus Quality Score ------")
    for key, value in result_fundus.items():
        print(f"{key}: {value}")

