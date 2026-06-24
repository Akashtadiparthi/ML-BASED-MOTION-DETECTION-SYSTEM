def braking_decision(obj_name, distance, speed, ttc):

    if distance <= 0.6:
        return "HARD BRAKE"

    if distance <= 1.2:
        return "MEDIUM BRAKE"

    if distance <= 2.0:
        return "SOFT BRAKE"

    return "NO BRAKE"
