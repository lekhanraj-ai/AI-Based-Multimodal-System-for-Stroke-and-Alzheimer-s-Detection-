"""
pipeline.py

Research-Grade Image Preprocessing Pipeline

Pipeline

1. Load Image
2. Validate Image
3. Remove Black Borders
4. Median Filter
5. Gaussian Filter
6. CLAHE
7. Smart Resize
8. Normalize
9. Validate Output
10. Save Image

Supported Modalities
--------------------
1. OCT-A  -> Stroke Analysis
2. OCT-B  -> Alzheimer's Analysis

Author : Lekhan Raj
Project : AI-Based Multimodal Stroke & Alzheimer's Detection
"""

from .utils import (
    load_image,
    save_image,
    crop_black_borders,
    validate_processed_image
)

from .config import PREPROCESSING_CONFIG

from .median_filter import apply_median_filter
from .gaussian_filter import apply_gaussian_filter
from .clahe import apply_clahe
from .resize import resize_image
from .normalization import (
    normalize_image,
    denormalize_image
)


def preprocess_image(
    input_path,
    output_path,
    modality
):
    """
    Preprocess a single retinal image.

    Parameters
    ----------
    input_path : str
        Path of input image.

    output_path : str
        Path where processed image will be saved.

    modality : str
        Supported:
            octa
            octb
    """

    modality = modality.lower().strip()

    if modality not in PREPROCESSING_CONFIG:
        raise ValueError(
            f"""
Unsupported modality : {modality}

Supported modalities:

1. octa   - OCT Angiography (Vascular)
2. octb   - OCT B-Scan (Structural)
3. fundus - Color Fundus Photography
"""
        )

    config = PREPROCESSING_CONFIG[modality]

    # --------------------------------------------------

    print("\nLoading Image...")

    image = load_image(input_path)

    print("✓ Image Validation Completed")

    # --------------------------------------------------

    if config["crop"]["enabled"]:

        print("✓ Removing Black Borders")

        image = crop_black_borders(
            image=image,
            modality=modality,
            margin=config["crop"]["margin"]
        )

    # --------------------------------------------------

    print("✓ Median Filter Applied")

    image = apply_median_filter(
        image=image,
        kernel_size=config["median"]["kernel_size"]
    )

    # --------------------------------------------------

    print("✓ Gaussian Filter Applied")

    image = apply_gaussian_filter(
        image=image,
        kernel_size=config["gaussian"]["kernel_size"],
        sigma=config["gaussian"]["sigma"]
    )

    # --------------------------------------------------

    print("✓ CLAHE Applied")

    image = apply_clahe(
        image=image,
        clip_limit=config["clahe"]["clip_limit"],
        tile_grid_size=config["clahe"]["tile_grid_size"]
    )

    # --------------------------------------------------

    print("✓ Smart Resize Completed")

    image = resize_image(
        image=image,
        width=config["resize"]["width"],
        height=config["resize"]["height"]
    )

    # --------------------------------------------------

    print("✓ Image Normalized")

    normalized_image = normalize_image(image)

    # --------------------------------------------------

    print("✓ Output Validation Completed")

    validate_processed_image(normalized_image)

    # --------------------------------------------------

    print("✓ Saving Image")

    save_image(
        output_path,
        denormalize_image(normalized_image)
    )

    print("\n========================================")
    print(" PREPROCESSING COMPLETED SUCCESSFULLY ")
    print(f" Modality : {config['description']}")
    print("========================================\n")

    return normalized_image