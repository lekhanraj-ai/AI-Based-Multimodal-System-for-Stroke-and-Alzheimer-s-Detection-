"""Utility functions for Phase 2 retinal image preprocessing."""

from pathlib import Path

import cv2
import numpy as np


def create_directory(directory_path: str | Path) -> Path:
    """Create *directory_path* when it does not already exist."""
    directory = Path(directory_path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def validate_image(image) -> bool:
    if image is None:
        raise ValueError("Image could not be loaded.")
    if image.size == 0:
        raise ValueError("Image is empty.")
    if image.shape[0] == 0 or image.shape[1] == 0:
        raise ValueError("Invalid image dimensions.")
    return True


def load_image(image_path: str | Path):
    """Load and validate an image without changing its representation."""
    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found:\n{image_path}"
        )

    image = cv2.imread(
        str(image_path),
        cv2.IMREAD_UNCHANGED
    )

    validate_image(image)

    return image


def crop_black_borders(image, modality, margin=20):
    """
    Crop unnecessary black borders from images.

    OCT-A and OCT-B may have artificial black borders.
    Fundus images are not cropped (full circular field of view is important).

    Supported modalities
    --------------------
    octa  - Crops black borders aggressively
    octb  - Crops black borders aggressively
    fundus - No cropping (returns original image)
    """

    modality = modality.lower().strip()

    if modality not in ("octa", "octb", "fundus"):
        raise ValueError(
            f"""
Unsupported modality: {modality}

Supported modalities:
    octa
    octb
    fundus
"""
        )

    # Fundus images should not be cropped
    # Full circular field of view is clinically important
    if modality == "fundus":
        return image

    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )
    else:
        gray = image.copy()

    # Slight smoothing before thresholding
    gray = cv2.GaussianBlur(
        gray,
        (5, 5),
        0
    )

    # Otsu threshold
    _, thresh = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    # Find retinal rows
    row_sum = np.sum(
        thresh > 0,
        axis=1
    )

    rows = np.where(
        row_sum > gray.shape[1] * 0.15
    )[0]

    # If retina is not detected, return original image
    if len(rows) == 0:
        return image

    top = max(
        0,
        rows[0] - margin
    )

    bottom = min(
        gray.shape[0],
        rows[-1] + margin
    )

    cropped = image[top:bottom, :]

    validate_image(cropped)

    return cropped


def validate_processed_image(image) -> bool:
    if image is None:
        raise ValueError("Processed image is None.")

    if np.isnan(image).any():
        raise ValueError("NaN values detected.")

    if np.isinf(image).any():
        raise ValueError("Infinite values detected.")

    return True


def save_image(output_path: str | Path, image) -> None:
    """Validate and save an image."""

    validate_processed_image(image)

    output_path = Path(output_path)

    create_directory(
        output_path.parent
    )

    if not cv2.imwrite(
        str(output_path),
        image
    ):
        raise IOError(
            "Unable to save image."
        )


def get_image_files(folder_path: str | Path) -> list[Path]:
    """Return supported image files in deterministic filename order."""

    supported_formats = {
        ".jpg",
        ".jpeg",
        ".png",
        ".bmp",
        ".tif",
        ".tiff"
    }

    folder_path = Path(folder_path)

    if not folder_path.is_dir():
        return []

    return [
        file_path
        for file_path in sorted(folder_path.iterdir())
        if file_path.is_file()
        and file_path.suffix.lower() in supported_formats
    ]


def generate_output_filename(image_path: str | Path) -> str:
    """Generate processed filename."""

    image_path = Path(image_path)

    return (
        f"{image_path.stem}_processed"
        f"{image_path.suffix}"
    )