import tensorflow as tf
import numpy as np
import cv2

# Load MobileNetV2 with ImageNet weights
model = tf.keras.applications.MobileNetV2(weights="imagenet")

# Preprocessing function
def preprocess(frame):
    frame = cv2.resize(frame, (224, 224))
    frame = tf.keras.applications.mobilenet_v2.preprocess_input(frame)
    return np.expand_dims(frame, axis=0)

# Prediction function
def classify_frame(frame):
    processed = preprocess(frame)
    preds = model.predict(processed)
    decoded = tf.keras.applications.mobilenet_v2.decode_predictions(preds, top=1)[0][0]
    class_name = decoded[1]
    confidence = float(decoded[2])
    return class_name, confidence
