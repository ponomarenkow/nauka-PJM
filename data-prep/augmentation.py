""" Augments the data (pictures only) using: mirroring. """

import os
import numpy as np
from PIL import Image, ImageOps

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
target_dir = "data/mirrored_images"

if not os.path.exists(target_dir):
    os.makedirs(target_dir)

for filename in os.listdir(src_dir):
    if filename.endswith(".jpg"):
        img = Image.open(src_dir + "/" + filename)
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
        img.save(target_dir + "/" + filename)