import cv2
import numpy as np

def calculate_brightness(image):
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    brightness = np.mean(gray)
    return brightness

def classify_brightness(brightness):
    if brightness < 50:
        return "Very Dark"

    elif brightness < 100:
        return "Dark"

    elif brightness < 180:
        return "Good"

    elif brightness < 220:
        return "Bright"

    else:
        return "Overexposed"

if __name__ == "__main__":
    from image_loader import load_image
    image_path = "../data/sample_images/sample.jpg"
    try:
        image = load_image(image_path)
        brightness = calculate_brightness(image)
        status = classify_brightness(brightness)
        print("\n------ Brightness Report ------")
        print(f"Brightness Score : {brightness:.2f}")
        print(f"Status           : {status}")
    except Exception as error:
        print(error)
