import { detectLandmarks } from "./landmarks.js"

const video = document.getElementById("video");
const container = document.getElementById("video-container");
const helper = document.getElementById("img-helper");
const cntx = helper.getContext("2d");

const alrt = document.getElementById("alert");
const fdb = document.getElementById("feedback");
const counter = document.getElementById("counter");
const frame = document.getElementById("frame");
const next = document.getElementById("next");
const inst = document.getElementById("instruction");

const lesson_count = 18;

let token = null;
if(localStorage.getItem("token")){
    token = localStorage.getItem("token");
}

if(!localStorage.getItem("rightHanded")){
  localStorage.setItem("rightHanded", "true");
}
let rightHanded = (localStorage.getItem("rightHanded") === "true");
if(!rightHanded){
  frame.classList.add("left");
  counter.classList.add("left");
  inst.classList.add("left");
}

if(!localStorage.getItem("delay")){
  localStorage.setItem("delay", "0");
}
let photoDelay = localStorage.getItem("delay") ? parseInt(localStorage.getItem("delay")) : 0; //in seconds

let tracks;

// let resolution = 224;
// helper.width = resolution;
// helper.height = resolution;

function startCamera() {
  navigator.mediaDevices
      .getUserMedia({ video: true, audio: false })
      .then((stream) => {
        tracks = stream.getTracks();
        video.srcObject = stream;
        video.play();
      })
}

video.addEventListener("canplay", (ev) => {
  // container.style.boxShadow = "inset 0 0 0 -100px rgba(0, 0, 0, 0.5)"
  container.style.display = "block";
  document.getElementById("waiting").style.display = "none";
  counter.style.lineHeight = video.videoHeight.toString() + "px";
 });


async function check(letter, lesson){
  await countDown(photoDelay);
  takePhoto(letter, lesson);
}

window.check = check;

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function countDown(seconds){
  while(seconds > 0){
    counter.textContent = seconds.toString();
    seconds--;
    await sleep(1000);
  }
  counter.textContent = ""
  return;
}

async function takePhoto(letter, lesson){
  video.pause();
  tracks.forEach((track) => {
    track.enabled = false;
  });

  // not a good solution - to avoid unnecessary delay 
  // detectLandmarks() should run in a separate thread
  counter.style.backgroundColor = "white";
  await sleep(100);
  counter.style.backgroundColor = "transparent";
  await sleep(100); // time needed for transition to finish

  // setTimeout(() => {counter.style.backgroundColor = "transparent"}, 200);
  
  let landmarks = detectLandmarks();

  if(!Array.isArray(landmarks)){
    giveFeedback("Nie wykryto ręki", "neutral");
  tracks.forEach((track) => {
    track.enabled = true;
  });
  video.play();
    return;
  }
  
  // if(rightHanded){
  //   cntx.drawImage(video, 0, (video.videoHeight / 2) - (resolution / 2), resolution, resolution, 0, 0, resolution, resolution);
  // }
  // else{
  //   cntx.save();
  //   cntx.translate(helper.width, 0);
  //   cntx.scale(-1, 1);
  //   cntx.drawImage(video, video.videoWidth - resolution, (video.videoHeight / 2) - (resolution / 2), resolution, resolution, 0, 0, resolution, resolution);
  //   cntx.restore();
  // }
  // const data = helper.toDataURL("image/png");

  let url = "/api/prediction";

  let response = await fetch(url, {
    method: "POST",
    headers: {
    "Content-Type": "application/json",
    },
    body: JSON.stringify({
      correct: letter,
      landmarks: landmarks
    })
  });
  let results = await response.json();
  // if(!results.detected){
  //   giveFeedback("Nie wykryto ręki", "neutral");
  // }
  if(results.correct){
    giveFeedback("Prawidłowo!", "correct");
    updateProgress(lesson);
    if(lesson < lesson_count){
      next.href = "/lekcja" + (lesson + 1).toString();
      next.style.display = "block";
    }
  }
  else{
    giveFeedback("Zła odpowiedź. Pokazany znak: " + results.detected_sign, "wrong");
  }
  tracks.forEach((track) => {
    track.enabled = true;
  });
  video.play();

}


async function updateProgress(lesson) {
    if(token){
        url = "/api/update-progress" + lesson.toString();

        let response = await fetch(url, {
            method: "POST",
            headers: {
            "Authorization": "Bearer " + token,
            }
        });

        if(response.status !== 200){
            alert("Nie udało się zapisać postępu.")
        }

    }
}

function giveFeedback(message, type){
  fdb.textContent = message;
  fdb.style.display = "block";
  if(type === "correct"){
    fdb.classList.remove("wrong");
    fdb.classList.add("correct");
  }
  else if(type === "wrong"){
    fdb.classList.remove("correct");
    fdb.classList.add("wrong");
  }
  else{
    fdb.classList.remove("correct");
    fdb.classList.remove("wrong");
  }
  setTimeout(() => {
    fdb.style.display = "none"
  }, 5000);
}

async function transientAlert(message){
  alrt.textContent = message
  alrt.style.display = "block"
  setTimeout(() => {
    alrt.style.display = "none"
  }, 1000);
}

startCamera();