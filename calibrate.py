import cv2
from yolo_detector import detect_objects

KNOWN_DISTANCE = 1.0  # meters
REAL_HEIGHT = 1.7

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    detections = detect_objects(frame)

    for d in detections:
        if d["name"] == "person":
            pixel_height = d["ymax"] - d["ymin"]
            focal_length = (pixel_height * KNOWN_DISTANCE) / REAL_HEIGHT
            print("CALIBRATED FOCAL LENGTH:", int(focal_length))

            cv2.rectangle(frame,
                          (d["xmin"], d["ymin"]),
                          (d["xmax"], d["ymax"]),
                          (0,255,0), 2)

    cv2.imshow("Calibration", frame)
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
