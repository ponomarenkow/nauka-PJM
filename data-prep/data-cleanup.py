""" Removes rows from the dataset based on rejected point images. """

import pandas as pd
import os

source_file = "data/PJM_combined.csv"
target_file = "data/final_dataset.csv"
img_dir = "data/rejected_images/"

to_remove = []

for filename in os.listdir(img_dir):
    if filename.startswith("sign"):
        idx = filename[5:-4]
        to_remove.append(int(idx))

data = pd.read_csv(source_file)
data = data.drop(to_remove, axis=0)

data.to_csv(target_file, index=False)