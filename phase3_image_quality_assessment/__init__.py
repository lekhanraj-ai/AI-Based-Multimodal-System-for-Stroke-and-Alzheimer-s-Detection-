"""
Phase 3 - Image Quality Assessment Module

This module provides comprehensive image quality assessment for retinal images
with support for multiple modalities (OCT-A, OCT-B, Fundus).

Key Features:
- Modality-aware quality metrics
- Configurable thresholds
- Comprehensive quality scoring (0-100 scale)
- ACCEPT/WARNING/REJECT decisions
- Detailed quality reporting

Usage:

    from phase3_image_quality_assessment.src.main import assess_image
    from phase3_image_quality_assessment.src.image_loader import load_image

    # Load and assess an image
    image = load_image("path/to/image.png")
    scores, decision, reason = assess_image(image, modality="octa")

    # Command-line usage
    python -m phase3_image_quality_assessment.src.main path/to/image.png --modality octa

Author: Lekhan Raj
Project: AI Retinal Disease Detection
"""
