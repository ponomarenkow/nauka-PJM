""" Extracts hand landmarks from saved images. """

import os
import pandas as pd

import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

base_options = python.BaseOptions(model_asset_path='src/static/models/hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands = 2
)
landmarker = vision.HandLandmarker.create_from_options(options)

src_dir = "data/processed_images"
target_file = "data/dynamic_signs.csv"
# test_file = "data/PJM_testing_mirrored.csv"

static_signs = ["a", "b", "c", "e", "i", "l", "m", "n", "o", "p", "r", "s", "t", "u", "w", "y", "1", "2", "3", "4", "5"]
other = ["d", "g", "h", "k", "z"]
# test_ids = ["id01", "id05", "id06", "id09", "id12"]

column_names = ["label"]
for i in range(0, 21):
    for char in ["x", "y", "z"]:
        column_names.append(char + str(i))

landmarks = pd.DataFrame(columns=column_names)
landmarks_test = pd.DataFrame(columns=column_names)

for filename in os.listdir(src_dir):
    if filename.endswith(".jpg") and filename[0].lower() in other:
        img = mp.Image.create_from_file(src_dir + "/" + filename)
        results = landmarker.detect(img)
        if len(results.hand_landmarks) > 0:
            marks = {"label": filename[0]}
            for i, landmark in enumerate(results.hand_landmarks[0]):
                marks["x" + str(i)] = landmark.x
                marks["y" + str(i)] = landmark.y
                marks["z" + str(i)] = landmark.z
            # if any(id in filename for id in test_ids):
            #     landmarks_test = pd.concat([landmarks_test, pd.DataFrame([marks])])
            # else:
            landmarks = pd.concat([landmarks, pd.DataFrame([marks])])

landmarks.to_csv(target_file, index=False)
# landmarks_test.to_csv(test_file, index=False)