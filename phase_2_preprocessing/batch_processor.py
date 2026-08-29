"""
Batch processing entry point for OCT-A, OCT-B, and Fundus images.

Supported Modalities
--------------------
1. OCT-A  -> Stroke Analysis
2. OCT-B  -> Alzheimer's Analysis
3. Fundus -> Color Fundus Photography
"""

import time
from collections.abc import Iterable
from pathlib import Path

from .pipeline import preprocess_image
from .utils import (
    create_directory,
    generate_output_filename,
    get_image_files,
)


BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATASET_DIR = BASE_DIR / "datasets" / "raw"
PROCESSED_DATASET_DIR = BASE_DIR / "datasets" / "processed"

LOG_DIR = BASE_DIR / "logs"
FAILED_IMAGES_LOG = LOG_DIR / "failed_images.txt"


SUPPORTED_MODALITIES = {
    "octa",
    "octb",
    "fundus",
}


def preprocess_uploaded_images(
    selected_modalities: Iterable[str]
) -> None:
    """
    Batch preprocess OCT-A and OCT-B images.

    Phase 2 is responsible ONLY for image preprocessing.

    Processing flow:

        Raw Image
            ↓
        Validation
            ↓
        Black Border Removal
            ↓
        Median Filter
            ↓
        Gaussian Filter
            ↓
        CLAHE
            ↓
        Resize
            ↓
        Normalization
            ↓
        Processed Image

    Phase 3 and later phases are NOT called here.

    Existing processed images are skipped so that
    interrupted preprocessing can be resumed safely.
    """

    total_images = 0
    successful = 0
    failed = 0
    skipped = 0

    failed_images: list[str] = []

    overall_start = time.time()

    # --------------------------------------------------
    # Create required directories
    # --------------------------------------------------

    create_directory(
        PROCESSED_DATASET_DIR
    )

    create_directory(
        LOG_DIR
    )

    # --------------------------------------------------

    print("\n" + "=" * 60)
    print("PHASE 2 - IMAGE PREPROCESSING")
    print("=" * 60)

    for selected_modality in selected_modalities:

        modality = (
            selected_modality
            .lower()
            .strip()
        )

        # --------------------------------------------------
        # Validate modality
        # --------------------------------------------------

        if modality not in SUPPORTED_MODALITIES:

            raise ValueError(
                f"""
Unsupported modality : {modality}

Supported modalities:

1. octa
2. octb
"""
            )

        # --------------------------------------------------
        # Define folders
        # --------------------------------------------------

        input_folder = (
            RAW_DATASET_DIR /
            modality
        )

        output_folder = (
            PROCESSED_DATASET_DIR /
            modality
        )

        create_directory(
            output_folder
        )

        # --------------------------------------------------
        # Find images
        # --------------------------------------------------

        image_files = get_image_files(
            input_folder
        )

        modality_total = len(
            image_files
        )

        total_images += modality_total

        if modality_total == 0:

            print(
                f"\nNo images found inside:\n"
                f"{input_folder}"
            )

            continue

        # --------------------------------------------------
        # Modality information
        # --------------------------------------------------

        print("\n" + "-" * 60)

        print(
            f"Selected Modality : "
            f"{modality.upper()}"
        )

        print(
            f"Images Found      : "
            f"{modality_total}"
        )

        print("-" * 60)

        # --------------------------------------------------
        # Process images
        # --------------------------------------------------

        for index, image_path in enumerate(
            image_files,
            start=1
        ):

            output_path = (
                output_folder /
                generate_output_filename(
                    image_path
                )
            )

            print(
                f"\nProcessing "
                f"{index}/{modality_total}"
            )

            print(
                f"Image : "
                f"{image_path.name}"
            )

            # --------------------------------------------------
            # Skip already processed images
            # --------------------------------------------------

            if output_path.exists():

                print(
                    "Skipped : "
                    "Processed output already exists"
                )

                skipped += 1

                continue

            image_start = time.time()

            try:

                # ==================================================
                # PHASE 2
                # IMAGE PREPROCESSING
                # ==================================================

                preprocess_image(
                    input_path=image_path,
                    output_path=output_path,
                    modality=modality,
                )

                successful += 1

                print(
                    "✓ Preprocessing Completed"
                )

                print(
                    f"Time : "
                    f"{time.time() - image_start:.2f} sec"
                )

            except Exception as error:

                failed += 1

                failed_images.append(
                    str(image_path)
                )

                print(
                    f"✗ Failed : "
                    f"{error}"
                )

    # ==================================================
    # Save failed image log
    # ==================================================

    create_directory(
        LOG_DIR
    )

    FAILED_IMAGES_LOG.write_text(
        "\n".join(
            failed_images
        )
        + (
            "\n"
            if failed_images
            else ""
        ),
        encoding="utf-8",
    )

    # ==================================================
    # Final summary
    # ==================================================

    execution_time = (
        time.time()
        - overall_start
    )

    print("\n" + "=" * 60)
    print("PHASE 2 PREPROCESSING SUMMARY")
    print("=" * 60)

    print(
        f"Total Images : "
        f"{total_images}"
    )

    print(
        f"Successful   : "
        f"{successful}"
    )

    print(
        f"Failed       : "
        f"{failed}"
    )

    print(
        f"Skipped      : "
        f"{skipped}"
    )

    print(
        f"Execution Time : "
        f"{execution_time:.2f} sec"
    )

    print(
        f"\nProcessed Folder :\n"
        f"{PROCESSED_DATASET_DIR}"
    )

    print("=" * 60)