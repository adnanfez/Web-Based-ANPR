import os
import csv
import cv2
import ast
import torch
import numpy as np
import pandas as pd
from scipy.interpolate import interp1d
from ultralytics import YOLO
from sort.sort import *
from util import get_car, read_license_plate, write_csv


class LicensePlateBackend:
    def __init__(self, video_path, output_dir="static/outputs"):
        self.video_path = video_path
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

        torch.serialization.add_safe_globals(['ultralytics.nn.tasks.DetectionModel'])

        self.coco_model = YOLO('yolov8n.pt')
        self.plate_model = YOLO('license_plate_detector.pt')
        self.tracker = Sort()
        self.results = {}
        self.vehicles = [2, 3, 5, 7]

    def run_detection(self):
        cap = cv2.VideoCapture(self.video_path)
        frame_nmr = -1
        ret = True

        while ret:
            frame_nmr += 1
            ret, frame = cap.read()
            if not ret:
                break

            self.results[frame_nmr] = {}
            detections = self.coco_model(frame)[0]
            detections_ = []

            for det in detections.boxes.data.tolist():
                x1, y1, x2, y2, score, cls = det
                if int(cls) in self.vehicles:
                    detections_.append([x1, y1, x2, y2, score])

            track_ids = self.tracker.update(np.asarray(detections_))
            plates = self.plate_model(frame)[0]

            for lp in plates.boxes.data.tolist():
                x1, y1, x2, y2, score, class_id = lp
                xcar1, ycar1, xcar2, ycar2, car_id = get_car(lp, track_ids)
                if car_id == -1:
                    continue

                lp_crop = frame[int(y1):int(y2), int(x1):int(x2)]
                if lp_crop.size == 0:
                    continue

                gray = cv2.cvtColor(lp_crop, cv2.COLOR_BGR2GRAY)
                _, thresh = cv2.threshold(gray, 64, 255, cv2.THRESH_BINARY_INV)
                text, text_score = read_license_plate(thresh)

                if text:
                    self.results[frame_nmr][car_id] = {
                        'car': {'bbox': [xcar1, ycar1, xcar2, ycar2]},
                        'license_plate': {
                            'bbox': [x1, y1, x2, y2],
                            'text': text,
                            'bbox_score': score,
                            'text_score': text_score
                        }
                    }

        cap.release()
        csv_path = os.path.join(self.output_dir, 'test.csv')
        write_csv(self.results, csv_path)
        return csv_path

    def interpolate(self):
        input_csv = os.path.join(self.output_dir, 'test.csv')
        with open(input_csv, 'r') as file:
            reader = csv.DictReader(file)
            data = list(reader)

        frame_numbers = np.array([int(r['frame_nmr']) for r in data])
        car_ids = np.array([int(float(r['car_id'])) for r in data])
        car_boxes = np.array([list(map(float, r['car_bbox'][1:-1].split())) for r in data])
        lp_boxes = np.array([list(map(float, r['license_plate_bbox'][1:-1].split())) for r in data])

        interpolated = []

        for cid in np.unique(car_ids):
            mask = car_ids == cid
            frames = frame_numbers[mask]
            car_b = car_boxes[mask]
            lp_b = lp_boxes[mask]

            car_interp = []
            lp_interp = []

            for i in range(len(frames)):
                frame = frames[i]
                cb = car_b[i]
                pb = lp_b[i]

                if i > 0:
                    prev_f = frames[i - 1]
                    prev_cb = car_interp[-1]
                    prev_pb = lp_interp[-1]

                    if frame - prev_f > 1:
                        gap = frame - prev_f
                        x = np.array([prev_f, frame])
                        x_new = np.linspace(prev_f, frame, num=gap, endpoint=False)
                        f1 = interp1d(x, np.vstack((prev_cb, cb)), axis=0)
                        f2 = interp1d(x, np.vstack((prev_pb, pb)), axis=0)
                        car_interp.extend(f1(x_new)[1:])
                        lp_interp.extend(f2(x_new)[1:])

                car_interp.append(cb)
                lp_interp.append(pb)

            for i in range(len(car_interp)):
                frame = frames[0] + i
                row = {
                    'frame_nmr': frame,
                    'car_id': cid,
                    'car_bbox': ' '.join(map(str, car_interp[i])),
                    'license_plate_bbox': ' '.join(map(str, lp_interp[i])),
                    'license_plate_bbox_score': '0',
                    'license_number': '0',
                    'license_number_score': '0'
                }
                interpolated.append(row)

        df = pd.DataFrame(interpolated)
        out_csv = os.path.join(self.output_dir, 'test_interpolated.csv')
        df.to_csv(out_csv, index=False)
        return out_csv

    def visualize(self):
        csv_path = os.path.join(self.output_dir, 'test_interpolated.csv')
        results = pd.read_csv(csv_path)

        original_csv = os.path.join(self.output_dir, 'test.csv')
        original_results = pd.read_csv(original_csv)

        best_plates = {}
        for car_id in original_results['car_id'].unique():
            car_data = original_results[original_results['car_id'] == car_id]
            best_match = car_data.loc[car_data['license_number_score'].idxmax()]
            if best_match['license_number'] != '0':
                best_plates[car_id] = best_match['license_number']

        cap = cv2.VideoCapture(self.video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        out_path = os.path.join(self.output_dir, 'out.mp4')
        out = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'avc1'), fps, (w, h))

        for frame_idx in sorted(results['frame_nmr'].unique()):
            ret, frame = cap.read()
            if not ret:
                break

            df_ = results[results['frame_nmr'] == frame_idx]

            for _, row in df_.iterrows():
                try:
                    try:
                        car_bbox = ast.literal_eval(row['car_bbox'])
                    except:
                        car_bbox = [float(x) for x in row['car_bbox'].split()]

                    car_x1, car_y1, car_x2, car_y2 = map(int, car_bbox)
                    cv2.rectangle(frame, (car_x1, car_y1), (car_x2, car_y2), (0, 255, 0), 3)

                    try:
                        lp_bbox = ast.literal_eval(row['license_plate_bbox'])
                    except:
                        lp_bbox = [float(x) for x in row['license_plate_bbox'].split()]

                    px1, py1, px2, py2 = map(int, lp_bbox)
                    cv2.rectangle(frame, (px1, py1), (px2, py2), (0, 0, 255), 3)

                    car_id = int(row['car_id'])
                    if car_id in best_plates:
                        text = best_plates[car_id]
                        cv2.putText(frame, text, (px1, py1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2)

                except Exception as e:
                    print("Error:", e)

            out.write(frame)

        cap.release()
        out.release()
        return out_path

    def run_all(self):
        print("Running detection...")
        self.run_detection()

        print("Interpolating...")
        self.interpolate()

        print("Visualizing...")
        output_video = self.visualize()

        print("Done.")
        return output_video
