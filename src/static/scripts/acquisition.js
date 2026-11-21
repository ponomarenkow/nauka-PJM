async function saveLandmarks(letter){
    video.pause();
  tracks.forEach((track) => {
    track.enabled = false;
  });
  cntx.drawImage(video, 0, (video.videoHeight / 2) - (resolution / 2), resolution, resolution, 0, 0, resolution, resolution);
  const data = helper.toDataURL("image/png");

  url = "/landmarks";

  let response = await fetch(url, {
    method: "POST",
    headers: {
    "Content-Type": "application/json",
    },
    body: JSON.stringify({
        letter: letter,
        img : data
    })
  });
  let results = await response.json();
  transientAlert(results["result"]);
  tracks.forEach((track) => {
    track.enabled = true;
  });
  video.play();
}