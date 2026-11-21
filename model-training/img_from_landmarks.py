import numpy as np
import os
from PIL import Image, ImageDraw

data_src = "data/final_dataset.csv" # "data/PJM_combined.csv"
img_dir = "data/point_images/"
size = 64
# specifies between which landmarks a line should be drawn
landmark_pairs = [
    [0, 1],
    [1, 2],
    [2, 3],
    [3, 4],
    [0, 5],
    [5, 6],
    [6, 7],
    [7, 8],
    [5, 9],
    [9, 10],
    [10, 11],
    [11, 12],
    [9, 13],
    [13, 14],
    [14, 15],
    [15, 16],
    [13, 17],
    [17, 18],
    [18, 19],
    [19, 20],
    [0, 17]
]

# normalize x and y using min-max to scale up the hand on the image
def normalize(landmarks):
    max_arr = np.max(landmarks, axis=0)
    min_arr = np.min(landmarks, axis=0)
    width = max_arr[0] - min_arr[0]
    height = max_arr[1] - min_arr[1]
    # choose the biggest dimension as the basis of normalization, to not distort the image
    if width > height:
        mx = max_arr[0]
        mn = min_arr[0]
    else:
        mx = max_arr[1]
        mn = min_arr[1]
    for landmark in landmarks:
        landmark[0] = (landmark[0] - mn) / (mx - mn)
        landmark[1] = (landmark[1] - mn) / (mx - mn)

    max_arr = np.max(landmarks, axis=0)
    min_arr = np.min(landmarks, axis=0)

    # move the hand if it ended up being outside of the dimensions
    if(max_arr[0] > 1):
        for landmark in landmarks:
            landmark[0] -= max_arr[0] - 1
    elif(max_arr[1] > 1):
        for landmark in landmarks:
            landmark[1] -= max_arr[1] - 1
    elif(min_arr[0] < 0):
        for landmark in landmarks:
            landmark[0] -= min_arr[0]
    elif(min_arr[1] < 0):
        for landmark in landmarks:
            landmark[1] -= min_arr[1]

    return landmarks

def generate_image(landmarks):
    img = Image.new("RGB", (size, size), color="black")
    canvas = ImageDraw.Draw(img)
    landmarks = landmarks.reshape((21, 3))
    landmarks = normalize(landmarks)

    for pair in landmark_pairs:
        norm_x1 = landmarks[pair[0]][0]
        norm_y1 = landmarks[pair[0]][1]
        x1 = min(size - 1, max(0, int(norm_x1 * size)))
        y1 = min(size - 1, max(0, int(norm_y1 * size)))
        norm_x2 = landmarks[pair[1]][0]
        norm_y2 = landmarks[pair[1]][1]
        x2 = min(size - 1, max(0, int(norm_x2 * size)))
        y2 = min(size - 1, max(0, int(norm_y2 * size)))
        canvas.line([(x1, y1), (x2, y2)])


    for landmark in landmarks:
        color = 5 + (250 * landmark[2])
        color = int(color)
        color = max(5, color)
        color = min(255, color)
        x = min(size - 1, max(0, int(landmark[0] * size)))
        y = min(size - 1, max(0, int(landmark[1] * size)))
        canvas.ellipse([(x-1, y-1), (x+1, y+1)], (color, color, color))

    return img

# normalize all z coordinates in the whole dataset using min-max for representing depth with color
def normalizeZ(landmarks):
    mx = np.max(landmarks, axis=0)
    mx = mx.reshape((21, 3))
    max_crds = np.max(mx, axis=0)
    max_z = max_crds[2]

    mn = np.min(landmarks, axis=0)
    mn = mn.reshape((21, 3))
    min_crds = np.min(mn, axis=0)
    min_z = min_crds[2]

    landmarks[:,2::3] -= min_z
    landmarks[:,2::3] /= (max_z - min_z)

    return landmarks


def test_generation():
    data = np.loadtxt(fname=data_src, dtype="object", delimiter=",")
    X = data[1:, 1:]
    X = X.astype(np.float32)
    X = normalizeZ(X)
    sign = X[135]
    img = generate_image(sign)
    img.save("model-training/test12.png")

def generate_images():
    if not os.path.exists(img_dir):
        os.makedirs(img_dir)
    data = np.loadtxt(fname=data_src, dtype="object", delimiter=",")
    X = data[1:, 1:]
    X = X.astype(np.float32)
    X = normalizeZ(X)
    for i in range(0, len(X)):
        img = generate_image(X[i])
        img.save(img_dir + "sign_" + str(i) + ".png")

# test_generation()
generate_images()