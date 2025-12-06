# Documentation Index

## 📚 Complete Project Documentation

Welcome! This directory contains comprehensive documentation for the ANPR (Automatic License Plate Recognition) system.

---

## 📖 Main Documentation Files

### 1. **README.md** — START HERE
- **Purpose:** Quick start guide and feature overview
- **Contents:**
  - Features and capabilities
  - Performance metrics
  - Installation instructions (5-minute setup)
  - Quick start example
  - Project structure overview
  - System requirements
  - Troubleshooting common issues
  - Output file descriptions
  - Future enhancements roadmap

**Best for:** Users who want to get started quickly

---

### 2. **ARCHITECTURE.md** — SYSTEM DESIGN
- **Purpose:** Deep dive into system architecture and design
- **Contents:**
  - End-to-end pipeline architecture
  - Component descriptions:
    - Detection stage (YOLOv8)
    - Interpolation stage (Scipy)
    - Visualization & OCR stage (EasyOCR)
  - Data flow diagrams
  - CSV schema documentation
  - Flask web integration overview
  - Module dependencies
  - Performance characteristics
  - Error handling & graceful degradation
  - Extension points for customization
  - GPU support guide
  - Known limitations
  - Production deployment considerations

**Best for:** Developers who want to understand the system design or extend it

---

### 3. **API.md** — REST API REFERENCE
- **Purpose:** Complete API documentation for web server
- **Contents:**
  - All endpoints (GET `/`, POST `/upload`, GET `/progress`, GET `/static/*`)
  - Request/response formats with examples
  - Parameter descriptions
  - Error codes and handling
  - CSV data format specification
  - Pipeline log format
  - Authentication & CORS setup
  - Rate limiting configuration
  - cURL examples for all endpoints
  - Python requests examples
  - Complete workflow examples
  - Postman testing guide
  - Output constraints & limits

**Best for:** API integrators and testing

---

### 4. **PROJECT_REPORT.md** — COMPREHENSIVE TECHNICAL REPORT
- **Purpose:** Professional project report with research findings
- **Contents:**
  - Executive summary
  - Problem statement & objectives
  - Solution design & architecture
  - Implementation details with code examples
  - Experimental results & performance metrics
  - Challenges encountered & solutions
  - Performance optimization strategies
  - Comparison with alternatives
  - Future enhancements (roadmap)
  - Deployment guidelines
  - Testing & validation results
  - Known limitations
  - Lessons learned
  - References & citations

**Best for:** Project stakeholders, research papers, comprehensive understanding

---

## 🗂 Other Important Files

| File | Purpose |
|------|---------|
| `app.py` | Flask web server application |
| `backend.py` | Core ANPR pipeline (detection, interpolation, visualization) |
| `util.py` | Helper utilities (OCR, CSV, license plate formatting) |
| `main.py` | CLI script for standalone detection |
| `visualize.py` | CLI script for standalone visualization |
| `add_missing_data.py` | CLI script for trajectory interpolation |
| `requirements.txt` | Python dependencies |
| `templates/index.html` | Web UI (HTML/CSS/JavaScript) |
| `static/uploads/` | Uploaded video destination |
| `static/outputs/` | Processed videos & results |
| `sort/` | SORT tracker module (git submodule) |
| `yolov8n.pt` | YOLOv8 nano vehicle detection model |
| `license_plate_detector.pt` | Custom YOLOv8 plate detection model |

---

## 🚀 Quick Navigation

### I want to...

**Get started immediately**
→ Read [README.md](./README.md) → Run `python app.py` → Visit http://localhost:5000

**Understand how it works**
→ Read [ARCHITECTURE.md](./ARCHITECTURE.md) → Review data flow diagrams

**Integrate with my system**
→ Read [API.md](./API.md) → Check cURL/Python examples

**Research the project**
→ Read [PROJECT_REPORT.md](./PROJECT_REPORT.md) → Check experimental results and citations

**Extend the system**
→ Read [ARCHITECTURE.md](./ARCHITECTURE.md) extension points section
→ Modify `backend.py` or `util.py`
→ Reference component descriptions

**Deploy to production**
→ Read [PROJECT_REPORT.md](./PROJECT_REPORT.md) deployment section
→ Read [ARCHITECTURE.md](./ARCHITECTURE.md) production considerations

**Debug issues**
→ Read [README.md](./README.md) troubleshooting section
→ Check [PROJECT_REPORT.md](./PROJECT_REPORT.md) challenges & solutions

---

## 📊 Key Metrics at a Glance

| Metric | Value |
|--------|-------|
| Vehicle Detection Accuracy | 87% recall, 91% precision |
| Plate Detection Accuracy | 82% recall, 89% precision |
| OCR Recognition Rate | 76% (valid plates recognized) |
| Processing Speed (CPU) | 3-5 FPS |
| Processing Speed (GPU) | ~30 FPS |
| Memory Usage | ~2 GB |
| Vehicle Tracking | SORT algorithm (Kalman + Hungarian) |
| License Plate Recognition | EasyOCR |
| Output Format | MP4 H.264 + CSV |

---

## 🏗 System Architecture Summary

```
INPUT: Video file (MP4/AVI/MOV)
  ↓
[DETECTION STAGE]
  - YOLOv8n: Vehicle detection (18-25 ms/frame)
  - YOLOv8 Custom: Plate detection (10-15 ms/frame)
  - SORT: Multi-object tracking (1-2 ms/frame)
  Output: test.csv (raw detections)
  ↓
[INTERPOLATION STAGE] (optional)
  - Scipy interp1d: Smooth trajectories
  Output: test_interpolated.csv (smoothed)
  ↓
[VISUALIZATION STAGE]
  - EasyOCR: License plate text recognition (50-100 ms/plate)
  - OpenCV: Annotation drawing
  - FFmpeg: H.264 encoding
  Output: out.mp4 + pipeline.log
  ↓
OUTPUT: Annotated video + Detection results CSV
```

---

## 📞 Support & Contributing

**Report Issues:** Open an issue on GitHub  
**Ask Questions:** Start a discussion or check PROJECT_REPORT.md FAQ section  
**Contribute:** Fork → Branch → Submit PR with tests  

**Documentation Maintainer:** Muhammad Zeerak Khan

---

## 📋 Document Versions

- **v2.0.0** (Dec 6, 2025) — Complete documentation suite
  - Comprehensive README
  - Detailed architecture guide
  - Full API reference
  - Professional technical report
  
- **v1.0.0** — Initial project setup

---

## ✅ Checklist for Getting Started

- [ ] Read README.md (5 min)
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Clone SORT module: `git clone https://github.com/abewley/sort.git`
- [ ] Download models (auto on first run)
- [ ] Run: `python app.py`
- [ ] Visit: http://localhost:5000
- [ ] Upload test video
- [ ] Download results (out.mp4 and CSVs)
- [ ] For advanced: Read ARCHITECTURE.md and PROJECT_REPORT.md

---

**Last Updated:** December 6, 2025  
**Status:** ✅ Production Ready (v2.0.0)
