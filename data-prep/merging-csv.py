""" Merges data from separate csv files into one. """

import pandas as pd

# source_files = ["data/acquired-right-only.csv", "data/PJM_jarosik.csv", "data/PJM_images_corrected.csv"]
source_files = ["data/other_gestures.csv", "data/dynamic_signs.csv"]
target_file = "data/invalid_signs.csv"

data = pd.read_csv(source_files[0])
data = data.loc[:, ~data.columns.str.match('Unnamed')]
dfs = []
for i in range (0, len(source_files) - 1):
    dfs.append(pd.read_csv(source_files[i+1]))
    data = pd.concat([data, dfs[i]], ignore_index=True)

data.to_csv(target_file, index=False)