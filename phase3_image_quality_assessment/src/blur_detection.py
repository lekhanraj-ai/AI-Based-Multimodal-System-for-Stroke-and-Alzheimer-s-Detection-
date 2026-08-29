import cv2
import numpy as np


def calculate_blur_score(image):
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    blur_score = cv2.Laplacian(gray, cv2.CV_64F).var()
    return blur_score


def classify_blur(blur_score):
    if blur_score < 50:
        return "Very Blurry"
    elif blur_score < 100:
        return "Blurry"
    elif blur_score < 200:
        return "Acceptable"
    else:
        return "Sharp"


if __name__ == "__main__":
    from image_loader import load_image

    image_path = "../data/sample_images/sample.jpg"

    try:
        image = load_image(image_path)
        score = calculate_blur_score(image)
        status = classify_blur(score)

        print("\n------ Blur Detection Report ------")
        print(f"Blur Score : {score:.2f}")
        print(f"Status     : {status}")
    except Exception as error:
        print(error)