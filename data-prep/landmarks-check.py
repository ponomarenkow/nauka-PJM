""" Helper to verify whether a hand is detected on a given photo. """

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

base_options = python.BaseOptions(model_asset_path='src/static/models/hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands = 2
)
landmarker = vision.HandLandmarker.create_from_options(options)

image = mp.Image.create_from_file("data/extracted_images/A_1_1.jpg")
results = landmarker.detect(image)
print(results.hand_landmarks[0])