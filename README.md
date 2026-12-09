<p align="center">
  <img src="MF26-robot-cropped.png" alt="Der MF26 Robo-Buddy: gedrucktes rotes Gehäuse mit rundem Display, das ein lächelndes blaues Gesicht zeigt" width="420">
</p>

# MF26 Standalone

Der MF26-Roboter ohne Server: Er macht sein eigenes WLAN auf und bringt seine
Steuerseite selbst mit. Es wird kein Router, kein Rechner und kein Internet
gebraucht.

> **Hinweis:** Die beiden Animationen auf dieser Seite sind zusammen gut 20 MB
> groß und brauchen einen Moment, bis sie geladen sind. Wenn unten nur graue
> Flächen zu sehen sind: kurz warten.

<p align="center">
  <img src="demo.gif" alt="Der Roboter fährt und schaut dabei in die Fahrtrichtung" width="640">
</p>

## Aus dem Browser flashen

Fertige Firmware ohne Installation aufspielen:

**→ [Robo-Buddy flashen](https://hackerwerkstatt.de/Workshops/02-05-Firmware/flasher/)**

Schritt für Schritt erklärt, auch für Kinder: [HackerWerkstatt, Staffel 2,
Episode 5](https://hackerwerkstatt.de/).

Roboter mit einem USB-C-Datenkabel anstecken, auf der Seite verbinden, fertig.
Das braucht einen Rechner mit **Chrome**, **Edge** oder **Firefox ab 151** —
Safari kann die dafür nötige Web-Serial-Schnittstelle nicht, Handys und Tablets
ebenfalls nicht.

Die Firmware dort ist für den Roboter mit **Powerboard** und **ESP32-C6-Zero**
(siehe „Akku und Powerboard“). Für den alten Aufbau mit dem C6 Super Mini
direkt am Display passt sie nicht mehr; dafür den Stand vor `d6ff235` selbst
bauen.

Die Flasher-Seite liegt in `docs/`, die Firmware als
`docs/firmware/mf26-standalone.bin`. Ausgeliefert wird eine Kopie davon aus
dem Repo [KidsLab/Hackerwerkstatt](https://codeberg.org/KidsLab/Hackerwerkstatt)
(`Workshops/02-05-Firmware/flasher/`). Nach Änderungen am Quellcode baut
`tools/release-firmware.sh` die Firmware neu und kopiert sie samt
`manifest.json` dorthin, wenn das Repo daneben in `../Hackerwerkstatt` liegt.
Dort dann committen und pushen; die Seite aktualisiert sich innerhalb von
fünf Minuten.

## Selbst bauen

```sh
pio run -t upload
```

Eine `secrets.h` gibt es hier nicht, denn der Roboter verbindet sich mit keinem
fremden Netz.

## Verbinden

Das Display führt in zwei Schritten durch:

1. **WLAN:** Den QR-Code mit der Handykamera scannen, dann tritt das Handy dem
   WLAN `MF26-XXXXX` des Roboters bei. Die fünf Zeichen sind der Code des Roboters,
   so bekommt bei mehreren Robotern in einem Raum jeder sein eigenes Netz.
2. **Steuern:** Sobald ein Gerät verbunden ist, wechselt der QR-Code auf die
   Steuerseite `http://192.168.4.1/`. Trennt sich das Gerät wieder, springt die
   Anzeige zurück auf Schritt 1.

Beim ersten echten Fahrbefehl übernimmt das Gesicht. `POST /api/pair` holt die
Anleitung wieder auf das Display.

## Ins eigene WLAN einbuchen

Wer den Roboter lieber im Heim- oder Schulnetz hätte, findet auf der
Steuerseite den Reiter **WLAN**: **Netzwerke suchen** listet alles in
Reichweite mit Empfangsstärke, ein Tippen übernimmt den Namen, Passwort
eintragen, **Verbinden**.

Sein **eigenes WLAN behält der Roboter dabei immer**. Ein Tippfehler im
Passwort sperrt also niemanden aus — er ist weiterhin über `MF26-XXXXX` und
`192.168.4.1` erreichbar. Beim Verbinden wechselt er allerdings den Funkkanal,
dabei fliegt das Handy kurz aus dem Roboter-WLAN und verbindet sich gleich
wieder.

Die Zugangsdaten bleiben gespeichert und werden beim Start wieder benutzt.
**Vergessen** löscht sie. Über die API geht das ebenso, siehe `/api/wifi`
und `/api/wifi/scan` unter `/docs`.

WLAN-Präfix und Passwort stehen in `src/config.h`. Das Passwort ist nicht
geheim, der QR-Code zeigt es jedem, der vor dem Roboter steht. Es verhindert
nur, dass fremde Handys versehentlich beitreten.

## Akku und Powerboard

Die Firmware ist für das **Powerboard Rev 0.2** mit dem **Waveshare
ESP32-C6-Zero** geschrieben (Unterlagen in `hardware/powerboard/`). Die
Belegung steht in `src/config.h`:

| Was | Anschluss | GPIO |
|---|---|---|
| Rad links / rechts | Servo 2 / Servo 1 | 18 / 19 |
| 5-V-Servoschiene ein | – | 15 |
| Display SCL, SDA, DC, CS, RST | J4 | 4, 5, 20, 21, 3 |
| Akku-Messchip INA226 (0x45) | I²C | SDA 14, SCL 22 |

Dreht der Roboter, wenn er geradeaus fahren soll, sind die Räder andersherum
eingesteckt: Servo-Stecker tauschen oder `PIN_SERVO_LEFT`/`PIN_SERVO_RIGHT`
tauschen.

- Die Räder drehen sich **nur mit eingestecktem Akku**, auch an USB. Die
  Firmware schaltet die 5-V-Schiene nur ein, solange gefahren wird.
- Anfahren und Bremsen laufen über 200 ms, das hält die Stromspitzen klein.
- Die Steuerseite zeigt oben rechts den Akkustand, `GET /api/battery` liefert
  Spannung, Strom (positiv = lädt), Ladestand und Warnungen.
- Unter 3,6 V warnt die Seite. Bleibt die Spannung 5 Sekunden unter 3,5 V
  (beim Fahren 3,3 V), bleiben die Räder stehen. Ohne USB zeigt das Display
  „Akku leer“, dann schläft der Roboter und prüft stündlich erneut. An USB
  bleibt er wach und fährt wieder, sobald der Akku über 3,7 V ist.

## Aufbau

<p align="center">
  <img src="MF26-Robot-Explosion.gif" alt="Explosionsansicht: Gehäuse, Display, zwei Servos mit Rädern, Schleppkugel und Platine" width="420">
</p>

## Unterschiede zur Server-Version

- nur Access Point, kein Verbindungsversuch mit einem bestehenden WLAN
- kein mDNS und keine Discovery; die Adresse ist immer `192.168.4.1`
- keine CORS-Header, weil die Seiten vom Roboter selbst kommen
- `voice-control/` gehört nicht dazu

Steuerseite, Gesichtseditor (`/gesicht`), API und Doku (`/docs`) sind gleich.
