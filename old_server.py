# import cv2
# from flask import Flask, Response, request, jsonify
# from flask_cors import CORS
# import time
# import threading
# app = Flask(__name__)
# CORS(app)
# HOST_IP = '0.0.0.0'
# PORT = 8080
# last_frame = None
# lock = threading.Lock()
#
# camera = cv2.VideoCapture(0)
#
# camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
# camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
# camera.set(cv2.CAP_PROP_FPS, 30)
#
# if not camera.isOpened():
#     print("Error: Could not open camera.")
#
# current_state = {
#     'up': False,
#     'down': False,
#     'left': False,
#     'right': False,
#     'command': 'stop'
# }
#
#
# def generate_frames():
#     while True:
#         # Read the camera frame
#         success, frame = camera.read()
#         if not success:
#             break
#
#         (flag, encodedImage) = cv2.imencode(".jpg", frame)
#
#         if not flag:
#             continue
#
#         yield (b'--frame\r\n'
#                b'Content-Type: image/jpeg\r\n\r\n' +
#                bytearray(encodedImage) + b'\r\n')
#
#
# @app.route('/video_feed')
# def video_feed():
#     return Response(
#         generate_frames(),
#         mimetype='multipart/x-mixed-replace; boundary=frame'
#     )
#
#
# # --- Motors ---
# pwm = PCA9685(0x40, debug=False)
# pwm.setPWMFreq(50)
#
# def motors(left, right):
#     pwm.setDutycycle(0, int(abs(left) * 100))
#     pwm.setLevel(1, 0 if left >= 0 else 1)
#     pwm.setLevel(2, 1 if left >= 0 else 0)
#     pwm.setDutycycle(5, int(abs(right) * 100))
#     pwm.setLevel(3, 0 if right >= 0 else 1)
#     pwm.setLevel(4, 1 if right >= 0 else 0)
#
# def motors_stop():
#     pwm.setDutycycle(0, 0)
#     pwm.setDutycycle(5, 0)
#
# def drive(left, right):
#     motors(left, right)
#     time.sleep(DURATION)
#     motors_stop()
#
# @app.route('/video_feed')
# def video_feed():
#     return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
#
# # --- Routes ---
# @app.post('/move/forward')
# def move_forward():
#     threading.Thread(target=drive, args=(SPEED, SPEED), daemon=True).start()
#     return jsonify({'command': 'forward'})
#
# @app.post('/move/left')
# def move_left():
#     threading.Thread(target=drive, args=(-SPEED, SPEED), daemon=True).start()
#     return jsonify({'command': 'left'})
#
# @app.post('/move/right')
# def move_right():
#     threading.Thread(target=drive, args=(SPEED, -SPEED), daemon=True).start()
#     return jsonify({'command': 'right'})
#
# @app.post('/move/stop')
# def move_stop():
#     motors_stop()
#     return jsonify({'command': 'stop'})
#
# if __name__ == '__main__':
#     print(f"Streaming server running on http://{HOST_IP}:{PORT}")
#     try:
#         app.run(host=HOST_IP, port=PORT, threaded=True)
#     finally:
#         # Release the camera resource when the server is stopped
#         camera.release()


