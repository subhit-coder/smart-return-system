
import cv2
import numpy as np

def analyze_image(image_path):

    # Read uploaded image
    image = cv2.imread(image_path)

    if image is None:
        return {
            "status": "Error",
            "message": "Unable to read image"
        }

    # Resize image
    image = cv2.resize(image, (500, 500))

    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Detect edges
    edges = cv2.Canny(gray, 100, 200)

    # Calculate edge percentage
    edge_pixels = np.count_nonzero(edges)
    total_pixels = edges.size

    edge_percentage = (edge_pixels / total_pixels) * 100

    return {
        "status": "Analyzed",
        "edge_percentage": round(edge_percentage, 2),
        "message": "Image analysis completed"
    }