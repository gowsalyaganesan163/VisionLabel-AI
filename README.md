# VisionLabel AI — Image Annotation Web App

A Flask portfolio project that uploads images, runs YOLO object detection, displays editable bounding boxes, optionally generates a BLIP image caption, and exports annotations.

## Features
- YOLOv8 object detection with labels, boxes and confidence scores
- Canvas review tool: add boxes, rename labels, delete boxes
- Optional BLIP image captioning
- JSON, YOLO TXT and COCO JSON export
- Local file storage; no database required

## Requirements
- Python 3.10 or 3.11 recommended
- VS Code
- Internet connection for the first YOLO model download
- CPU works, but GPU is faster

## Setup (Windows PowerShell)
```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

If PowerShell blocks activation:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## Setup (macOS / Linux)
```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

## Enable BLIP captions (optional)
Captioning is off by default because it downloads a separate model and can use substantial RAM.
- Windows PowerShell: `$env:ENABLE_CAPTIONING="1"; python app.py`
- macOS/Linux: `ENABLE_CAPTIONING=1 python app.py`

The first enabled run downloads the BLIP model. If captioning is disabled, the app still detects objects and provides a message in the description field.

## Use a different YOLO weights file
Set `YOLO_MODEL` to a local weights path or supported model name before starting Flask:
- PowerShell: `$env:YOLO_MODEL="yolov8n.pt"`
- macOS/Linux: `export YOLO_MODEL=yolov8n.pt`

The default weights are pretrained on COCO classes. They do not recognize every possible custom-dataset category. For your own classes, train/fine-tune YOLO using a labeled dataset and point `YOLO_MODEL` at the resulting `.pt` file.

## Project structure
```text
AI_Image_Annotation/
├── app.py
├── requirements.txt
├── models/
│   ├── __init__.py
│   ├── detector.py
│   └── captioner.py
├── services/
│   ├── __init__.py
│   ├── annotation.py
│   └── export.py
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── dashboard.html
│   └── editor.html
├── static/
│   ├── css/style.css
│   └── js/editor.js
├── uploads/
├── annotated/
└── exports/
```

## Notes
- The annotation index is rebuilt from saved JSON files, so uploaded annotations remain available after restarting Flask.
- YOLO TXT class IDs are generated from the labels present in that image. For a multi-image training dataset, use one shared class mapping across the whole dataset.
- COCO export here is a single-image COCO JSON file. A production dataset exporter should combine all images and annotations into one dataset-level file.
- This is a local development starter, not a hardened public deployment. Add authentication, CSRF protection, rate limits, file scanning, and persistent object storage before exposing it publicly.
