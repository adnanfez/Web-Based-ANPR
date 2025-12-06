from flask import Flask, render_template, request, jsonify, send_from_directory
import os, threading, time
from backend import LicensePlateBackend

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = "static/uploads"
app.config['OUTPUT_FOLDER'] = "static/outputs"

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

processing_state = {
    "progress": 0,
    "completed": False,
    "video_path": None,
    "error": None
}

@app.route('/')
def home():
    processing_state.update({
        "progress": 0,
        "completed": False,
        "video_path": None,
        "error": None
    })
    return render_template("index.html")

@app.route('/upload', methods=['POST'])
def upload():
    if "video" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files['video']
    filename = str(int(time.time())) + "_" + file.filename
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(upload_path)

    def run_pipeline():
        try:
            backend = LicensePlateBackend(upload_path)

            steps = [
                backend.run_detection,
                backend.interpolate,
                backend.visualize
            ]

            for i, step in enumerate(steps):
                processing_state['progress'] = int((i / len(steps)) * 100)
                step()

            processing_state['progress'] = 100
            processing_state['completed'] = True
            processing_state['video_path'] = "outputs/out.mp4"

        except Exception as e:
            processing_state['error'] = str(e)

    threading.Thread(target=run_pipeline).start()

    return jsonify({"message": "Processing started"})

@app.route('/progress')
def progress():
    return jsonify(processing_state)

@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory("static", filename)

if __name__ == "__main__":
    app.run(debug=True)
