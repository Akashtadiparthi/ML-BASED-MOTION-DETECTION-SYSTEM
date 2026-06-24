def compute_ttc(distance, speed):
    # Ignore low speeds (noise)
    if speed <= 0.05:
        return float("inf")

    ttc = distance / speed

    if ttc < 0:
        return float("inf")

    return round(ttc, 2)
