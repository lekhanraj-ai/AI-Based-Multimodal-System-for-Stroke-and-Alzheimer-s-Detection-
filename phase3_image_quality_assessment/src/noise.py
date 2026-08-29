import cv2
import numpy as np


def calculate_noise(image):
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    blurred = cv2.GaussianBlur(gray, (3, 3), 0)

    noise = gray.astype(np.float32) - blurred.astype(np.float32)

    noise_score = np.std(noise)

    return noise_score


def classify_noise(noise_score):
    if noise_score < 5:
        return "Very Low"
    elif noise_score < 10:
        return "Low"
    elif noise_score < 20:
        return "Moderate"
    elif noise_score < 30:
        return "High"
    else:
        return "Very High"


if __name__ == "__main__":

    from image_loader import load_image
    image_path = "../data/sample_images/sample.jpg"

    try:
        image = load_image(image_path)
        noise_score = calculate_noise(image)
        status = classify_noise(noise_score)
        print("\n------ Noise Detection Report ------")
        print(f"Noise Score : {noise_score:.2f}")
        print(f"Status      : {status}")
    except Exception as error:
        print(error)
