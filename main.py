import cv2
import time
import threading
import winsound

from yolo_detector import detect_objects
from distance_estimator import estimate_distance
from motion_estimator import compute_speed

# ---------------- CONFIG ----------------
CONF_THRESH = 0.5

HARD_BRAKE_DIST = 1
MEDIUM_BRAKE_DIST = 1.5
SAFE_DIST = 2.0

prev_time = time.time()
last_hard_brake = 0
last_distance = None
# ---------------------------------------

def beep(freq, dur):
    threading.Thread(target=winsound.Beep, args=(freq, dur), daemon=True).start()

# -------- LOW LATENCY CAMERA --------
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    now = time.time()
    fps = 1 / max(now - prev_time, 1e-6)
    prev_time = now

    detections = detect_objects(frame)
    objects = []

    # ---------- DISTANCE ESTIMATION (YOLOv8 FIX) ----------
    for r in detections:
        boxes = r.boxes

        for box in boxes:
            conf = float(box.conf[0])
            cls = int(box.cls[0])
            name = r.names[cls]

            if conf >= CONF_THRESH:
                x1, y1, x2, y2 = map(int, box.xyxy[0])

                raw_dist = estimate_distance(
                    x1, x2,
                    y1, y2,
                    name
                )

                if last_distance is None:
                    dist = raw_dist
                else:
                    dist = 0.7 * last_distance + 0.3 * raw_dist

                last_distance = dist

                objects.append({
                    "xmin": x1,
                    "ymin": y1,
                    "xmax": x2,
                    "ymax": y2,
                    "name": name,
                    "confidence": conf,
                    "distance": max(dist, 0.2)
                })

    # ---------- DRAW ALL OBJECTS ----------
    closest = None
    min_dist = 999

    for p in objects:
        dist = p["distance"]

        if dist < min_dist:
            min_dist = dist
            closest = p

        # COLOR LOGIC
        if dist <= HARD_BRAKE_DIST:
            color = (0, 0, 255)
            status = "HARD BRAKE"
        elif dist <= MEDIUM_BRAKE_DIST:
            color = (0, 165, 255)
            status = "MEDIUM BRAKE"
        elif dist >= SAFE_DIST:
            color = (0, 255, 0)
            status = "SAFE"
        else:
            color = (0, 255, 255)
            status = "CAUTION"

        # SPEED & TTC
        speed = compute_speed(dist)
        ttc = float("inf") if abs(speed) < 0.05 else dist / abs(speed)

        cv2.rectangle(
            frame,
            (p["xmin"], p["ymin"]),
            (p["xmax"], p["ymax"]),
            color, 2
        )

        label = f"{p['name']} | {dist:.2f}m | TTC:{ttc:.2f}s | {status}"

        cv2.putText(
            frame,
            label,
            (p["xmin"], p["ymin"] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            2
        )

    # ---------- HARD BRAKE ALERT ----------
    if closest and closest["distance"] <= HARD_BRAKE_DIST:
        if now - last_hard_brake > 1.0:
            beep(2000, 250)
            last_hard_brake = now

        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (0, 0),
            (frame.shape[1], frame.shape[0]),
            (0, 0, 255),
            -1
        )
        frame = cv2.addWeighted(overlay, 0.25, frame, 0.75, 0)

    # ---------- HUD ----------
    cv2.putText(
        frame,
        "ADAS Emergency Braking System",
        (20, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 0),
        2
    )

    cv2.putText(
        frame,
        f"FPS: {int(fps)}",
        (20, 60),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    cv2.imshow("ADAS - Emergency Braking System", frame)
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()