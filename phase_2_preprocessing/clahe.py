"""
clahe.py

Contrast Limited Adaptive Histogram Equalization (CLAHE)

Works for:
- Fundus
- OCT-A
- OCT-B

Author: Lekhan Raj
Project: AI Retinal Disease Detection
"""

import cv2


def apply_clahe(
    image,
    clip_limit=2.0,
    tile_grid_size=(8, 8)
):
    """
    Apply CLAHE enhancement.

    Parameters
    ----------
    image : numpy.ndarray

    clip_limit : float

    tile_grid_size : tuple

    Returns
    -------
    numpy.ndarray
    """

    # ---------- COLOR IMAGE (Fundus) ----------

    if len(image.shape) == 3:

        lab = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2LAB
        )

        l_channel, a_channel, b_channel = cv2.split(lab)

        clahe = cv2.createCLAHE(
            clipLimit=clip_limit,
            tileGridSize=tile_grid_size
        )

        l_channel = clahe.apply(l_channel)

        enhanced = cv2.merge(
            (l_channel, a_channel, b_channel)
        )

        enhanced = cv2.cvtColor(
            enhanced,
            cv2.COLOR_LAB2BGR
        )

        return enhanced

    # ---------- GRAYSCALE IMAGE (OCT/OCT-A) ----------

    else:

        clahe = cv2.createCLAHE(
            clipLimit=clip_limit,
            tileGridSize=tile_grid_size
        )

        enhanced = clahe.apply(image)

        return enhanced