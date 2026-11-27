menu = document.getElementById("menu");
loggedUser = document.querySelectorAll(".logged-user");
logoutButton = document.getElementById("logout-button");
delayInput = document.getElementById("delay-input");
select = document.getElementById("handedness-select");
loginPanelButton = document.getElementById("login-panel-button");
loginPanel = document.getElementById("login-panel");
obstruction = document.getElementById("clickable-obstruction");
registerInfo = document.getElementById("register-info");
registerButton = document.getElementById("register-button");
loginButton = document.getElementById("login-button");
registerOptions = document.getElementById("register-options");
registerChoice = document.getElementById("register-choice");
loginChoice = document.getElementById("login-choice");
usernameInput = document.getElementById("username-input");
passwordInput = document.getElementById("password-input");
confirmInput = document.getElementById("confirm-input");
tiles = document.querySelectorAll(".tile");

registerMode = true;

let token = null;
if(localStorage.getItem("token")){
    token = localStorage.getItem("token");
}

let username = null;
if(localStorage.getItem("username")){
    username = localStorage.getItem("username");
    updateUsername();
}

if(localStorage.getItem("delay")){
    delayInput.value = parseInt(localStorage.getItem("delay"));
}

if(localStorage.getItem("rightHanded") && localStorage.getItem("rightHanded") !== "true"){
  select.value = "left";
}

obstruction.addEventListener("click", closeLoginPanel);
delayInput.addEventListener("change", updateDelay);
select.addEventListener("change", updateHandedness);

function openLoginPanel(){
    loginPanel.style.display = "flex";
    obstruction.style.display = "block";
}

function closeLoginPanel(){
    loginPanel.style.display = "none";
    obstruction.style.display = "none";
}

function updateDelay(){
    localStorage.setItem("delay", delayInput.value);
}

function updateHandedness(){
    if(select.value == "right"){
        localStorage.setItem("rightHanded", "true");
    }
    else if (select.value == "left"){
        localStorage.setItem("rightHanded", "false");
    }
}

function openMenu(){
    if (menu.style.display == "none"){
        menu.style.display = "block";
    }
    else {
        menu.style.display = "none";
    }
}


function changeLoginMode(mode){
    registerMode = !registerMode;
    if(registerMode){
        registerInfo.style.display = "block";
        registerOptions.style.display = "block";
        registerButton.style.display = "block";
        loginButton.style.display = "none";
        registerChoice.disabled = true;
        loginChoice.disabled = false;
    }
    else{
        registerInfo.style.display = "none";
        registerOptions.style.display = "none";
        registerButton.style.display = "none";
        loginButton.style.display = "block";
        registerChoice.disabled = false;
        loginChoice.disabled = true;
    }
}

function register(){
    if(usernameInput.value.length < 1){
        alert("Nie podano nazwy użytkownika.");
        return;
    }
    if(passwordInput.value.length < 1){
        alert("Nie wybrano hasła.");
        return;
    }
    if(passwordInput.value !== confirmInput.value){
        alert("Hasła się nie zgadzają.");
        return;
    }
    rightHanded = document.querySelector("input[name=hand]:checked").value
    registerUser(usernameInput.value, passwordInput.value, rightHanded);
}

async function registerUser(username, password, rightHanded){
    
  url = "/api/register";

  body = {
    username: username,
    password: password,
    right_handed: rightHanded
  }

  let response = await fetch(url, {
    method: "POST",
    headers: {
    "Content-Type": "application/json",
    },
    body: JSON.stringify(body)
  });
//   let results = await response.json();
  if(response.status === 200){
    getToken(username, password);
    closeLoginPanel();
    alert("Zarejestrowano!");
    return;
  }
  if(response.status === 409){
    alert("Ta nazwa użytkownika jest już zajęta. Proszę wybrać inną.");
    return;
  }
  alert("Podczas rejestracji wystąpił błąd.");
}


async function login(){
    if(usernameInput.value.length < 1){
        alert("Nie podano nazwy użytkownika.");
        return;
    }
    if(passwordInput.value.length < 1){
        alert("Nie podano hasła.");
        return;
    }
    if (await getToken(usernameInput.value, passwordInput.value)){
        closeLoginPanel();
        alert("Zalogowano!");
        setUsername(usernameInput.value);
        getProgress();
    }
}

async function getToken(username, password){
    
  url = "/api/token";

  form = new FormData();

  form.append("username", username);
  form.append("password", password);

  let response = await fetch(url, {
    method: "POST",
    body: form,
  });
   let results = await response.json();
  if(response.status === 200){
    token = results.access_token;
    localStorage.setItem("token", token);
    return true;
  }
  if(response.status === 401){
    if(response.detail === "Username not found"){
        alert("Nie znaleziono użytkownika.");
    }
    else{
        alert("Niepoprawna nazwa użytkownika lub hasło.");
    }
  }
  else{
      alert("Wystąpił błąd podczas logowania.");
  }
  return false
}

async function getProgress() {
    if(token){
        url = "/api/check-progress";

        let response = await fetch(url, {
            method: "GET",
            headers: {
            "Authorization": "Bearer " + token,
            }
        });

        if(response.status === 200){
            let results = await response.json();
            completed = results.completed_lessons;
            for (i = completed + 1; i < tiles.length; i ++){
                tiles[i].classList.add("locked");
                tiles[i].href = "javascript:";
            }
        }
        else {
            alert("Nie udało się załadować postępów.")
            token = null;
            localStorage.removeItem("token");
        }

    }
}

function setUsername(name){
    username = name;
    localStorage.setItem("username", username);
    updateUsername();
}

function updateUsername(){
    loggedUser[0].textContent = username;
    loggedUser[1].textContent = username;
    loginPanelButton.style.display = "none";
    logoutButton.style.display = "block";
}

function logOut(){
    token = null;
    localStorage.removeItem("token");
    username = null;
    localStorage.removeItem("username");
    window.location.reload();
}

getProgress();