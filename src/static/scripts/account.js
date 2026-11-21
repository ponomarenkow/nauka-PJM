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

obstruction.addEventListener("click", closeLoginPanel);

function openLoginPanel(){
    loginPanel.style.display = "flex";
    obstruction.style.display = "block";
}

function closeLoginPanel(){
    loginPanel.style.display = "none";
    obstruction.style.display = "none";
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
            token = null
            localStorage.removeItem("token")
        }

    }
}

getProgress();