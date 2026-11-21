import pandas as pd
import os
import numpy as np
from PIL import Image, ImageOps

source_file = "data/PJM-images.csv"
target_dir = "data/extracted_images"

if not os.path.exists(target_dir):
    os.makedirs(target_dir)

static_letters = ["a", "b", "c", "e", "i", "l", "m", "n", "o", "p", "r", "s", "t", "u", "w", "y"]

column_names = []
for i in range(1, 1601):
    column_names.append("pixel_1_" + str(i))

# photo_ids = {}

# for i in range (1, 18):
#     photo_ids[i] = 0

size = 244

data = pd.read_csv(source_file)


for i, row in data.iterrows():
    if row["sign_label"].lower() in static_letters:
        selected = row[column_names]
        selected += 128
        selected = selected.to_numpy(dtype=np.uint8)
        img_data = np.reshape(selected, (40, 40))
        img = Image.fromarray(img_data)
        img.resize((size, size))
        filename =  row["sign_label"] + "_" + str(row["user_id"]) + "_" + str(i) + ".jpg"
        img.save(target_dir + "/" + filename)

        # photo_ids[row.user_id] += 1
