# System Architecture

## Overview

The ANPR system follows a **three-stage pipeline** architecture with optional temporal smoothing:

```
Video Input
    ↓
┌─────────────────────────────────────────┐
│ Stage 1: Detection & Tracking           │
│ - YOLOv8n vehicle detection             │
│ - YOLOv8 custom license plate detection │
│ - SORT multi-object tracker             │
│ Output: test.csv                        │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ Stage 2: Interpolation (Optional)       │
│ - Scipy interp1d for smooth trajectories│
│ - Fills gaps between detections         │
│ Output: test_interpolated.csv           │
└─────────────────────────────────────────┘
    ↓
┌─────────────────────────────────────────┐
│ Stage 3: Visualization & Annotation     │
│ - OpenCV bounding box drawing           │
│ - EasyOCR license plate recognition     │
│ - Video encoding (H.264)                │
│ Output: out.mp4, pipeline.log           │
└─────────────────────────────────────────┘
    ↓
Output Video + Results CSV
```

---

## Component Architecture

### 1. Detection Stage (`backend.run_detection()`)

**Input:** Video file (MP4, AVI, MOV)

**Process:**
1. Open video stream with OpenCV
2. For each frame:
   - Resize to YOLOv8 input (640x640)
   - Vehicle detection (YOLOv8n)
   - License plate detection (custom YOLOv8)
   - SORT tracker updates with detections

**Output:** `test.csv` with columns:
- `frame_nmr`: Frame index
- `car_id`: Tracked vehicle identifier
- `car_bbox`: Vehicle bounding box [x1, y1, x2, y2]
- `license_plate_bbox`: Plate region [x1, y1, x2, y2]
- `license_number`: (empty at this stage)
- `license_number_score`: (empty at this stage)

**Key Models:**
- **YOLOv8n**: 6.3 MB, ~18-25 ms/frame
- **Custom YOLOv8**: 27 MB, ~10-15 ms/frame

### 2. Interpolation Stage (`backend.interpolate()`)

**Purpose:** Smooth trajectories for aesthetics and reliability

**Algorithm:**
- Extracts unique vehicle IDs from raw detections
- For each vehicle, groups bounding boxes by frame
- Uses `scipy.interpolate.interp1d` with **linear interpolation**
- Fills missing frames between detections

**Output:** `test_interpolated.csv` — same schema as raw, but densified

**When to skip:** Use raw detections directly for real-time analysis

### 3. Visualization & OCR Stage (`backend.visualize()`)

**Input:** `test_interpolated.csv` (or `test.csv`)

**Process:**
1. Open video stream again
2. For each frame:
   - Parse bounding boxes from CSV
   - Crop license plate regions
   - Run EasyOCR on plate image
   - Extract recognized text & confidence
   - Draw annotations:
     - 🟢 Green vehicle boxes
     - 🔴 Red plate boxes
     - ⚪ Text overlays
3. Write annotated frames to output video

**Output:** `out.mp4` (H.264, ~1-5 MB per minute)

**OCR Details:**
- **Model:** EasyOCR (English)
- **Confidence:** 50-95% (varies by plate quality)
- **Processing:** ~50-100 ms per plate
- **Format check:** Validates UK 7-character format

---

## Data Flow

### CSV Schema

```
frame_nmr | car_id | car_bbox               | license_plate_bbox    | license_number | license_number_score
--------- | ------ | ---------------------- | --------------------- | -------------- | --------------------
0         | 1      | [100,150,200,300]      | [120,160,180,190]     | ""             | ""
1         | 1      | [105,155,205,305]      | [125,165,185,195]     | ""             | ""
2         | 2      | [400,200,500,400]      | [420,210,480,390]     | "AB21XYZ"      | 0.87
```

### Detection Coordinates

All bounding boxes use **YOLO format**: `[x1, y1, x2, y2]`
- `x1, y1`: Top-left corner (pixels)
- `x2, y2`: Bottom-right corner (pixels)
- Coordinates are absolute pixel positions in original frame

---

## Flask Web Integration

### Request-Response Cycle

```
User uploads video (HTTP POST /upload)
    ↓
Flask saves file → static/uploads/
    ↓
Backend thread spawned (run_pipeline)
    ↓
Progress updates posted to /progress endpoint
    ↓
Frontend polls /progress (1s intervals)
    ↓
When complete, video available in /static/outputs/
    ↓
Browser loads playback
```

### Shared State

Python `dict` managed by Flask with keys:
- `status`: "processing" or "completed"
- `progress`: 0-100 (percentage)
- `current_stage`: "Detection" | "Interpolation" | "Visualization"
- `total_frames`: Number of frames in video
- `processed_frames`: Frames completed so far
- `error`: Error message if failed

---

## Module Dependencies

### Core Libraries

| Module | Version | Purpose |
|--------|---------|---------|
| `ultralytics` | 8.0.114 | YOLOv8 models |
| `torch` | 2.0.1+ | Deep learning backend |
| `cv2` (OpenCV) | 4.5+ | Video I/O & image processing |
| `easyocr` | 1.7.2+ | License plate OCR |
| `filterpy` | 1.4.5+ | Kalman filtering (SORT) |
| `scipy` | 1.9+ | Interpolation |
| `pandas` | 1.3+ | CSV handling |
| `flask` | 2.0+ | Web server |
| `numpy` | 1.20+ | Array operations |

### Import Resolution

```python
# Stage 1: Detection
from ultralytics import YOLO
from sort import Sort
import cv2
import pandas as pd

# Stage 2: Interpolation
from scipy.interpolate import interp1d

# Stage 3: Visualization
import easyocr
import torch

# Web
from flask import Flask, request, jsonify
```

---

## Performance Characteristics

### Inference Times (CPU, single core)

| Component | Time/Frame |
|-----------|-----------|
| YOLOv8n vehicle detection | 18-25 ms |
| YOLOv8 plate detection | 10-15 ms |
| SORT tracker | 1-2 ms |
| EasyOCR per plate | 50-100 ms |
| OpenCV annotation | 2-5 ms |
| **Total per frame** | ~80-150 ms |

### Throughput

- **CPU (no GPU):** 3-5 FPS
- **GPU (NVIDIA):** ~30 FPS
- **Video encoding overhead:** ~10-20% additional time

### Memory Usage

| Stage | RAM |
|-------|-----|
| Models loaded | ~1.5 GB |
| Video buffers (10 frames) | ~200 MB |
| Tracking state | ~50 MB |
| **Total** | ~2 GB minimum |

---

## Error Handling

### Graceful Degradation

1. **Empty CSV** (no detections):
   - Catches `pd.errors.EmptyDataError`
   - Falls back to blank frame annotation
   - Returns original video copy

2. **Malformed bounding boxes**:
   - Try `ast.literal_eval()` on string representation
   - Falls back to string `.split(',')`
   - Skips frame if still invalid

3. **OCR failures**:
   - EasyOCR returns empty string on low confidence
   - License plate still drawn; text left blank
   - Logging to `pipeline.log` for debugging

4. **Incomplete video**:
   - Logs warning
   - Processes available frames
   - Returns partial result

---

## Extension Points

### Adding New Models

1. **Replace vehicle detector:**
   ```python
   # In backend.py run_detection()
   model_vehicle = YOLO('custom_vehicle_model.pt')
   ```

2. **Replace OCR engine:**
   ```python
   # In util.py read_license_plate()
   reader = some_other_ocr_library()
   ```

### GPU Support

Enable CUDA in models:
```python
model_vehicle = YOLO('yolov8n.pt')
model_vehicle.to('cuda')  # or model.cuda() for PyTorch
```

### Custom License Plate Formats

Modify validation in `util.license_complies_format()`:
```python
def license_complies_format(text):
    # Add regex for your format
    pattern = r'^[A-Z0-9]{6,8}$'  # Example: 6-8 alphanumeric
    return bool(re.match(pattern, text))
```

---

## Known Limitations

1. **Single video file only** — No streaming or batch processing
2. **CPU-intensive** — OCR is the bottleneck (~50-100 ms/plate)
3. **Fixed input size** — Resizes all frames to 640x640 for YOLO
4. **UK format validation** — Hardcoded for GB number plates
5. **No persistence** — Results lost on server restart
6. **Linear interpolation only** — Doesn't model acceleration

---

## Deployment Considerations

### Production Setup

- Use WSGI server (gunicorn, uWSGI) instead of Flask dev server
- Run worker threads pool for concurrent uploads
- Store results in persistent database
- Implement queue system (Celery, RQ) for background jobs
- Add authentication and rate limiting

### Optimization

- Pre-load models on startup
- Implement model caching
- Use batch inference for multiple vehicles
- Consider model quantization (INT8)
- Implement GPU memory pooling
