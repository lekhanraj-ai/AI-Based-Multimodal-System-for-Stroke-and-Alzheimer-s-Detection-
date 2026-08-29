import cv2
import numpy as np


def calculate_contrast(image):
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    contrast = np.std(gray)
    return contrast

def classify_contrast(contrast):
    if contrast < 20:
        return "Very Low"

    elif contrast < 40:
        return "Low"

    elif contrast < 70:
        return "Good"

    elif contrast < 100:
        return "High"

    else:
        return "Very High"


if __name__ == "__main__":

    from image_loader import load_image
    image_path = "../data/sample_images/sample.jpg"
    try:
        image = load_image(image_path)
        contrast = calculate_contrast(image)
        status = classify_contrast(contrast)
        print("\n------ Contrast Report ------")
        print(f"Contrast Score : {contrast:.2f}")
        print(f"Status         : {status}")
    except Exception as error:
        print(error)
