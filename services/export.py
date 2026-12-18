import json
from pathlib import Path

def export_yolo(data, output_dir):
    """YOLO format: class_id x_center y_center width height (normalized)."""
    output_dir = Path(output_dir)
    labels = sorted({obj["label"] for obj in data["objects"]})
    class_map = {label: i for i, label in enumerate(labels)}
    lines = []
    w, h = data["width"], data["height"]
    for obj in data["objects"]:
        xc = ((obj["x1"] + obj["x2"]) / 2) / w
        yc = ((obj["y1"] + obj["y2"]) / 2) / h
        bw = (obj["x2"] - obj["x1"]) / w
        bh = (obj["y2"] - obj["y1"]) / h
        lines.append(f"{class_map[obj['label']]} {xc:.6f} {yc:.6f} {bw:.6f} {bh:.6f}")
    path = output_dir / f"{data['id']}_yolo.txt"
    path.write_text("\n".join(lines), encoding="utf-8")
    (output_dir / f"{data['id']}_classes.json").write_text(
        json.dumps(class_map, indent=2), encoding="utf-8")
    return path

def export_coco(data, output_dir):
    output_dir = Path(output_dir)
    labels = sorted({obj["label"] for obj in data["objects"]})
    categories = [{"id": i + 1, "name": label, "supercategory": "object"}
                  for i, label in enumerate(labels)]
    category_ids = {c["name"]: c["id"] for c in categories}
    annotations = []
    for i, obj in enumerate(data["objects"], start=1):
        x, y = obj["x1"], obj["y1"]
        w, h = obj["x2"] - x, obj["y2"] - y
        annotations.append({
            "id": i, "image_id": 1, "category_id": category_ids[obj["label"]],
            "bbox": [x, y, w, h], "area": w * h, "iscrowd": 0
        })
    payload = {
        "images": [{"id": 1, "file_name": data["filename"],
                    "width": data["width"], "height": data["height"]}],
        "annotations": annotations, "categories": categories
    }
    path = output_dir / f"{data['id']}_coco.json"
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path
