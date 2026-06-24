from ultralytics import YOLO

# Load YOLOv8 model
model = YOLO("yolov8n.pt")

def detect_objects(frame):
    results = model(frame)
    return results