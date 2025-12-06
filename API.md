# REST API Documentation

Base URL: `http://localhost:5000`

---

## Endpoints

### 1. GET `/`

Serves the web application homepage.

**Response:** 200 HTML  
**Content-Type:** `text/html`  
**Description:** Interactive web UI for video upload and processing

---

### 2. POST `/upload`

Upload a video file for processing.

#### Request

**Content-Type:** `multipart/form-data`

```bash
curl -X POST http://localhost:5000/upload \
  -F "file=@video.mp4"
```

#### Response

**Status:** 200 OK

```json
{
  "message": "File uploaded and processing started",
  "filename": "video.mp4",
  "status": "processing"
}
```

#### Parameters

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | File | Yes | Video file (MP4, AVI, MOV) |

#### Errors

| Status | Error | Description |
|--------|-------|-------------|
| 400 | No file selected | Upload missing `file` field |
| 400 | Invalid file format | File not recognized as video |
| 500 | Server error | Background thread failed to start |

---

### 3. GET `/progress`

Poll for processing progress.

#### Request

```bash
curl http://localhost:5000/progress
```

#### Response

**Status:** 200 OK

```json
{
  "status": "processing",
  "progress": 45,
  "current_stage": "Detection",
  "total_frames": 1200,
  "processed_frames": 540,
  "message": "Processing frame 540/1200"
}
```

When complete:

```json
{
  "status": "completed",
  "progress": 100,
  "current_stage": "Visualization",
  "total_frames": 1200,
  "processed_frames": 1200,
  "message": "Processing complete. Output: static/outputs/out.mp4",
  "output_video": "static/outputs/out.mp4",
  "csv_raw": "static/outputs/test.csv",
  "csv_interpolated": "static/outputs/test_interpolated.csv"
}
```

On error:

```json
{
  "status": "error",
  "progress": 0,
  "error": "Out of memory during detection"
}
```

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | "processing", "completed", or "error" |
| `progress` | int | 0-100 percentage complete |
| `current_stage` | string | "Detection", "Interpolation", or "Visualization" |
| `total_frames` | int | Total frames in video |
| `processed_frames` | int | Frames processed so far |
| `message` | string | Human-readable status message |
| `output_video` | string | Path to output video (when complete) |
| `csv_raw` | string | Path to raw detections CSV |
| `csv_interpolated` | string | Path to interpolated CSV |
| `error` | string | Error description (if failed) |

---

### 4. GET `/static/<path:path>`

Serve static files (videos, CSVs, logs).

#### Request

```bash
curl http://localhost:5000/static/outputs/out.mp4
```

#### Response

**Status:** 200 OK  
**Content-Type:** Auto-detected (video/mp4, text/csv, text/plain)

#### Paths

```
/static/uploads/        → Uploaded video files
/static/outputs/        → Processed videos & results
/static/outputs/test.csv            → Raw detections
/static/outputs/test_interpolated.csv → Interpolated detections
/static/outputs/out.mp4             → Annotated output video
/static/outputs/pipeline.log        → Processing debug log
```

---

## Data Formats

### CSV Schema (test.csv)

```csv
frame_nmr,car_id,car_bbox,license_plate_bbox,license_number,license_number_score
0,1,"[100, 150, 200, 300]","[110, 160, 190, 290]","",0.0
1,1,"[105, 155, 205, 305]","[115, 165, 195, 295]","",0.0
2,1,"[110, 160, 210, 310]","[120, 170, 200, 300]","AB21XYZ",0.87
3,2,"[400, 200, 500, 400]","[420, 210, 480, 390]","",0.0
```

#### Columns

| Column | Type | Description |
|--------|------|-------------|
| `frame_nmr` | int | Frame index (0-based) |
| `car_id` | int | Tracked vehicle ID (assigned by SORT) |
| `car_bbox` | string | Vehicle bounding box `[x1, y1, x2, y2]` |
| `license_plate_bbox` | string | Plate region bounding box |
| `license_number` | string | Recognized license plate text |
| `license_number_score` | float | OCR confidence (0.0-1.0) |

#### Bounding Box Format

String representation of list: `[x1, y1, x2, y2]`
- `x1, y1`: Top-left corner (pixels)
- `x2, y2`: Bottom-right corner (pixels)
- Coordinates are absolute in original frame resolution

**Parsing example:**

```python
import ast
bbox_str = "[100, 150, 200, 300]"
bbox = ast.literal_eval(bbox_str)  # [100, 150, 200, 300]
```

### Pipeline Log (pipeline.log)

```
[2025-12-06 15:45:00] run_detection: Starting...
[2025-12-06 15:45:05] run_detection: Detected 28 vehicle frames
[2025-12-06 15:45:10] run_detection: Detected 24 plate frames
[2025-12-06 15:45:15] run_detection: SORT tracking complete
[2025-12-06 15:45:20] interpolate: Interpolating 4 unique vehicles...
[2025-12-06 15:45:25] visualize: Drawing 1200 frames...
[2025-12-06 15:45:30] visualize: Output saved to static/outputs/out.mp4
```

---

## Authentication

**Currently:** None (localhost only)

For production, implement:
```python
from flask_httpauth import HTTPBasicAuth
auth = HTTPBasicAuth()

@app.route('/upload', methods=['POST'])
@auth.login_required
def upload():
    ...
```

---

## Rate Limiting

**Currently:** No limits

For production:
```python
from flask_limiter import Limiter
limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/upload', methods=['POST'])
@limiter.limit("5 per minute")
def upload():
    ...
```

---

## CORS (Cross-Origin Requests)

**Currently:** Disabled (same-origin only)

To enable for external clients:
```python
from flask_cors import CORS
CORS(app)
```

---

## Examples

### Complete Upload & Download Workflow

#### 1. Upload video

```bash
curl -X POST http://localhost:5000/upload \
  -F "file=@traffic_video.mp4" \
  -o response.json
```

#### 2. Poll for progress (every 1 second)

```bash
for i in {1..120}; do
  curl http://localhost:5000/progress
  sleep 1
done
```

#### 3. Download results when complete

```bash
# Output video
curl http://localhost:5000/static/outputs/out.mp4 \
  -o result_video.mp4

# Raw detections
curl http://localhost:5000/static/outputs/test.csv \
  -o detections.csv

# Processing log
curl http://localhost:5000/static/outputs/pipeline.log \
  -o processing.log
```

### Processing Multiple Videos (Sequential)

```bash
#!/bin/bash

for video in videos/*.mp4; do
  echo "Processing $video..."
  curl -X POST http://localhost:5000/upload -F "file=@$video"
  
  # Wait for completion
  while true; do
    status=$(curl -s http://localhost:5000/progress | grep -o '"status":"[^"]*"')
    if [[ $status == *"completed"* ]]; then
      break
    fi
    sleep 2
  done
  
  # Download results
  curl http://localhost:5000/static/outputs/out.mp4 -o "results/$(basename $video)"
done
```

### Parse CSV Results in Python

```python
import pandas as pd
import ast

# Load results
df = pd.read_csv('test.csv')

# Parse bounding boxes
df['car_bbox'] = df['car_bbox'].apply(lambda x: ast.literal_eval(x))
df['license_plate_bbox'] = df['license_plate_bbox'].apply(lambda x: ast.literal_eval(x))

# Filter by confidence
high_confidence = df[df['license_number_score'] > 0.8]

# Group by vehicle
by_vehicle = df.groupby('car_id').agg({
    'license_number': 'first',
    'license_number_score': 'max',
    'frame_nmr': 'count'
})

print(by_vehicle)
```

---

## Error Handling

### Common Errors

#### 400 Bad Request

```json
{"error": "No file part in request"}
```

**Cause:** POST data missing `file` field  
**Solution:** Ensure `curl -F "file=@video.mp4"`

#### 413 Payload Too Large

```json
{"error": "File too large"}
```

**Cause:** Video exceeds server limit (~500 MB default)  
**Solution:** Process smaller video or configure `MAX_CONTENT_LENGTH`

#### 500 Internal Server Error

```json
{"error": "Background thread exception"}
```

**Cause:** Processing pipeline failed  
**Solution:** Check `pipeline.log` in `/static/outputs/`

#### Timeout

**Issue:** `/progress` returns 408 after ~30s  
**Cause:** Processing exceeded timeout threshold  
**Solution:** Increase timeout or use longer polling interval

---

## Testing

### Using Postman

1. **Create upload request:**
   - Method: POST
   - URL: `http://localhost:5000/upload`
   - Body: form-data, key: `file`, type: File, select video

2. **Create progress request:**
   - Method: GET
   - URL: `http://localhost:5000/progress`
   - Set up automatic polling: Tests > Runner

3. **Download output:**
   - Method: GET
   - URL: `http://localhost:5000/static/outputs/out.mp4`
   - Save response to file

### Using Python Requests

```python
import requests
import time

# Upload
with open('video.mp4', 'rb') as f:
    files = {'file': f}
    r = requests.post('http://localhost:5000/upload', files=files)
    print(r.json())

# Poll progress
while True:
    r = requests.get('http://localhost:5000/progress')
    data = r.json()
    print(f"Progress: {data['progress']}%")
    
    if data['status'] == 'completed':
        print(f"Output: {data['output_video']}")
        break
    
    time.sleep(2)
```

---

## Constraints & Limits

| Constraint | Value | Notes |
|-----------|-------|-------|
| Max file size | 500 MB | Configure in app.py |
| Max processing time | ~30 min | For 10 min video on CPU |
| Concurrent uploads | 1 | Single background thread |
| Supported formats | MP4, AVI, MOV | OpenCV codec-dependent |
| Output video codec | H.264 | MP4 container |
| CSV max rows | 100,000+ | Limited by memory |

---

## Version History

- **v2.0.0** (Dec 6, 2025) — Web API, real-time progress
- **v1.0.0** — CLI-only version
