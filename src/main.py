try:    
    from fastapi import FastAPI, Request, Depends, HTTPException, status
    from fastapi.responses import HTMLResponse
    from fastapi.staticfiles import StaticFiles
    from fastapi.templating import Jinja2Templates
    from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

    from pydantic import BaseModel

    import json
    # import os
    # import base64
    # from urllib.request import urlretrieve

    from datetime import datetime, timedelta, timezone
    from pickle import load

    from typing import Annotated

    from pwdlib import PasswordHash
    import jwt
    from jwt.exceptions import InvalidTokenError

    from secrets import token_hex

    # import torch
    # from torch import nn

    import numpy as np
    # import mediapipe as mp

    # from mediapipe.tasks import python
    # from mediapipe.tasks.python import vision

except Exception as err:
    print("Error during importing modules:")
    print(err)

# --------------- initializing the app --------------------------

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# ---------------- importing jsons ---------------------

users_db = "static/data/users.json"
secret_file = "static/data/secret.json"

try:
    with open("static/configs/lessons-new.json") as file:
        configs = json.load(file)
except:
    print("Error during loading of the configuration file. Ensure that file 'static/configs/lessons.json' exist and the environment runs from 'src' directory.")

try:
    with open(users_db) as file:
        users = json.load(file)
except:
    with open(users_db, "w+") as file:
        json.dump({}, file, indent=4)
    users = {}

try:
    with open(secret_file) as file:
        secret = json.load(file)
        SECRET_KEY = secret["SECRET_KEY"]
except:
    SECRET_KEY = token_hex(32)
    with open(secret_file, "w+") as file:
        json.dump({SECRET_KEY: SECRET_KEY}, file, indent=4)

# ------------ initializing models ----------------------

# base_options = python.BaseOptions(model_asset_path='static/models/gesture_recognizer.task')
# options = vision.GestureRecognizerOptions(
#     base_options=base_options,
#     num_hands = 2
# )
# recognizer = vision.GestureRecognizer.create_from_options(options)


# class Network(nn.Module):

#     def __init__(self):
#         super(Network, self).__init__()
#         self.flatten = nn.Flatten()
#         self.stack = nn.Sequential(
#             nn.Linear(3*21, 1035),
#             nn.LeakyReLU(),
#             nn.Linear(1035, 512),
#             nn.LeakyReLU(),
#             nn.Linear(512, 256),
#             nn.LeakyReLU(),
#             nn.Linear(256, 128),
#             nn.LeakyReLU(),
#             nn.Linear(128, 64),
#             nn.LeakyReLU(),
#             nn.Linear(64, 23)
#             )

#     def forward(self, x):
#         x = self.flatten(x)
#         logits = self.stack(x)
#         return logits


with open("static/models/MLP.pkl", "rb") as file:
    MLP = load(file)

# DNN = Network()
# DNN.load_state_dict(torch.load("static/models/DNN-with-left.pth", weights_only=True))
# DNN.eval()

# labels = ["a", "b", "c", "e", "i", "l", "m", "n", "o", "p", "r", "s", "t", "u", "w", "y", "1", "2", "3", "4", "5"]

# --------------------- password hashing -----------------------

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60*12

password_hash = PasswordHash.recommended()

# ------------------------- classes ----------------------------

class Landmark(BaseModel):
    x: float
    y: float
    z: float
    visibility: int

class predRequest(BaseModel):
    correct: str
    # img: str
    landmarks: list[Landmark]

class registerRequest(BaseModel):
    username: str
    password: str
    right_handed: str

class User(BaseModel):
    username: str
    right_handed: bool
    completed_lessons: int

class UserDB(User):
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# ------------------------ app logic ------------------------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request, name="index.html", context={
        "img_path" : "/img/signs/",
        "tiles" : configs["lessons"]
        
    }
    )

@app.get("/lekcja{number}", response_class=HTMLResponse)
async def lesson(request: Request, number: str):
    return templates.TemplateResponse(
        # request=request, name="lesson.html", context={
        #     "lesson_number" : number,
        #     "letter" : configs["lessons"][int(number) - 1]["letter"],
        #     "img": configs["lessons"][int(number) - 1]["img_source"]
        # }
        request=request, name="lesson.html", context={
            "lesson_number" : number,
            "lesson_count" : len(configs["lessons"]),
            "exercises" : configs["lessons"][int(number) - 1]["exercises"],
            "img_path" : "/img/signs/"
        }
    )

@app.post("/api/prediction")
async def prediction(req: predRequest):
    # filename = "static/img/temp.png"
    # urlretrieve(req.img, filename)
    # image = mp.Image.create_from_file(filename)
    # os.remove("static/img/temp.png")
    # results = recognizer.recognize(image)
    # if len(results.gestures) == 0:
    #     return { "detected" : False}
    landmarks = []
    for landmark in req.landmarks:
        landmarks.append(landmark.x)
        landmarks.append(landmark.y)
        landmarks.append(landmark.z)
    input = np.array([landmarks])
    # input = torch.tensor(input.astype(np.float32))
    answer = MLP.predict(input)
    # with torch.no_grad():
    #     preds = DNN(input)
    #     probs = torch.softmax(preds, dim=1)
    #     ans = torch.argmax(probs, dim=1)
    if answer[0] == req.correct.lower():
        return {
            # "detected": True,
            "correct" : True}
    return {
        # "detected": True,
        "correct" : False,
        "detected_sign":  answer[0]
        }


# --------------------- handling user accounts --------------------------------

@app.post("/api/register")
async def new_user(req: registerRequest):
    if req.username in users:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists",
        )
    userObj = UserDB(
        username = req.username,
        password = password_hash.hash(req.password),
        right_handed = bool(req.right_handed == "True"),
        completed_lessons=0
    )
    user = vars(userObj)
    users[userObj.username] = user
    with open(users_db, "w") as file:
        json.dump(users, file, indent=4)
    return {"message": "account created"}

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@app.post("/api/token")
async def get_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    try:
        user = users[form_data.username]
    except:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not password_hash.verify(form_data.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = User(
        username = user["username"], 
        right_handed = user["right_handed"],
        completed_lessons = user["completed_lessons"]
        )
    expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

async def decode_token(token):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
    except InvalidTokenError:
        raise credentials_exception
    try:
        user = User(**users[username])
    except:
        raise credentials_exception
    return user

async def get_user(token: Annotated[str, Depends(oauth2_scheme)]):
    user = decode_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

@app.get("/api/check-progress")
async def check_progress(user: Annotated[User, Depends(get_user)]):
    return {"completed_lessons": (await user).completed_lessons}

@app.post("/api/update-progress{lesson_nr}")
async def update_progress(user: Annotated[User, Depends(get_user)], lesson_nr: str):
    user_dict = users[(await user).username]
    if(int(lesson_nr) - 1 == user_dict["completed_lessons"]):
        user_dict["completed_lessons"] += 1
        with open(users_db, "w") as file:
            json.dump(users, file, indent=4)
    return {"message": "Updated progress."}