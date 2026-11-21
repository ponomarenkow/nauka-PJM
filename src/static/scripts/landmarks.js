import { FilesetResolver, HandLandmarker, DrawingUtils } from "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision/vision_bundle.mjs";

const canvas = document.getElementById("landmarks-canvas");
const ctx = canvas.getContext("2d");
const helper = document.getElementById("img-helper");
const helpCtx = helper.getContext("2d");
const helperFull = document.getElementById("img-helper-full");
const fullCtx = helperFull.getContext("2d");

const loading = document.getElementById("loading")
const video = document.getElementById("video");

const vision = await FilesetResolver.forVisionTasks(
"https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm"
);
// On Web, live camera loops pair runningMode: "VIDEO" with requestAnimationFrame
const handLandmarker = await HandLandmarker.createFromOptions(vision, {
baseOptions: { modelAssetPath: "/static/models/hand_landmarker.task", delegate: "GPU" },
runningMode: "VIDEO",
numHands: 1, // all signs teached by the program are one-handed
});

const handLandmarkerImg = await HandLandmarker.createFromOptions(vision, {
baseOptions: { modelAssetPath: "/static/models/hand_landmarker.task", delegate: "GPU" },
runningMode: "IMAGE",
numHands: 1,
});

video.srcObject = await navigator.mediaDevices.getUserMedia({ video: true });
await video.play();

let lastVideoTime = -1;
let drawUtils = new DrawingUtils(ctx);

// renders a skeletal image on detected hand on live camera output
function renderLoop() {
  if (video.readyState >= 2 && video.currentTime !== lastVideoTime) {
    ctx.save();
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    lastVideoTime = video.currentTime;
    const result = handLandmarker.detectForVideo(video, performance.now());
    if(result.landmarks){
        let landmarks = result.landmarks[0]
        drawUtils.drawConnectors(landmarks, HandLandmarker.HAND_CONNECTIONS,{
        color: '#007cd5',
        lineWidth: 0.5,
        });
        drawUtils.drawLandmarks(landmarks,  { color: '#ffffff', lineWidth: 1, radius: 2 });
    }
    ctx.restore();
  }
  requestAnimationFrame(renderLoop);
}

export function detectLandmarks(){
  helperFull.width = video.videoWidth;
  helperFull.height =video.videoHeight;

  fullCtx.drawImage(video, 0, 0);

  let result = handLandmarkerImg.detect(helperFull);

  if(result.landmarks.length === 0){
    return null;
  }

  if(result.handedness[0][0].categoryName === "Left"){
    fullCtx.save();
    fullCtx.translate(helperFull.width, 0);
    fullCtx.scale(-1, 1);
    fullCtx.drawImage(helperFull, 0, 0);
    fullCtx.restore();
    result = handLandmarkerImg.detect(helperFull);
  }

  let frame = detectHandFrame(result.landmarks[0], helperFull.width, helperFull.height);
  let width = frame.x1 - frame.x0
  let height = frame.y1 - frame.y0;
  fullCtx.strokeRect(frame.x0, frame.y0, width, height);
  helper.width = width;
  helper.height = height;
  helpCtx.drawImage(helperFull, frame.x0, frame.y0, width, height, 0, 0, width, height);

  let finalResult = handLandmarkerImg.detect(helper);
  if(!finalResult.landmarks){
    return null;
  }
  return finalResult.landmarks[0];
}

// function translated to javascript by copilot from the code in photos-prep.py
// calculates a square bounding-box for the hand to pass to hand landmarker again
// (landmarks are normalised relative to the image dimensions, so this ensures 
// they are independent of user's camera resolution)
function detectHandFrame(landmarks, width, height){
  let minX = 1;
  let maxX = 0;
  let minY = 1;
  let maxY = 0;
  for (const mark of landmarks) {
    minX = Math.min(minX, mark.x);
    maxX = Math.max(maxX, mark.x);
    minY = Math.min(minY, mark.y);
    maxY = Math.max(maxY, mark.y);
  }

  const handFrameX0 = Math.max(0, Math.trunc(width * minX));
  const handFrameX1 = Math.min(width, Math.trunc(width * maxX));
  const handFrameY0 = Math.max(0, Math.trunc(height * minY));
  const handFrameY1 = Math.min(height, Math.trunc(height * maxY));
  const handFrameWidth = Math.trunc((width * maxX - width * minX) / 2);
  const handFrameHeight = Math.trunc((height * maxY - height * minY) / 2);
  const handFrameCenterX = handFrameX0 + handFrameWidth;
  const handFrameCenterY = handFrameY0 + handFrameHeight;
  const maxDim = Math.max(handFrameWidth, handFrameHeight);
  const finalDim = Math.max(224, Math.trunc(2.5 * maxDim));

  let x0 = handFrameCenterX - Math.trunc(finalDim / 2);
  let x1;
  if (x0 < 0) {
    x0 = 0;
    x1 = finalDim;
  } else if (handFrameCenterX + Math.trunc(finalDim / 2) > width) {
    x1 = width;
    x0 = width - finalDim;
  } else {
    x1 = x0 + finalDim;
  }

  let y0 = handFrameCenterY - Math.trunc(finalDim / 2);
  let y1;
  if (y0 < 0) {
    y0 = 0;
    y1 = finalDim;
  } else if (handFrameCenterY + Math.trunc(finalDim / 2) > height) {
    y1 = height;
    y0 = height - finalDim;
  } else {
    y1 = y0 + finalDim;
  }

  return {x0: x0,
    y0: y0,
    x1: x1,
    y1: y1};
}

loading.style.display = "none"
renderLoop();
