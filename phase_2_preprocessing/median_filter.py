"""
median_filter.py

Median Filtering

Purpose:
--------
Removes salt-and-pepper noise while preserving edges.

Supports:
- Fundus
- OCT-A
- OCT-B

Author: Lekhan Raj
Project: AI Retinal Disease Detection
"""

import cv2


def apply_median_filter(
    image,
    kernel_size=3
):
    """
    Apply Median Filter.

    Parameters
    ----------
    image : numpy.ndarray
        Input image.

    kernel_size : int
        Median filter kernel size.
        Must be an odd integer.

    Returns
    -------
    numpy.ndarray
        Filtered image.
    """

    # OpenCV requires an odd kernel size
    if kernel_size % 2 == 0:
        raise ValueError(
            "Median filter kernel size must be an odd number."
        )

    filtered_image = cv2.medianBlur(
        image,
        kernel_size
    )

    return filtered_image