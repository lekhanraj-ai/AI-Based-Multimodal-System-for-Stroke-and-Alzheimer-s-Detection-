"""
gaussian_filter.py

Gaussian Filtering

Purpose:
--------
Removes Gaussian noise while preserving important retinal
structures as much as possible.

Supports:
- Fundus
- OCT-A
- OCT-B

Author: Lekhan Raj
Project: AI Retinal Disease Detection
"""

import cv2


def apply_gaussian_filter(
    image,
    kernel_size=(3, 3),
    sigma=0
):
    """
    Apply Gaussian Blur.

    Parameters
    ----------
    image : numpy.ndarray
        Input image.

    kernel_size : tuple
        Gaussian kernel size.

    sigma : float
        Standard deviation.

    Returns
    -------
    numpy.ndarray
        Filtered image.
    """

    filtered_image = cv2.GaussianBlur(
        image,
        kernel_size,
        sigma
    )

    return filtered_image