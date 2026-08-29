"""
run_pipeline.py

Central Pipeline Orchestrator
=============================

This script provides a unified interface to run the retinal image processing
pipeline for multiple modalities:

- OCT-A (Angiography)
- OCT-B (B-Scan)
- Fundus (Color Photography)

Each modality goes through:

Phase 2: Image Preprocessing
Phase 3: Image Quality Assessment

Output: Approved and Rejected image datasets

Usage:

    # Interactive mode (prompts for modality selection)
    python run_pipeline.py

    # Process specific modality (non-interactive)
    python run_pipeline.py --modality octa
    python run_pipeline.py --modality octb
    python run_pipeline.py --modality fundus
    python run_pipeline.py --modality all

Author: Lekhan Raj
Project: AI-Based Multimodal Stroke & Alzheimer's Detection
"""

import argparse
import csv
import sys
import time
from pathlib import Path
from shutil import copy2


# ==========================================================
# PROJECT DIRECTORIES
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR / "datasets"

PROCESSED_DATASET_DIR = (
    DATASET_DIR / "processed"
)

APPROVED_DATASET_DIR = (
    DATASET_DIR / "approved"
)

REJECTED_DATASET_DIR = (
    DATASET_DIR / "rejected"
)

LOG_DIR = BASE_DIR / "logs"

QUALITY_REPORT = (
    LOG_DIR / "quality_assessment_report.csv"
)


SUPPORTED_MODALITIES = {
    "octa",
    "octb",
    "fundus",
}


# ==========================================================
# MODALITY SELECTION
# ==========================================================

def select_modalities_interactive():
    """
    Ask the user which modality should be processed (interactive mode).
    """

    print("\n" + "=" * 60)
    print("AI RETINAL DISEASE DETECTION SYSTEM")
    print("=" * 60)

    print("\nSelect Modality:\n")

    print("1. OCT-A   (Angiography - Vascular)")
    print("2. OCT-B   (B-Scan - Structural)")
    print("3. Fundus  (Color Photography)")
    print("4. All modalities")

    choice = input(
        "\nEnter your choice (1-4): "
    ).strip()

    if choice == "1":
        return ["octa"]
    elif choice == "2":
        return ["octb"]
    elif choice == "3":
        return ["fundus"]
    elif choice == "4":
        return ["octa", "octb", "fundus"]
    else:
        raise ValueError(
            "Invalid choice. "
            "Please select 1, 2, 3, or 4."
        )


def parse_command_line_arguments():
    """
    Parse command-line arguments.

    Returns
    -------
    list[str]
        List of modalities to process

    Raises
    ------
    ValueError
        If invalid modality is specified
    """

    parser = argparse.ArgumentParser(
        description=(
            "AI Retinal Disease Detection System - "
            "Phase 2 + Phase 3 Pipeline"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:

  # Interactive mode (prompts for modality selection)
  python run_pipeline.py

  # Process specific modality
  python run_pipeline.py --modality octa
  python run_pipeline.py --modality octb
  python run_pipeline.py --modality fundus

  # Process all modalities
  python run_pipeline.py --modality all
        """
    )

    parser.add_argument(
        "--modality",
        type=str,
        default=None,
        choices=["octa", "octb", "fundus", "all"],
        help=(
            "Specify modality to process. "
            "If not provided, interactive selection will be used. "
            "(default: interactive)"
        ),
    )

    args = parser.parse_args()

    # If no modality specified, use interactive selection
    if args.modality is None:
        return select_modalities_interactive()

    # Convert modality argument to list
    if args.modality == "all":
        return ["octa", "octb", "fundus"]
    else:
        return [args.modality]


# ==========================================================
# PHASE 2
# ==========================================================

def run_phase_2(modalities):
    """
    Execute Phase 2.

    Phase 2 is responsible only for
    image preprocessing.
    """

    from phase_2_preprocessing.batch_processor import (
        preprocess_uploaded_images,
    )

    print("\n" + "=" * 60)
    print("PHASE 2 - IMAGE PREPROCESSING")
    print("=" * 60)

    preprocess_uploaded_images(
        selected_modalities=modalities
    )

    print("\n✓ PHASE 2 COMPLETED")


# ==========================================================
# IMAGE FILE DISCOVERY
# ==========================================================

def get_processed_images(modality):
    """
    Return all processed images for a modality.
    """

    modality_folder = (
        PROCESSED_DATASET_DIR /
        modality
    )

    if not modality_folder.is_dir():

        return []

    supported_formats = {
        ".jpg",
        ".jpeg",
        ".png",
        ".bmp",
        ".tif",
        ".tiff",
    }

    return sorted(
        [
            path
            for path in modality_folder.iterdir()
            if (
                path.is_file()
                and path.suffix.lower()
                in supported_formats
            )
        ]
    )


# ==========================================================
# PHASE 3 - SINGLE IMAGE
# ==========================================================

def assess_and_store_image(
    image_path,
    modality,
):
    """
    Run Phase 3 on one processed image.

    Flow:

        Processed Image
              ↓
        Phase 3 Loader
              ↓
        Quality Assessment
              ↓
        ACCEPT / WARNING / REJECT
              ↓
        Approved / Rejected
    """

    from phase3_image_quality_assessment.src.main import (
        assess_image,
        load_image,
    )

    approved_folder = (
        APPROVED_DATASET_DIR /
        modality
    )

    rejected_folder = (
        REJECTED_DATASET_DIR /
        modality
    )

    approved_folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    rejected_folder.mkdir(
        parents=True,
        exist_ok=True,
    )

    print(
        "\nRunning Image Quality Assessment..."
    )

    # --------------------------------------------------
    # Load Phase 2 output
    # --------------------------------------------------

    image = load_image(
        str(image_path)
    )

    # --------------------------------------------------
    # Run Phase 3
    # --------------------------------------------------

    scores, decision, reason = (
        assess_image(image, modality=modality)
    )

    # --------------------------------------------------
    # Print results
    # --------------------------------------------------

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

    # --------------------------------------------------
    # Store image
    # --------------------------------------------------

    if decision in {
        "ACCEPT",
        "WARNING",
    }:

        destination_folder = (
            approved_folder
        )

        accepted = True

        print(
            "✓ Image stored in APPROVED"
        )

    else:

        destination_folder = (
            rejected_folder
        )

        accepted = False

        print(
            "✗ Image stored in REJECTED"
        )

    destination_path = (
        destination_folder /
        image_path.name
    )

    copy2(
        image_path,
        destination_path,
    )

    return {
        "image": image_path.name,
        "modality": modality,
        "blur": scores["Blur Score"],
        "brightness": scores[
            "Brightness Score"
        ],
        "contrast": scores[
            "Contrast Score"
        ],
        "noise": scores[
            "Noise Score"
        ],
        "overall": scores[
            "Overall Score"
        ],
        "decision": decision,
        "reason": reason,
        "accepted": accepted,
    }


# ==========================================================
# PHASE 3
# ==========================================================

def run_phase_3(modalities):
    """
    Execute Phase 3 on the outputs generated by Phase 2.

    Phase 3 is completely independent from Phase 2.
    The orchestrator connects the two phases.
    """

    print("\n" + "=" * 60)
    print("PHASE 3 - IMAGE QUALITY ASSESSMENT")
    print("=" * 60)

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    all_results = []

    total = 0
    accepted = 0
    warning = 0
    rejected = 0
    failed = 0
    skipped = 0

    start_time = time.time()

    # --------------------------------------------------
    # Process each modality
    # --------------------------------------------------

    for modality in modalities:

        print("\n" + "-" * 60)

        print(
            f"Quality Assessment Modality : "
            f"{modality.upper()}"
        )

        print("-" * 60)

        processed_images = (
            get_processed_images(
                modality
            )
        )

        print(
            f"Processed Images Found : "
            f"{len(processed_images)}"
        )

        total += len(
            processed_images
        )

        # --------------------------------------------------
        # Create output folders
        # --------------------------------------------------

        approved_folder = (
            APPROVED_DATASET_DIR /
            modality
        )

        rejected_folder = (
            REJECTED_DATASET_DIR /
            modality
        )

        approved_folder.mkdir(
            parents=True,
            exist_ok=True,
        )

        rejected_folder.mkdir(
            parents=True,
            exist_ok=True,
        )

        # --------------------------------------------------
        # Process images
        # --------------------------------------------------

        for index, image_path in enumerate(
            processed_images,
            start=1,
        ):

            print("\n" + "-" * 50)

            print(
                f"Phase 3 Image "
                f"{index}/{len(processed_images)}"
            )

            print(
                f"Image : "
                f"{image_path.name}"
            )

            # --------------------------------------------------
            # Check whether already finalized
            # --------------------------------------------------

            approved_path = (
                approved_folder /
                image_path.name
            )

            rejected_path = (
                rejected_folder /
                image_path.name
            )

            if (
                approved_path.exists()
                or rejected_path.exists()
            ):

                print(
                    "Skipped : "
                    "Already quality assessed"
                )

                skipped += 1

                continue

            # --------------------------------------------------
            # Run assessment
            # --------------------------------------------------

            try:

                result = (
                    assess_and_store_image(
                        image_path=image_path,
                        modality=modality,
                    )
                )

                all_results.append(
                    result
                )

                decision = (
                    result["decision"]
                )

                if decision == "ACCEPT":

                    accepted += 1

                elif decision == "WARNING":

                    warning += 1

                elif decision == "REJECT":

                    rejected += 1

                else:

                    failed += 1

                print(
                    "✓ Quality assessment completed"
                )

            except Exception as error:

                failed += 1

                print(
                    f"✗ Quality assessment failed:"
                    f" {error}"
                )

    # ==========================================================
    # SAVE QUALITY REPORT
    # ==========================================================

    with QUALITY_REPORT.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "image",
                "modality",
                "blur",
                "brightness",
                "contrast",
                "noise",
                "overall",
                "decision",
                "reason",
                "accepted",
            ],
        )

        writer.writeheader()

        for result in all_results:

            writer.writerow(
                result
            )

    # ==========================================================
    # PHASE 3 SUMMARY
    # ==========================================================

    execution_time = (
        time.time()
        - start_time
    )

    print("\n" + "=" * 60)
    print("PHASE 3 QUALITY ASSESSMENT SUMMARY")
    print("=" * 60)

    print(
        f"Total Processed Images : "
        f"{total}"
    )

    print(
        f"Accepted               : "
        f"{accepted}"
    )

    print(
        f"Accepted with Warning  : "
        f"{warning}"
    )

    print(
        f"Rejected               : "
        f"{rejected}"
    )

    print(
        f"Failed                 : "
        f"{failed}"
    )

    print(
        f"Skipped                : "
        f"{skipped}"
    )

    print(
        f"Execution Time         : "
        f"{execution_time:.2f} sec"
    )

    print(
        f"\nQuality Report:"
        f"\n{QUALITY_REPORT}"
    )

    print(
        f"\nApproved Dataset:"
        f"\n{APPROVED_DATASET_DIR}"
    )

    print(
        f"\nRejected Dataset:"
        f"\n{REJECTED_DATASET_DIR}"
    )

    print("=" * 60)

    return all_results


# ==========================================================
# PHASE 4 PLACEHOLDER
# ==========================================================

def run_phase_4():
    """
    Phase 4 will be connected here after
    Phase 2 and Phase 3 are finalized.

    Phase 4:
        Swin Transformer
    """

    print("\n" + "=" * 60)
    print("PHASE 4 - SWIN TRANSFORMER")
    print("=" * 60)

    print(
        "Phase 4 is not connected yet."
    )


# ==========================================================
# COMPLETE PIPELINE
# ==========================================================

def run_pipeline():
    """
    Run the complete currently implemented pipeline.

    Supports command-line arguments or interactive modality selection.
    """

    print("\n" + "=" * 60)
    print("AI RETINAL DISEASE DETECTION PIPELINE")
    print("=" * 60)

    try:

        # --------------------------------------------------
        # Select modality
        # --------------------------------------------------

        modalities = (
            parse_command_line_arguments()
        )

        print(
            "\nSelected Modalities:"
        )

        for modality in modalities:

            print(
                f"  ✓ {modality.upper()}"
            )

        # --------------------------------------------------
        # Phase 2
        # --------------------------------------------------

        run_phase_2(
            modalities
        )

        # --------------------------------------------------
        # Phase 3
        # --------------------------------------------------

        run_phase_3(
            modalities
        )

        # --------------------------------------------------
        # Phase 4
        # --------------------------------------------------

        run_phase_4()

        # --------------------------------------------------

        print("\n" + "=" * 60)
        print("PIPELINE EXECUTION COMPLETED")
        print("=" * 60)

    except KeyboardInterrupt:

        print(
            "\n\nPipeline stopped by user."
        )

    except Exception as error:

        print(
            "\n\nPIPELINE ERROR"
        )

        print(
            f"Error : {error}"
        )


# ==========================================================
# PROGRAM ENTRY POINT
# ==========================================================

if __name__ == "__main__":

    run_pipeline()