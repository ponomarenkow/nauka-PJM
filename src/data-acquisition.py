""" Saves hand landmarks directly from user's camera input. """

from main import *
import pandas as pd

with open("static/configs/data_acquisition.json") as file:
    acq_configs = json.load(file)


base_options = python.BaseOptions(model_asset_path='static/models/gesture_recognizer.task')
options = vision.GestureRecognizerOptions(
    base_options=base_options,
    num_hands = 2
)
recognizer = vision.GestureRecognizer.create_from_options(options)

class acqRequest(BaseModel):
    letter: str
    img: str

data_path = "../data/other_gestures.csv"

data = pd.DataFrame({})
try:
    data = pd.read_csv(data_path)
except:
    column_names = ["label"]
    for i in range(0, 21):
        for char in ["x", "y", "z"]:
            column_names.append(char + str(i))
    data = pd.DataFrame(columns=column_names)
    data.to_csv(data_path)

@app.get("/pozyskiwanie-danych", response_class=HTMLResponse)
async def acqusition(request: Request):
    return templates.TemplateResponse(
        request=request, name="data_acquisition.html", context={
        "username" : "X",
        "tiles" : acq_configs["tasks"]
    }
)

@app.get("/pozyskiwanie-{letter}", response_class=HTMLResponse)
async def task(request: Request, letter: str):
    return templates.TemplateResponse(
        request=request, name="task.html", context={
            "letter" : letter,
            "src": "/static/img/alphabet/%s.png" %(letter)
        }
    )

@app.post("/landmarks")
async def landmarks(req: acqRequest):
    global data
    filename = "static/img/temp.png"
    urlretrieve(req.img, filename)
    image = mp.Image.create_from_file(filename)
    results = recognizer.recognize(image)
    os.remove("static/img/temp.png")
    if len(results.hand_landmarks) == 0:
        return { "result" : "Nie wykryto ręki."}
    # try:
    marks = {"label": req.letter}
    for i, landmark in enumerate(results.hand_landmarks[0]):
        marks["x" + str(i)] = landmark.x
        marks["y" + str(i)] = landmark.y
        marks["z" + str(i)] = landmark.z
    data = pd.concat([data, pd.DataFrame([marks])])
    data.to_csv(data_path, index=False)
    return { "result" : "Zapisano!"}
    # except:
    #     return { "result" : "Wystąpił błąd przy zapisie"}