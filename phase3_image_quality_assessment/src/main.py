"""
Phase 3 - Image Quality Assessment

This module provides:

1. A reusable image quality assessment function.
2. A command-line interface for testing individual images.

Phase 3 does not depend on Phase 2.

Phase 3 expects an already processed image.
"""

import argparse
from pathlib import Path


try:
    from .image_loader import load_image
    from .blur_detection import calculate_blur_score
    from .brightness import calculate_brightness
    from .contrast import calculate_contrast
    from .noise import calculate_noise
    from .quality_score import calculate_quality_score
    from .decision import generate_report, make_decision

except ImportError:
    from image_loader import load_image
    from blur_detection import calculate_blur_score
    from brightness import calculate_brightness
    from contrast import calculate_contrast
    from noise import calculate_noise
    from quality_score import calculate_quality_score
    from decision import generate_report, make_decision


def assess_image(image, modality="octa"):
    """
    Run all Phase 3 image quality checks.

    Parameters
    ----------
    image :
        RGB image already loaded into memory.

    modality : str
        Image modality: "octa", "octb", or "fundus"
        (default: "octa")

    Returns
    -------
    scores : dict
        Individual and overall quality scores.

    decision : str
        ACCEPT, WARNING, or REJECT.

    reason : str
        Explanation for the decision.
    """

    modality = modality.lower().strip()

    # --------------------------------------------------
    # Blur
    # --------------------------------------------------

    blur = calculate_blur_score(
        image
    )

    # --------------------------------------------------
    # Brightness
    # --------------------------------------------------

    brightness = calculate_brightness(
        image
    )

    # --------------------------------------------------
    # Contrast
    # --------------------------------------------------

    contrast = calculate_contrast(
        image
    )

    # --------------------------------------------------
    # Noise
    # --------------------------------------------------

    noise = calculate_noise(
        image
    )

    # --------------------------------------------------
    # Quality Score
    # --------------------------------------------------

    scores = calculate_quality_score(
        blur,
        brightness,
        contrast,
        noise,
        modality=modality,
    )

    # --------------------------------------------------
    # Decision
    # --------------------------------------------------

    decision, reason = make_decision(
        scores["Overall Score"]
    )

    return (
        scores,
        decision,
        reason,
    )


def print_result(
    image_path,
    scores,
    decision,
    reason,
):
    """
    Print a readable Phase 3 quality report.
    """

    print("\n")
    print("=" * 60)
    print("PHASE 3 - IMAGE QUALITY ASSESSMENT")
    print("=" * 60)

    print(
        f"\nImage : {image_path}"
    )

    print("\nQuality Metrics")
    print("-" * 60)

    print(
        f"Blur Score       : "
        f"{scores['Blur Score']:.2f}"
    )

    print(
        f"Brightness Score : "
        f"{scores['Brightness Score']:.2f}"
    )

    print(
        f"Contrast Score   : "
        f"{scores['Contrast Score']:.2f}"
    )

    print(
        f"Noise Score      : "
        f"{scores['Noise Score']:.2f}"
    )

    print("-" * 60)

    print(
        f"Overall Score    : "
        f"{scores['Overall Score']:.2f}"
    )

    print(
        f"Decision         : "
        f"{decision}"
    )

    print(
        f"Reason           : "
        f"{reason}"
    )

    print("=" * 60)


def run_single_image(image_path, modality="octa"):
    """
    Run Phase 3 independently on one image.

    This function is also reusable by integration layers.

    Parameters
    ----------
    image_path : str
        Path to the image file

    modality : str
        Image modality: "octa", "octb", or "fundus"
        (default: "octa")
    """

    image_path = Path(
        image_path
    ).resolve()

    if not image_path.is_file():

        raise FileNotFoundError(
            f"Image not found:\n"
            f"{image_path}"
        )

    print(
        f"\nLoading image:\n"
        f"{image_path}"
    )

    image = load_image(
        str(image_path)
    )

    print(
        "✓ Image loaded successfully"
    )

    scores, decision, reason = (
        assess_image(image, modality=modality)
    )

    print_result(
        image_path,
        scores,
        decision,
        reason,
    )

    return (
        scores,
        decision,
        reason,
    )


def parse_arguments():
    """
    Parse command-line arguments.
    """

    parser = argparse.ArgumentParser(
        description=(
            "Phase 3 Image Quality "
            "Assessment"
        )
    )

    parser.add_argument(
        "image",
        type=str,
        help=(
            "Path to the image that "
            "should be assessed."
        ),
    )

    parser.add_argument(
        "--modality",
        type=str,
        default="octa",
        choices=["octa", "octb", "fundus"],
        help=(
            "Image modality "
            "(default: octa)"
        ),
    )

    return parser.parse_args()


def main():
    """
    Command-line entry point.
    """

    args = parse_arguments()

    try:

        run_single_image(
            args.image,
            modality=args.modality
        )

    except Exception as error:

        print(
            f"\n[ERROR] {error}"
        )


if __name__ == "__main__":
    main()