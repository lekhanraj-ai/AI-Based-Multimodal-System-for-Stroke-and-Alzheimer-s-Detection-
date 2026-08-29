# Retinal Disease Detection Backend

Research-grade retinal image processing and quality assessment pipeline supporting OCT-A, OCT-B, and Fundus imaging modalities.

## Overview

This project implements a two-phase pipeline for retinal image preprocessing and quality assessment:

- **Phase 2**: Image Preprocessing (Normalization, Enhancement, Resizing)
- **Phase 3**: Image Quality Assessment (Technical Quality Scoring)

### Supported Modalities

1. **OCT-A** (OCT Angiography) - Vascular imaging
2. **OCT-B** (OCT B-Scan) - Structural imaging  
3. **Fundus** (Color Fundus Photography) - Color imaging

## Dataset Structure

```
project_backend/
├── datasets/
│   ├── raw/               ← Input raw images
│   │   ├── octa/
│   │   ├── octb/
│   │   └── fundus/
│   │
│   ├── processed/         ← Phase 2 outputs
│   │   ├── octa/
│   │   ├── octb/
│   │   └── fundus/
│   │
│   ├── approved/          ← Phase 3 accepted images
│   │   ├── octa/
│   │   ├── octb/
│   │   └── fundus/
│   │
│   └── rejected/          ← Phase 3 rejected images
│       ├── octa/
│       ├── octb/
│       └── fundus/
│
├── logs/                  ← Execution logs
├── phase_2_preprocessing/ ← Preprocessing module
└── phase3_image_quality_assessment/ ← Quality assessment module
```

## Quick Start

### Run Full Pipeline (Phase 2 + Phase 3)

**Interactive mode** (select modality when prompted):
```bash
python run_pipeline.py
```

**Specific modality**:
```bash
python run_pipeline.py --modality octa
python run_pipeline.py --modality octb
python run_pipeline.py --modality fundus
python run_pipeline.py --modality all
```

### Run Phase 2 Only (Preprocessing)

Independent preprocessing execution:
```bash
python -c "
from phase_2_preprocessing.batch_processor import preprocess_uploaded_images
preprocess_uploaded_images(['octa', 'octb', 'fundus'])
"
```

### Run Phase 3 Only (Quality Assessment)

Test quality assessment on a single image:
```bash
python phase3_image_quality_assessment/src/main.py path/to/image.png --modality octa
```

## Phase 2: Image Preprocessing

### Overview

Phase 2 performs standardized preprocessing on retinal images:

1. **Image Loading & Validation** - Verify image integrity
2. **Black Border Removal** - Remove artificial borders (OCT only)
3. **Median Filtering** - Remove salt-and-pepper noise
4. **Gaussian Filtering** - Smooth Gaussian noise
5. **CLAHE** - Improve contrast conservatively
   - For Fundus: LAB-based CLAHE on luminance channel (preserves color)
   - For OCT: Direct CLAHE on grayscale
6. **Aspect-Ratio-Preserving Resize** - Resize to 224×224 with padding
7. **Normalization & Validation** - Prepare for neural networks

### Outputs

- **Processed Image Dimensions**: 224×224 (consistent for Swin Transformer)
- **Output Format**: PNG with uint8 encoding
- **Pixel Values**: [0, 255]
- **Naming Convention**: `{original_filename}_processed.png`

### Configuration

Modality-specific parameters in `phase_2_preprocessing/config.py`:

```python
PREPROCESSING_CONFIG = {
    "octa": {
        "crop": {"enabled": True, "margin": 15},
        "clahe": {"clip_limit": 2.2, "tile_grid_size": (8, 8)},
        "resize": {"width": 224, "height": 224}
    },
    "octb": {
        "crop": {"enabled": True, "margin": 20},
        "clahe": {"clip_limit": 2.3, "tile_grid_size": (8, 8)},
        "resize": {"width": 224, "height": 224}
    },
    "fundus": {
        "crop": {"enabled": False},  # Preserve full field
        "clahe": {"clip_limit": 2.0, "tile_grid_size": (8, 8)},
        "resize": {"width": 224, "height": 224}
    }
}
```

### Key Features

- **Aspect-Ratio Preservation**: Images are resized while maintaining aspect ratio, then centered with black padding
- **Modality-Aware Processing**:
  - OCT images: Border cropping enabled for artificial boundary removal
  - Fundus images: No cropping (full circular field of view is clinically important)
- **Safe Batch Processing**: Rerun-safe; skips already-processed images
- **Comprehensive Logging**: Failed images tracked in `logs/failed_images.txt`

## Phase 3: Image Quality Assessment

### Overview

Phase 3 evaluates preprocessed images using four technical quality metrics:

1. **Blur Detection** (Laplacian variance)
2. **Brightness Analysis** (Mean intensity)
3. **Contrast Evaluation** (Standard deviation)
4. **Noise Estimation** (High-frequency residual)

All metrics are normalized to 0-100 scale for combined scoring.

### Output Format

```python
{
    "Blur Score": 92.5,           # 0-100
    "Brightness Score": 87.3,      # 0-100
    "Contrast Score": 91.0,        # 0-100
    "Noise Score": 85.2,           # 0-100
    "Overall Score": 89.0,         # 0-100 (weighted average)
    "Modality": "octa",
}
```

### Decision Making

Based on configurable thresholds in `phase3_image_quality_assessment/src/config.py`:

```python
DECISION_THRESHOLDS = {
    "ACCEPT_THRESHOLD": 70,      # >= 70: ACCEPT
    "WARNING_THRESHOLD": 50,     # >= 50 & < 70: WARNING  
    "REJECT_THRESHOLD": 50,      # < 50: REJECT
}

WARNING_POLICY = "approve"  # How to handle WARNING images
```

### Decisions

- **ACCEPT** (≥ 70): Image meets technical quality requirements for downstream processing
- **WARNING** (50-69): Image has acceptable quality with potential minor issues
- **REJECT** (< 50): Image does not meet minimum quality standards

### Image Routing

After quality assessment:

- **ACCEPT/WARNING** (if `WARNING_POLICY = "approve"`) → `datasets/approved/<modality>/`
- **REJECT** → `datasets/rejected/<modality>/`
- **WARNING** (if `WARNING_POLICY = "reject"`) → `datasets/rejected/<modality>/`

### Modality-Aware Configuration

Each modality has specific quality thresholds in `config.py`:

```python
QUALITY_CONFIG = {
    "octa": {
        "blur": {"raw_threshold_acceptable": 80},
        "brightness": {"ideal_brightness": 130, "acceptable_range": (80, 180)},
        "contrast": {"acceptable_range": (20, 100)},
        "noise": {"raw_threshold_acceptable": 15}
    },
    "octb": {
        "blur": {"raw_threshold_acceptable": 100},
        "brightness": {"ideal_brightness": 140, "acceptable_range": (85, 185)},
        "contrast": {"acceptable_range": (25, 100)},
        "noise": {"raw_threshold_acceptable": 15}
    },
    "fundus": {
        "blur": {"raw_threshold_acceptable": 120},
        "brightness": {"ideal_brightness": 125, "acceptable_range": (70, 180)},
        "contrast": {"acceptable_range": (25, 100)},
        "noise": {"raw_threshold_acceptable": 16}
    }
}
```

### Important Notes

⚠️ **Technical Quality Only**: Phase 3 scores assess *technical image quality* only. They do NOT provide:
- Medical diagnosis
- Clinical assessment  
- Pathological interpretation

Quality assessment is configurable and threshold values should be adjusted based on your specific dataset characteristics.

## Usage Examples

### Example 1: Process Single Modality

```bash
python run_pipeline.py --modality octa
```

### Example 2: Process All Modalities

```bash
python run_pipeline.py --modality all
```

### Example 3: Assess Single Image (Phase 3 Only)

```bash
python phase3_image_quality_assessment/src/main.py datasets/processed/octa/my_image_processed.png --modality octa
```

### Example 4: Programmatic Usage

```python
from phase_2_preprocessing.pipeline import preprocess_image
from phase3_image_quality_assessment.src.main import assess_image
from phase3_image_quality_assessment.src.image_loader import load_image

# Preprocess image
preprocess_image(
    input_path="datasets/raw/octa/my_image.png",
    output_path="datasets/processed/octa/my_image_processed.png",
    modality="octa"
)

# Assess quality
image = load_image("datasets/processed/octa/my_image_processed.png")
scores, decision, reason = assess_image(image, modality="octa")

print(f"Overall Quality Score: {scores['Overall Score']}")
print(f"Decision: {decision}")
```

## Output Report

Pipeline execution generates `logs/quality_assessment_report.csv` with columns:

```
image,modality,blur,brightness,contrast,noise,overall,decision,reason,accepted
```

## Configuration & Customization

### Modify Preprocessing Parameters

Edit `phase_2_preprocessing/config.py`:

```python
PREPROCESSING_CONFIG = {
    "octa": {
        "clahe": {
            "clip_limit": 2.5,  # Increase contrast enhancement
            "tile_grid_size": (8, 8)
        },
        # ... other parameters
    }
}
```

### Modify Quality Thresholds

Edit `phase3_image_quality_assessment/src/config.py`:

```python
DECISION_THRESHOLDS = {
    "ACCEPT_THRESHOLD": 75,    # Stricter acceptance
    "WARNING_THRESHOLD": 60,   # Adjust warning range
}
```

## Logging & Debugging

### Failed Images Log

Failed images during preprocessing are logged in:
```
logs/failed_images.txt
```

Format:
```
{filename} | {modality} | {error_type} | {error_message}
```

### Quality Assessment Report

Complete assessment results in:
```
logs/quality_assessment_report.csv
```

### Console Output

Each phase prints detailed progress:
- Phase 2: Per-image preprocessing steps
- Phase 3: Per-image quality scores and decisions

## Performance Considerations

### Batch Processing

- Preprocessing: ~0.05 sec per image (CPU)
- Quality Assessment: ~0.01 sec per image (CPU)
- Full pipeline: ~0.1-0.2 sec per image on typical hardware

### Memory Usage

- Phase 2: ~100-200 MB per image (temporary)
- Phase 3: ~50 MB per image
- Cumulative memory: Depends on batch size

### Optimization Tips

1. **Process by modality separately** to reduce memory churn
2. **Use batch processing** rather than single images
3. **Rerun safely** - already processed images are automatically skipped
4. **Monitor logs** for failure patterns

## Future Enhancements (Phase 4+)

Current pipeline is ready for downstream processing:

- **Phase 4**: Swin Transformer (Image classification)
- **Phase 5**: Dynamic Modality Reliability Attention
- **Phase 6**: Clinical AI Integration
- **Phase 7+**: Disease prediction and explainability

All approved images are in 224×224×1 (OCT grayscale) or 224×224×3 (Fundus RGB) format with valid pixel values, making them ready for neural network input.

## Important Disclaimers

⚠️ **Research Use Only**: This project is for research purposes only.

- No medical diagnosis or clinical decision-making
- Not FDA-approved or clinically validated
- Should not be used in clinical practice
- All outputs require expert medical review

## Project Structure

```
phase_2_preprocessing/
├── pipeline.py              # Main preprocessing pipeline
├── batch_processor.py       # Batch processing orchestration
├── config.py                # Configuration (modality-specific)
├── utils.py                 # Utility functions
├── resize.py                # Aspect-ratio-preserving resize
├── normalization.py         # Image normalization
├── clahe.py                 # CLAHE enhancement
├── median_filter.py         # Median filtering
├── gaussian_filter.py       # Gaussian filtering
└── tests/                   # Test suite
    └── test_preprocessing.py

phase3_image_quality_assessment/
├── src/
│   ├── main.py              # Main quality assessment
│   ├── config.py            # Quality thresholds (modality-aware)
│   ├── image_loader.py      # Image loading utilities
│   ├── blur_detection.py    # Blur metric calculation
│   ├── brightness.py        # Brightness metric calculation
│   ├── contrast.py          # Contrast metric calculation
│   ├── noise.py             # Noise metric calculation
│   ├── quality_score.py     # Score normalization & combination
│   └── decision.py          # Decision making logic
└── data/
    └── sample_images/       # Optional sample images

run_pipeline.py              # Main orchestrator (CLI entry point)
```

## Command Line Interface

### Full Help

```bash
python run_pipeline.py --help
```

Output:
```
usage: run_pipeline.py [-h] [--modality {octa,octb,fundus,all}]

AI Retinal Disease Detection System - Phase 2 + Phase 3 Pipeline

options:
  -h, --help            show this help message and exit
  --modality {octa,octb,fundus,all}
                        Specify modality to process
```

## Troubleshooting

### Issue: Import errors

**Solution**: Ensure you're in the `project_backend` directory:
```bash
cd d:\AI_Retinal_Disease_Detection\project_backend
python run_pipeline.py
```

### Issue: Images not found

**Solution**: Verify images are in correct directories:
```
datasets/raw/octa/
datasets/raw/octb/
datasets/raw/fundus/
```

### Issue: Low quality scores

**Solution**: Check brightness scores are very low for OCT. This is normal - OCT images are darker. Adjust thresholds if needed in `config.py`.

### Issue: All images rejected

**Solution**: Review quality thresholds in `phase3_image_quality_assessment/src/config.py`. Current thresholds may be too strict for your dataset.

## License & Attribution

Author: Lekhan Raj

Project: AI-Based Multimodal Stroke & Alzheimer's Detection

Research-oriented implementation for image preprocessing and quality assessment.

