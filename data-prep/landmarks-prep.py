""" Extracts data in the format from 
https://www.kaggle.com/datasets/kacperjarosik1/polish-sign-language-google-landmarks-csv-data
to a unified format used in the project
"""

import pandas as pd

data = pd.read_csv("data/polish sign language landmarks data.csv", delimiter=";")

column_names = {"label": "label",}
for i in range(0, 21):
    for char in ["x", "y", "z"]:
        column_names["0_point_lm_" + str(i) + "_" + char] = char + str(i)
prep_data = data.rename(columns=column_names)[column_names.values()]

static_letters = ["a", "b", "c", "e", "i", "l", "m", "n", "o", "p", "r", "s", "t", "u", "w", "y"]
prep_data = prep_data[prep_data["label"].isin(static_letters)]

prep_data.to_csv("data/PJM1.csv", index=False)