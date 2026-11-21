import pandas as pd
import os
import numpy as np
from PIL import Image, ImageOps

from pydantic import BaseModel
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

base_options = python.BaseOptions(model_asset_path='src/static/models/hand_landmarker.task')
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands = 2
)
landmarker = vision.HandLandmarker.create_from_options(options)

src_dir = "data/original_images"
target_dir = "data/processed_images"
size = 224
faulty_images = []

for filename in os.listdir(src_dir):
    if filename.endswith(".jpg") and "_P_" in filename:
        img = Image.open(src_dir + "/" + filename)
        width, height = img.size

        if width < size:
            ImageOps.pad(img, (height, size), centering=(0.5, 0.5))
        if height < size:
            ImageOps.pad(img, (size, width), centering=(0.5, 0.5))

        hand_detected = False
        if height == width:
            img = img.resize((size, size))
            frame = np.asarray(img)
            sample = mp.Image(data=frame)
            results = landmarker.recognize(sample)
            if len(results.hand_landmarks) > 0:
                hand_detected = True
        else:
            min_dim = min(height, width)
            max_dim = max(height, width)
            out_of_frame = False
            last_shift = 0
            for i in range(0, max_dim - min_dim, 1):
                if min_dim == width:
                    x1 = 0
                    y1 = i
                    x2 = min_dim
                    y2 = i + min_dim
                else:
                    x1 = i
                    y1 = 0
                    x2 = i + min_dim
                    y2 = min_dim
                cropped = img.crop((x1, y1, x2, y2))
                resized = cropped.resize((size, size))
                frame = np.asarray(resized)
                sample = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
                results = landmarker.detect(sample)
                if len(results.hand_landmarks) > 0:
                    hand_detected = True
                    out_of_frame = False
                    last_shift = i
                    for mark in results.hand_landmarks[0]:
                        if mark.x > 1 or mark.y > 1:
                            out_of_frame = True
                            break
                    if not out_of_frame:
                        img = resized
                        break
            if hand_detected and out_of_frame:
                if min_dim == width:
                    x1 = 0
                    y1 = last_shift
                    x2 = min_dim
                    y2 = last_shift + min_dim
                else:
                    x1 = last_shift
                    y1 = 0
                    x2 = last_shift + min_dim
                    y2 = min_dim
                cropped = img.crop((x1, y1, x2, y2))
                resized = cropped.resize((size, size))
                img = resized

        if hand_detected:
            img.save(target_dir + "/" + filename)
        else:
            faulty_images.append(src_dir + "/" + filename)

with open("data/faulty_images.txt", "a") as file:
    file.write(", ".join(faulty_images))