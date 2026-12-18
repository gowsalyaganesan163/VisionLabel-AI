from pathlib import Path
import cv2

def image_dimensions(image_path):
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError("The uploaded file is not a readable image.")
    height, width = image.shape[:2]
    return width, height

def annotate_image(image_path, objects, output_path):
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError("Could not open source image.")
    for obj in objects:
        x1, y1, x2, y2 = [int(round(obj[k])) for k in ("x1", "y1", "x2", "y2")]
        cv2.rectangle(image, (x1, y1), (x2, y2), (40, 210, 120), 2)
        label = f"{obj.get('label', 'object')} {float(obj.get('confidence', 1)):.2f}"
        cv2.putText(image, label, (x1, max(20, y1 - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (40, 210, 120), 2)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(output_path), image):
        raise ValueError("Could not save annotated image.")
