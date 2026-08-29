"""
resize.py

High Quality Image Resize with Aspect Ratio Preservation

This module implements aspect-ratio-preserving resize
with padding to obtain consistent output dimensions.

Supports:
- Fundus (RGB)
- OCT-A (Grayscale)
- OCT-B (Grayscale)

Output: Always (height, width) with padding as needed.

Author : Lekhan Raj
Project : AI-Based Multimodal Retinal Disease Detection
"""

import cv2
import numpy as np


def resize_image(image, width=224, height=224):
    """
    Resize image preserving aspect ratio.

    Uses padding (black borders) to achieve target dimensions.
    This ensures consistent output for downstream neural networks.

    Parameters
    ----------
    image : ndarray
        Input image (grayscale or RGB).

    width : int
        Target width (default: 224).

    height : int
        Target height (default: 224).

    Returns
    -------
    ndarray
        Resized image with target dimensions and black padding.

    Algorithm
    ---------
    1. Calculate aspect ratios (image and target).
    2. Determine which dimension is limiting.
    3. Resize to fit within target without cropping.
    4. Pad with black borders to reach target dimensions.
    5. Center the image in the padded area.
    """

    current_height, current_width = image.shape[:2]

    # Already correct size
    if current_width == width and current_height == height:
        return image

    # Calculate aspect ratios
    image_aspect = current_width / current_height
    target_aspect = width / height

    # Determine scale factor to preserve aspect ratio
    # without exceeding target dimensions
    if image_aspect > target_aspect:
        # Image is wider relative to target
        scale = width / current_width
    else:
        # Image is taller relative to target
        scale = height / current_height

    # Calculate new dimensions after scaling
    new_width = int(current_width * scale)
    new_height = int(current_height * scale)

    # Determine interpolation method
    if new_width > width or new_height > height:
        interpolation = cv2.INTER_AREA
    else:
        interpolation = cv2.INTER_CUBIC

    # Resize image
    resized = cv2.resize(
        image,
        (new_width, new_height),
        interpolation=interpolation
    )

    # Create padded image with target dimensions
    # For grayscale: pad with 0 (black)
    # For RGB: pad with [0, 0, 0] (black)
    if len(image.shape) == 2:
        # Grayscale image
        padded = np.zeros(
            (height, width),
            dtype=image.dtype
        )
    else:
        # Color image (RGB)
        padded = np.zeros(
            (height, width, image.shape[2]),
            dtype=image.dtype
        )

    # Calculate padding offsets to center the image
    y_offset = (height - new_height) // 2
    x_offset = (width - new_width) // 2

    # Place resized image in the center of padded image
    padded[
        y_offset:y_offset + new_height,
        x_offset:x_offset + new_width
    ] = resized

    return padded