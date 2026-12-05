# Aplikacja do nauki podstaw PJM ze sprawdzaniem opartym na sztucznej inteligencji
*EN below!*

Niniejsza aplikacja służy do samodzielnej nauki statycznych znaków alfabetu polskiego języka migowego oraz 5 cyfr. Została wykonana w ramach pracy inżynierskiej. Aplikacja zapewnia funkcję sprawdzania pokazanego znaku, realizowaną z pomocą modelu wykrywania rąk z rozwiązania MediaPipe oraz wielowarstwowego perceptronu. Oprócz tego oferuje także inne ćwiczenia: wyboru poprawnego znaku, łączenia w pary i literowania, aby pomóc w utrwaleniu sobie znaków.

> [!IMPORTANT]
> Aplikacja stanowi jedynie prototyp. Przewidywania modelu mogą wprowadzać w błąd.

<sub>GenAI disclaimer: grafika wykorzystywana w aplikacji została wygenerowana z pomocą GenAI. Oprócz tego modele były konsultowane przy rozwiązywaniu niektórych problemów w kodzie.</sub>

## Instalacja i uruchamianie
Aplikacja działa w architekturze klient-serwer. Do jej działania wymagane jest zainstalowanie Pythona oraz modułów wymienionych w `requirements.txt` na komputerze służącym jako serwer. Z aplikacji klienckiej można korzystać z dowolnego urządzenia wyposażonego w przeglądarkę internetową, pod warunkiem podłączenia do tej samej sieci Wi-Fi, co serwer.

Do uruchomienia aplikacji wystarczy pobrać jedynie folder `src`, pozostałe dokumentują proces uczenia modeli sztucznej inteligencji. Do uruchomienia serwera służy komenda `fastapi run main.py`. Serwer musi być uruchamiany z poziomu folderu `src`, inaczej aplikacja może nie działać poprawnie. Może być konieczne umożliwienie dostępu przez zaporę. Na tym samym urządzeniu aplikacja będzie dostępna pod adresem http://127.0.0.1:800.

Aby podłączyć się z innego urządzenia, należy najpierw upewnić się, że urządzenia są podłączone do tej samej sieci Wi-Fi. Strona jest dostępna pod adresem IP urządzenia z serwerem pod numerem portu 8000 (np. http://10.10.10.10:8000). Na przeglądarce Chrome strona może być traktowana jako niebezpieczna i przez to być blokowana przed zapytaniem o dostęp do kamery. Aby to rozwiązać, należy udać się pod adres chrome://flags, odnaleźć flagę `insecure-origin-treated-as-secure`, dodać adres strony i zresetować.

## Application for learning the basics of Polish Sign Language with verification based on AI

The application serves as a tool for self-learning static signs of Polish Sign Language alphabet and 5 numbers. It was made as a part of bachelor's thesis. The application offers veryfication of showed sign using hand detection model from MediaPipe solution and multilayer perceptron. Apart from that it offers other types of exercises: choosing correct sign, joining pairs and spelling, to help in memorising the signs. 

> [!IMPORTANT]
> Application is only a prototype. Model's predictions may be misleading.

<sub>GenAI disclaimer: graphics in the app were created using GenAI. Apart from that, models were consulted while solving some of the problems in the code.</sub>

### Installation and startup
Application works in client-server architecture. It requires installed Python and modules from `requirements.txt` on the computer running the server. The client application may be accessed from any device with a web browser, provided that it's connected to the same Wi-Fi network.

To run the application is only necessary to download `src` folder, the others are only documenting the model training process. Server can be run with `fastapi run main.py` command. Server has to be run from the `src` directory, or the application may not work properly. It may be necessary to allow access through firewall. On the same device apllication will be awailable under http://127.0.0.1:800.

To connect from another device, first ensure they are connected to the same Wi-Fi network. The site is available under server device IP with port number 8000 (e.g. http://10.10.10.10:8000). In Chrome the site may be treated as insecure and therefore blocked from asking for camera access. To fix it, go to chrome://flags, find the flag `insecure-origin-treated-as-secure`, add the site's address and restart.