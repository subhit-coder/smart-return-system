
from ultralytics import YOLO
import os

# Load pretrained YOLO model
MODEL_NAME = "yolo11n.pt"

model = YOLO(MODEL_NAME)


def detect_objects(image_path):

    if not os.path.exists(image_path):
        return {
            "success": False,
            "message": "Image not found",
            "detections": []
        }

    try:
        results = model(image_path)

        detections = []

        for result in results:

            for box in result.boxes:

                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                detections.append({
                    "object": model.names[class_id],
                    "confidence": round(confidence * 100, 2)
                })

        return {
            "success": True,
            "message": "Object detection completed",
            "detections": detections
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e),
            "detections": []
        }
