"""
Test script for Phase 2 Image Preprocessing.

Supported Modalities
--------------------
1. OCT-A  -> Stroke Analysis
2. OCT-B  -> Alzheimer's Analysis
"""

from phase_2_preprocessing.batch_processor import (
    preprocess_uploaded_images,
)


def main():
    print("\n" + "=" * 60)
    print("PHASE 2 - IMAGE PREPROCESSING")
    print("=" * 60)

    print("\nSelect Modality\n")
    print("1. OCT-A (Stroke Analysis)")
    print("2. OCT-B (Alzheimer's Analysis)")
    print("3. Both OCT-A and OCT-B")

    choice = input("\nEnter your choice : ").strip()

    if choice == "1":
        modalities = ["octa"]

    elif choice == "2":
        modalities = ["octb"]

    elif choice == "3":
        modalities = ["octa", "octb"]

    else:
        print("\nInvalid choice.")
        return

    preprocess_uploaded_images(modalities)


if __name__ == "__main__":
    main()