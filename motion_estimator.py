import time

prev_distance = None
prev_time = None

def compute_speed(current_distance):
    global prev_distance, prev_time

    now = time.time()

    if prev_distance is None:
        prev_distance = current_distance
        prev_time = now
        return 0.0

    dt = now - prev_time
    if dt == 0:
        return 0.0

    speed = (prev_distance - current_distance) / dt  # m/s (positive = approaching)

    # Remove noise (indoor webcam gives random distance jumps)
    if abs(speed) > 2:   # max realistic indoor approach = 2 m/s
        speed = 0.0

    prev_distance = current_distance
    prev_time = now

    return round(speed, 2)
