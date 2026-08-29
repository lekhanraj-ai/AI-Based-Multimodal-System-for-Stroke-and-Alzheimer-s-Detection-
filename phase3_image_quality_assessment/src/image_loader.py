"""
Image loading utilities for Phase 3.
"""

from pathlib import Path

import cv2


def load_image(image_path):
    """
    Load an image and return it in RGB format.

    Supports:

    - Grayscale images
    - BGR images
    - BGRA images

    The returned image is always suitable
    for the Phase 3 quality algorithms.
    """

    image_path = Path(
        image_path
    ).resolve()

    if not image_path.is_file():

        raise FileNotFoundError(
            f"Image not found:\n"
            f"{image_path}"
        )

    image = cv2.imread(
        str(image_path),
        cv2.IMREAD_UNCHANGED,
    )

    if image is None:

        raise ValueError(
            "Unable to load image. "
            "The file may be corrupted."
        )

    # --------------------------------------------------
    # Grayscale image
    # --------------------------------------------------

    if len(image.shape) == 2:

        image = cv2.cvtColor(
            image,
            cv2.COLOR_GRAY2RGB,
        )

    # --------------------------------------------------
    # Single-channel image
    # --------------------------------------------------

    elif (
        len(image.shape) == 3
        and image.shape[2] == 1
    ):

        image = cv2.cvtColor(
            image,
            cv2.COLOR_GRAY2RGB,
        )

    # --------------------------------------------------
    # Standard BGR image
    # --------------------------------------------------

    elif (
        len(image.shape) == 3
        and image.shape[2] == 3
    ):

        image = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2RGB,
        )

    # --------------------------------------------------
    # BGRA image
    # --------------------------------------------------

    elif (
        len(image.shape) == 3
        and image.shape[2] == 4
    ):

        image = cv2.cvtColor(
            image,
            cv2.COLOR_BGRA2RGB,
        )

    else:

        raise ValueError(
            f"Unsupported image shape: "
            f"{image.shape}"
        )

    return image


def get_image_info(image):
    """
    Return basic information about an image.
    """

    if image is None:

        raise ValueError(
            "Image is None."
        )

    channels = (
        1
        if len(image.shape) == 2
        else image.shape[2]
    )

    return {
        "Height": image.shape[0],
        "Width": image.shape[1],
        "Channels": channels,
    }


if __name__ == "__main__":

    import sys

    if len(sys.argv) != 2:

        print(
            "\nUsage:"
        )

        print(
            "python -m "
            "phase3_image_quality_assessment.src."
            "image_loader <image_path>"
        )

        sys.exit(1)

    image_path = sys.argv[1]

    try:

        image = load_image(
            image_path
        )

        info = get_image_info(
            image
        )

        print(
            "\nImage Loaded Successfully!"
        )

        print(
            info
        )

    except Exception as error:

        print(
            f"\n[ERROR] {error}"
        )