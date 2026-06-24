# distance_estimator.py

REAL_HEIGHT = 1.7      # meters (average human height)
FOCAL_LENGTH = 150     # calibrated for YOUR camera

def estimate_distance(xmin, xmax, ymin, ymax, class_name):
    pixel_height = ymax - ymin

    if pixel_height <= 0:
        return 10.0

    distance = (REAL_HEIGHT * FOCAL_LENGTH) / pixel_height
    return round(distance, 2)
