""" Cuts the rectangle with the hand from each photo and resizes it to 244x244. """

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

src_dir = "data/original_images_hgr2b"
target_dir = "data/processed_images"
size = 224
faulty_images = []

if not os.path.exists(target_dir):
    os.makedirs(target_dir)

for filename in os.listdir(src_dir):
    if filename.endswith(".jpg") and "_P_" in filename:
        img = Image.open(src_dir + "/" + filename)
        width, height = img.size

        if width < size:
            ImageOps.pad(img, (size, height), centering=(0.5, 0.5))
        if height < size:
            ImageOps.pad(img, (width, size), centering=(0.5, 0.5))

        hand_detected = False
        if height == width:
            img = img.resize((size, size))
            frame = np.asarray(img)
            sample = mp.Image(data=frame)
            results = landmarker.detect(sample)
            if len(results.hand_landmarks) > 0:
                hand_detected = True
        else:
            frame = np.asarray(img)
            sample = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
            results = landmarker.detect(sample)
            if len(results.hand_landmarks) > 0:
                hand_detected = True
                min_x = 1
                max_x = 0
                min_y = 1
                max_y = 0
                for mark in results.hand_landmarks[0]:
                    min_x = min(min_x, mark.x)
                    max_x = max(max_x, mark.x)
                    min_y = min(min_y, mark.y)
                    max_y = max(max_y, mark.y)
                hand_frame_x0 = max(0, int(width * min_x))
                hand_frame_x1 = min(width, int(width * max_x))
                hand_frame_y0 = max(0, int(height * min_y))
                hand_frame_y1 = min(height, int(height * max_y))
                hand_frame_width = int((width * max_x - width * min_x) / 2)
                hand_frame_height = int((height * max_y - height * min_y) / 2)
                hand_frame_center_x = hand_frame_x0 + hand_frame_width
                hand_frame_center_y = hand_frame_y0 + hand_frame_height
                max_dim = max(hand_frame_width, hand_frame_height)
                final_dim = max(size, int(2.5*max_dim))

                x0 = hand_frame_center_x - int(final_dim / 2)
                if x0 < 0:
                    x0 = 0
                    x1 = final_dim
                elif hand_frame_center_x + int(final_dim / 2) > width:
                    x1 = width
                    x0 = width - final_dim
                else:
                    x1 = x0 + final_dim
                if x0 < 0:
                    ImageOps.pad(img, (width - x0, height), centering=(1, 0.5))
                if x1 > width:
                    ImageOps.pad(img, (x1, height), centering=(0, 0.5))

                y0 = hand_frame_center_y - int(final_dim / 2)
                if y0 < 0:
                    y0 = 0
                    y1 = final_dim
                elif hand_frame_center_y + int(final_dim / 2) > height:
                    y1 = height
                    y0 = height - final_dim
                else:
                    y1 = y0 + final_dim
                if y0 < 0:
                    ImageOps.pad(img, (width, height - y0), centering=(0.5, 1))
                if y1 > height:
                    ImageOps.pad(img, (width, y1), centering=(0.5, 0))

                cropped = img.crop((x0, y0, x1, y1))
                resized = cropped.resize((size, size))
                img = resized

        if hand_detected:
            img.save(target_dir + "/" + filename)
        else:
            faulty_images.append(src_dir + "/" + filename)

with open("data/faulty_images.txt", "a") as file:
    file.write(", ".join(faulty_images))