import { detectLandmarks } from "./landmarks.js"

const video = document.getElementById("video");
const container = document.getElementById("video-container");
const helper = document.getElementById("img-helper");
const cntx = helper.getContext("2d");

const alrt = document.getElementById("alert");
const fdb = document.getElementById("feedback");
const counter = document.getElementById("counter");
// const frame = document.getElementById("frame");
const next = document.getElementById("next");
const inst = document.getElementById("instruction");
const exercises = document.querySelectorAll(".ex-container");

const lesson = parseInt(document.querySelector("body").dataset.lesson);
const lesson_count = parseInt(document.querySelector("body").dataset.count);

let token = null;
if(localStorage.getItem("token")){
    token = localStorage.getItem("token");
}

if(!localStorage.getItem("rightHanded")){
  localStorage.setItem("rightHanded", "true");
}
let rightHanded = (localStorage.getItem("rightHanded") === "true");
if(!rightHanded){
  // frame.classList.add("left");
  counter.classList.add("left");
  inst.classList.add("left");
}

if(!localStorage.getItem("delay")){
  localStorage.setItem("delay", "0");
}
let photoDelay = localStorage.getItem("delay") ? parseInt(localStorage.getItem("delay")) : 0; //in seconds

let tracks;
let cameraStarted = false;
let points = 0;

let selectedSign = null;
let selectedImg = null;
let correctPairs = 0;
let connectedPairs = 0;

// let resolution = 224;
// helper.width = resolution;
// helper.height = resolution;

function startCamera() {
  cameraStarted = true;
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
  // container.style.display = "block";
  document.getElementById("loading").style.display = "none";
  counter.style.lineHeight = video.videoHeight.toString() + "px";
 });


async function checkSign(letter, exercise){
  await countDown(photoDelay);
  let results = await takePhoto(letter, lesson);
  if (results !== "err"){
    if(results.correct){
      giveFeedback("Prawidłowo!", "correct");
      points ++;
    }
    else{
      giveFeedback("Zła odpowiedź. Pokazany znak: " + results.detected_sign, "wrong");
    }
    prepareForNext(exercise);
    // tracks.forEach((track) => {
    //   track.enabled = true;
    // });
    // video.play();
  }
}

window.checkSign = checkSign;

function checkPhoto(img, exercise){
  let ex = document.getElementById("ex" + exercise.toString());
  if(img === ex.dataset.ans){
    ex.querySelector(".feedback").textContent = "Prawidłowo!";
    ex.querySelector("." + CSS.escape(img)).classList.add("correct");
    points ++;
  }
  else {
    ex.querySelector("." + CSS.escape(img)).classList.add("wrong");
    ex.querySelector(".feedback").textContent = "Źle. Wybrany znak: " + img.slice(0, -4);
  }
  prepareForNext(exercise);
}
window.checkPhoto = checkPhoto;

function checkPair(type, chosen, ex_nr){
  let ex = document.getElementById("ex" + ex_nr.toString());
  if (type === "sign"){
    selectedSign = chosen;
  }
  else if (type === "img"){
    selectedImg = chosen;
  }

  if (selectedSign && selectedImg){
      if (selectedSign === selectedImg.slice(0, -4)){
        ex.querySelector(".choice." + selectedSign).classList.add("correct");
        ex.querySelector(".choice." + CSS.escape(selectedImg)).classList.add("correct");
        correctPairs ++;
      }
      else {
        ex.querySelector(".choice." + selectedSign).classList.add("wrong");
        ex.querySelector(".choice." + CSS.escape(selectedImg)).classList.add("wrong");
      }
      ex.querySelector(".choice." + selectedSign).disabled = true;
      ex.querySelector(".choice." + CSS.escape(selectedImg)).disabled = true;
      selectedImg = null;
      selectedSign = null;
      connectedPairs ++;
      if(connectedPairs === parseInt(ex.dataset.paircount)){
        if(correctPairs === connectedPairs){
          points ++;
        }
        prepareForNext(ex_nr);
      }
  }
}
window.checkPair = checkPair;

async function spellOut(word, ex_nr) {
  let ex = document.getElementById("ex" + ex_nr.toString());
  let det = ex.querySelector(".detected");
  for (let letter in word){
    let success = false;
    while(!success){
      await countDown(3);
      let results = await takePhoto(letter, lesson);
      if (results !== "err"){
        success = true;
        if(results.correct){
          det.textContent += letter;
        }
        else{
          det.textContent += results.detected_sign.toUpperCase();
        }
        tracks.forEach((track) => {
          track.enabled = true;
        });
        video.play();
      }
    }
  }
  if(word === det.textContent){
    giveFeedback("Prawidłowo!", "correct");
    points ++;
  }
  else {
    giveFeedback("Źle. Przeliterowane słowo: "+ det.textContent, "wrong");
  }
  prepareForNext(ex_nr);
}
window.spellOut = spellOut;

function prepareForNext(ex_nr){
  let ex = document.getElementById("ex" + ex_nr.toString());
  ex.querySelector(".next-ex-button").style.display = "block";
}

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
    return "err";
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
  return results;

}

function showResults(){
  document.getElementById("scored").textContent = points.toString();
  document.getElementById("all-points").textContent = exercises.length.toString();
  if(points / exercises.length >= 0.5){
    console.log(lesson, lesson_count);
    updateProgress();
    if(lesson < lesson_count){
      next.style.display = "block";
    }
  }
  else {
    document.getElementById("retake").style.display = "block";
  }
  document.getElementById("results").style.display = "block"
}


async function updateProgress() {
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

// async function transientAlert(message){
//   alrt.textContent = message
//   alrt.style.display = "block"
//   setTimeout(() => {
//     alrt.style.display = "none"
//   }, 1000);
// }

function nextExercise(ex_nr){
  document.getElementById("ex" + ex_nr.toString()).style.display = "none";
  if (ex_nr < exercises.length){
    document.getElementById("ex" + (ex_nr + 1).toString()).style.display = "block";
    moveVideoIfNeeded(ex_nr + 1);
    correctPairs = 0;
    connectedPairs = 0;
  }
  else{
    showResults();
  }
}
window.nextExercise = nextExercise;

function nextLesson(){
  window.location.href = "/lekcja" + (parseInt(lesson) + 1).toString();
}
window.nextLesson = nextLesson;


function moveVideoIfNeeded(ex_nr){
  let ex = document.getElementById("ex" + ex_nr.toString());
  if (["show-repeat", "show-from-memory", "spell-out"].includes(ex.dataset.type)){
    ex.children[0].children[0].insertAdjacentElement("afterend", container);
    container.style.display = "block";
    if(!cameraStarted){
      startCamera();
    }
    else {
    tracks.forEach((track) => {
      track.enabled = true;
    });
    video.play();
    }
  }
  // else{
  //   container.style.display = "none";
  // }
}

moveVideoIfNeeded(1);