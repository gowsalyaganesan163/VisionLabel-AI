import os
from ultralytics import YOLO

class ObjectDetector:
    """COCO-pretrained YOLO detector. Set YOLO_MODEL to use another weights file."""
    def __init__(self):
        model_path = os.environ.get("YOLO_MODEL", "yolov8n.pt")
        self.model = YOLO(model_path)

    def detect(self, image_path, confidence=0.25):
        results = self.model.predict(source=str(image_path), conf=confidence, verbose=False)
        detections = []
        for result in results:
            names = result.names
            if result.boxes is None:
                continue
            for box in result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                class_id = int(box.cls[0].item())
                detections.append({
                    "label": str(names[class_id]),
                    "confidence": round(float(box.conf[0].item()), 4),
                    "x1": float(x1), "y1": float(y1),
                    "x2": float(x2), "y2": float(y2)
                })
        return detections
