import cv2
import time
import threading
import requests
from flask import Flask, Response, request, jsonify
from flask_cors import CORS
from LineDetector import LineDetector

app = Flask(__name__)
CORS(app)

HOST_IP    = '0.0.0.0'
PORT       = 8080
STREAM_URL = "http://192.168.240.150:8080/video_feed"
ROBOT_URL  = "http://192.168.240.150:8080"

line_detector = LineDetector()
last_frame = None
lock = threading.Lock()


def update_camera():
    global last_frame
    cap = cv2.VideoCapture(STREAM_URL)
    while True:
        success, frame = cap.read()
        if not success:
            print("Lost connection to camera. Reconnecting...")
            cap.release()
            time.sleep(2)
            cap = cv2.VideoCapture(STREAM_URL)
            continue
        with lock:
            last_frame = frame.copy()

threading.Thread(target=update_camera, daemon=True).start()


def send_command(cmd):
    try:
        requests.post(f"{ROBOT_URL}/move/{cmd}", timeout=1)
        print(f"Sent: {cmd}")
    except:
        print(f"Failed to send: {cmd}")


def control_loop():
    while True:
        time.sleep(0.1)

        with lock:
            if last_frame is None:
                continue
            frame = last_frame.copy()

        try:
            optimized   = line_detector.optimize_frame(frame)
            transformed = line_detector.transform(optimized)
            mask        = line_detector.threshold_img(transformed)
            morphed     = line_detector.Morphology(mask)
            clusters    = line_detector.skeletonization_img(morphed)

            if len(clusters) >= 2:
                print("2 lines detected → forward")
                send_command("forward")
            else:
                print("No lines → stop")
                send_command("stop")
        except:
            send_command("stop")

threading.Thread(target=control_loop, daemon=True).start()


def generate_frames(processed=False):
    while True:
        with lock:
            if last_frame is None:
                time.sleep(0.05)
                continue
            frame = last_frame.copy()

        if processed:
            frame = line_detector.process_frame(frame)

        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue

        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
        time.sleep(0.033)


@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/video_feed/processed')
def video_feed_processed():
    return Response(generate_frames(processed=True), mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == '__main__':
    app.run(host=HOST_IP, port=PORT, threaded=True)