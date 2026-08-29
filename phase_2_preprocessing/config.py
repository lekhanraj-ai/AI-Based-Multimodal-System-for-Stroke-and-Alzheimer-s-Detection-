"""
config.py

Configuration file for Phase 2 Image Preprocessing.

Supported Modalities
--------------------
1. OCT-A  -> Stroke Analysis
2. OCT-B  -> Alzheimer's Analysis
3. Fundus -> Color Fundus Photography

Author : Lekhan Raj
Project : AI-Based Multimodal Stroke & Alzheimer's Detection
"""

SUPPORTED_MODALITIES = {"octa", "octb", "fundus"}

PREPROCESSING_CONFIG = {

    # =====================================================
    # OCT-A (Angiography)
    # =====================================================

    "octa": {

        "description": "OCT Angiography (Vascular)",

        "crop": {
            "enabled": True,
            "margin": 15
        },

        "median": {
            "kernel_size": 3
        },

        "gaussian": {
            "kernel_size": (3, 3),
            "sigma": 0
        },

        "clahe": {
            "clip_limit": 2.2,
            "tile_grid_size": (8, 8)
        },

        "resize": {
            "width": 224,
            "height": 224
        }

    },

    # =====================================================
    # OCT-B (B-Scan)
    # =====================================================

    "octb": {

        "description": "OCT B-Scan (Structural)",

        "crop": {
            "enabled": True,
            "margin": 20
        },

        "median": {
            "kernel_size": 3
        },

        "gaussian": {
            "kernel_size": (3, 3),
            "sigma": 0
        },

        "clahe": {
            "clip_limit": 2.3,
            "tile_grid_size": (8, 8)
        },

        "resize": {
            "width": 224,
            "height": 224
        }

    },

    # =====================================================
    # FUNDUS (Color Fundus Photography)
    # =====================================================

    "fundus": {

        "description": "Color Fundus Photography",

        "crop": {
            "enabled": False,
            "margin": 0
        },

        "median": {
            "kernel_size": 3
        },

        "gaussian": {
            "kernel_size": (3, 3),
            "sigma": 0
        },

        "clahe": {
            "clip_limit": 2.0,
            "tile_grid_size": (8, 8)
        },

        "resize": {
            "width": 224,
            "height": 224
        }

    }

}