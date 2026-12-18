import json
import os
import uuid
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory, jsonify
from werkzeug.utils import secure_filename
from models.detector import ObjectDetector
from models.captioner import ImageCaptioner
from services.annotation import annotate_image, image_dimensions
from services.export import export_yolo, export_coco

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
ANNOTATED_DIR = BASE_DIR / "annotated"
EXPORT_DIR = BASE_DIR / "exports"
for folder in (UPLOAD_DIR, ANNOTATED_DIR, EXPORT_DIR):
    folder.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp"}
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

detector = ObjectDetector()
captioner = ImageCaptioner()
# Lightweight in-memory index for this demo. Files and annotations are saved as JSON.
# Restarting Flask clears this index; the uploaded files remain on disk.
ANNOTATIONS = {}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def load_annotation(image_id):
    path = EXPORT_DIR / f"{image_id}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return None

def save_annotation(data):
    (EXPORT_DIR / f"{data['id']}.json").write_text(
        json.dumps(data, indent=2), encoding="utf-8"
    )
    ANNOTATIONS[data["id"]] = data

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    items = []
    for path in sorted(UPLOAD_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if path.is_file() and path.suffix.lower().lstrip(".") in ALLOWED_EXTENSIONS:
            image_id = path.stem
            data = load_annotation(image_id)
            items.append({
                "id": image_id,
                "filename": data.get("filename", path.name) if data else path.name,
                "annotated": bool(data),
                "count": len(data.get("objects", [])) if data else 0
            })
    return render_template("dashboard.html", items=items)

@app.route("/upload", methods=["POST"])
def upload():
    uploaded = request.files.get("image")
    if not uploaded or not uploaded.filename:
        flash("Choose an image to upload.", "error")
        return redirect(url_for("index"))
    if not allowed_file(uploaded.filename):
        flash("Unsupported file type. Use PNG, JPG, JPEG, WEBP, or BMP.", "error")
        return redirect(url_for("index"))

    image_id = uuid.uuid4().hex[:12]
    ext = Path(secure_filename(uploaded.filename)).suffix.lower() or ".jpg"
    filename = f"{image_id}{ext}"
    image_path = UPLOAD_DIR / filename
    uploaded.save(image_path)

    try:
        width, height = image_dimensions(image_path)
        objects = detector.detect(image_path)
        description = captioner.caption(image_path)
        data = {
            "id": image_id,
            "filename": secure_filename(uploaded.filename),
            "stored_filename": filename,
            "width": width,
            "height": height,
            "description": description,
            "objects": objects
        }
        data["annotated_filename"] = f"{image_id}.jpg"
        annotate_image(image_path, objects, ANNOTATED_DIR / data["annotated_filename"])
        save_annotation(data)
        return redirect(url_for("editor", image_id=image_id))
    except Exception as exc:
        app.logger.exception("Annotation failed")
        flash(f"Could not process image: {exc}", "error")
        return redirect(url_for("index"))

@app.route("/editor/<image_id>")
def editor(image_id):
    data = load_annotation(image_id)
    if not data:
        flash("Annotation not found. Upload the image again.", "error")
        return redirect(url_for("dashboard"))
    return render_template("editor.html", data=data)

@app.route("/api/annotation/<image_id>", methods=["GET", "POST"])
def annotation_api(image_id):
    data = load_annotation(image_id)
    if not data:
        return jsonify({"error": "Annotation not found"}), 404
    if request.method == "GET":
        return jsonify(data)

    payload = request.get_json(silent=True) or {}
    objects = payload.get("objects")
    description = payload.get("description", data.get("description", ""))
    if not isinstance(objects, list):
        return jsonify({"error": "objects must be a list"}), 400

    cleaned = []
    for obj in objects:
        try:
            x1, y1, x2, y2 = [float(obj[k]) for k in ("x1", "y1", "x2", "y2")]
            x1, x2 = sorted((max(0, min(data["width"], x1)), max(0, min(data["width"], x2))))
            y1, y2 = sorted((max(0, min(data["height"], y1)), max(0, min(data["height"], y2))))
            if x2 <= x1 or y2 <= y1:
                continue
            cleaned.append({
                "label": str(obj.get("label", "object"))[:80],
                "confidence": float(obj.get("confidence", 1.0)),
                "x1": x1, "y1": y1, "x2": x2, "y2": y2
            })
        except (KeyError, TypeError, ValueError):
            continue

    data["objects"] = cleaned
    data["description"] = str(description)[:2000]
    annotate_image(UPLOAD_DIR / data["stored_filename"], cleaned,
                   ANNOTATED_DIR / data["annotated_filename"])
    save_annotation(data)
    return jsonify({"ok": True, "objects": cleaned})

@app.route("/image/<folder>/<filename>")
def image_file(folder, filename):
    if folder not in {"uploads", "annotated"}:
        return "Not found", 404
    directory = UPLOAD_DIR if folder == "uploads" else ANNOTATED_DIR
    return send_from_directory(directory, filename)

@app.route("/export/<image_id>/<format_name>")
def export_file(image_id, format_name):
    data = load_annotation(image_id)
    if not data:
        flash("Annotation not found.", "error")
        return redirect(url_for("dashboard"))
    if format_name == "json":
        path = EXPORT_DIR / f"{image_id}.json"
    elif format_name == "yolo":
        path = export_yolo(data, EXPORT_DIR)
    elif format_name == "coco":
        path = export_coco(data, EXPORT_DIR)
    else:
        return "Unsupported export format", 400
    return send_from_directory(path.parent, path.name, as_attachment=True)

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=True)
