# Quick Reference Guide

## TL;DR - Common Commands

### Run Full Pipeline (All Modalities)
```bash
python run_pipeline.py --modality all
```

### Process Single Modality
```bash
python run_pipeline.py --modality octa    # OCT-A only
python run_pipeline.py --modality octb    # OCT-B only
python run_pipeline.py --modality fundus  # Fundus only
```

### Interactive Mode
```bash
python run_pipeline.py
# Then select modality from menu
```

### Assess Single Image (Phase 3 Only)
```bash
python phase3_image_quality_assessment/src/main.py path/to/image.png --modality octa
```

## Supported Modalities

| Modality | Type | Color | Typical Content |
|----------|------|-------|-----------------|
| **octa** | OCT Angiography | Grayscale | Blood vessels |
| **octb** | OCT B-Scan | Grayscale | Retinal layers |
| **fundus** | Color Photography | RGB | Full eye fundus |

## Input/Output Directories

**Input**: Place raw images in:
- `datasets/raw/octa/`
- `datasets/raw/octb/`
- `datasets/raw/fundus/`

**Output** (Phase 2 only):
- `datasets/processed/octa/`
- `datasets/processed/octb/`
- `datasets/processed/fundus/`

**Final Output** (Phase 2 + Phase 3):
- `datasets/approved/` → High quality images
- `datasets/rejected/` → Low quality images

## Configuration

**Phase 2 Parameters**:
- File: `phase_2_preprocessing/config.py`
- Modify: Border cropping, CLAHE settings, resize parameters

**Phase 3 Thresholds**:
- File: `phase3_image_quality_assessment/src/config.py`
- Modify: Quality thresholds, decision boundaries, metric weights

## Output Reports

**Quality Assessment Report**:
- `logs/quality_assessment_report.csv`
- Contains all quality scores and decisions

**Failed Images Log**:
- `logs/failed_images.txt`
- Images that couldn't be processed

## Quality Decision Levels

| Score | Status | Result |
|-------|--------|--------|
| ≥ 70 | ✅ ACCEPT | Approved (suitable for AI) |
| 50-69 | ⚠️ WARNING | May have issues (configurable) |
| < 50 | ❌ REJECT | Unsuitable for processing |

## Important Notes

⚠️ **Technical Quality Only**: Scores assess image technical quality, NOT medical validity.

✅ **Swin Transformer Ready**: All approved images are 224×224, ready for neural networks.

🔄 **Safe Rerun**: Already-processed images are skipped automatically.

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Image not found | Check `datasets/raw/<modality>/` |
| Import error | Run from `project_backend` directory |
| All rejected | Lower thresholds in config.py |
| Fundus looks like grayscale | Run with `--modality fundus` (uses LAB-CLAHE) |

## Performance

- Preprocessing: ~0.05 sec/image
- Quality assessment: ~0.01 sec/image
- Full pipeline: ~0.2 sec/image

## Quick Python Example

```python
from phase_2_preprocessing.pipeline import preprocess_image
from phase3_image_quality_assessment.src.main import assess_image
from phase3_image_quality_assessment.src.image_loader import load_image

# Preprocess image
preprocess_image("raw.png", "processed.png", "octa")

# Assess quality
image = load_image("processed.png")
scores, decision, reason = assess_image(image, modality="octa")
print(f"Score: {scores['Overall Score']} → {decision}")
```

## Help & Documentation

- **README.md**: Comprehensive guide (1500+ lines)
- **IMPLEMENTATION_SUMMARY.md**: Technical details
- **config.py**: Inline configuration documentation
- CLI help: `python run_pipeline.py --help`

## Support

For issues or questions, check:
1. README.md - Full documentation
2. IMPLEMENTATION_SUMMARY.md - Technical details
3. config.py - Parameter descriptions
4. logs/ - Error messages and reports
