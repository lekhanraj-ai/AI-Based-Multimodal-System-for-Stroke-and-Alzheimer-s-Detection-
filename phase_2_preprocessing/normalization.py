"""
normalization.py

Image Normalization

Purpose:
--------
Normalize image pixel values to the range [0,1]
before feature extraction.

Supports:
- Fundus
- OCT-A
- OCT-B

Author: Lekhan Raj
Project: AI Retinal Disease Detection
"""

import numpy as np


def normalize_image(image):
    """
    Normalize image to range [0,1].

    Parameters
    ----------
    image : numpy.ndarray

    Returns
    -------
    numpy.ndarray
    """

    image = image.astype(np.float32)

    image = image / 255.0

    return image


def denormalize_image(image):
    """
    Convert normalized image back to uint8
    for saving or visualization.

    Parameters
    ----------
    image : numpy.ndarray

    Returns
    -------
    numpy.ndarray
    """

    image = np.clip(image * 255.0, 0, 255)

    return image.astype(np.uint8)
