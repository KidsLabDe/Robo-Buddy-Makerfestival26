# RoboBuddy S3 – Konzept

Neue Variante neben dem Powerboard für die Kinder (`../powerboard/`). 10–15 Stück, von Gregor gebaut, fertig bestückt. Die Teilnehmer steuern und programmieren nur noch.

Stand: 13.12.2026. Schaltplan Rev 0.1: `robobuddy-s3.kicad_sch` (PDF daneben), erzeugt von `tools/gen_lib.py` + `tools/gen_fp.py` + `tools/gen_sch.py`. ERC: 0 Fehler, 2 Warnungen (LSM6 SA0/SDx an GND, gewollt). Platinchen: `tof/`, `linie/` (aus `tools/gen_sch_platinchen.py`), ERC je 0. Seit 14.12.2026 mit IR-Empfänger auf den ToF-Platinchen (siehe Mechanik und Layout). **Layout fertig:** Hauptplatine 4 Lagen, alles verbunden, DRC 0 Fehler (10 Warnungen „starved thermal“, unkritisch: die Pads hängen zusätzlich über Bahnen/Vias an GND). Platinchen DRC 0. Bild: `layout.png` (oben, In2, unten gespiegelt). Fertigungsdaten: `fertigung/`.

## Ziele

- Alles SMD, von JLC bestückt. Von Hand nur noch **stecken**: Display, Servos, Akku, Sensor-Platinchen.
- Keine Ports für eigenes Zubehör mehr (Analog, I²C, Servo 3/4 entfallen). Nur die 2 Antriebsservos.
- ESP direkt auf der Platine: **ESP32-S3-MINI-1-N8** (C2913206).
- Gleiche Kontur und Lage im Gehäuse wie das Powerboard (Unterteil). Nur noch ein Passstift H1 bei (56,5 / 23); das alte H2 gibt es im aktuellen Unterteil nicht mehr.

## Was bleibt vom Powerboard

Akku an JST-PH, Verpolschutz, Zellschutz DW01A + FS8205A, INA226, Lader TP4056, Ein/Aus, LM66100, Boost TPS61023 für die Servos. Die Schaltung ist erprobt.

## Power Path (Fix für den Ladefehler aus Rev 0.2)

Fehler Rev 0.2: LM66100 mit CE an GND sperrt nicht rückwärts. USB-5 V lief über VSYS → LM66100 → Body-Diode des Schalt-FETs Q5 direkt in den Akku, am TP4056 vorbei, auch bei Schalter AUS.

Jetzt:
- USB (VBUS) und Akku gehen je über eine **LM66100 mit CE an VOUT** (ideale Diode, sperrt rückwärts) auf `VSYS_IN`.
- Erst **danach** der Schalter Q5 (`VSYS_IN` → `VSYS`). Seine Body-Diode zeigt von VSYS weg, nie zum Akku.
- **TP4056 hängt nur an VBUS.** Einziger Weg von USB in den Akku ist der Lader (per Netzliste geprüft).
- Lade-LED aus VBUS: leuchtet beim Laden auch bei Schalter AUS.
- Schalter AUS + USB: nur Laden, ESP aus. Schalter EIN + USB: ESP läuft aus USB, Akku wird nicht belastet und lädt.
- Servo-Boost bleibt am Akku (BAT+), EN mit Pull-down: bei ESP aus sind die Servos aus.

## Neu

| Teil | Zweck | JLC | Preis |
|---|---|---|---|
| ESP32-S3-MINI-1-N8 | MCU, WLAN, BLE, natives USB | C2913206 | 4,70 $ |
| USB-C + ESD-Schutz | Flashen, Laden | | |
| TLV75733P | LDO 3,3 V, 1 A | C485517 | |
| BOOT- und RESET-Taster | | | |
| 3× VL53L0X | Abstand vorne, links, rechts (bis 2 m) | C91199 | 2,55 $ |
| VL53L4CD | Abstand unten, Tischkante (misst ab 1 mm, der Boden ist nur ~27 mm entfernt) | C3178291 | 2,70 $ |
| LSM6DS3TR-C | Lage, Stoß, Drehen | C967633 | 1,32 $ |
| 3× IRM-H638T/TR2 | IR-Empfänger 38 kHz auf den ToF-Platinchen (Ladestation finden, Fernbedienung) | C91447 | 0,25 $ |
| MP34DT05TR-A | PDM-Mikrofon (222 auf Lager, reicht für 15) | C2688664 | 1,91 $ |
| 3× ITR8307 | Liniensensor | C81632 | 0,11 $ |
| TJ-S1615SW6TGLCCYRGB-A5 | Status-LED RGB, gemeinsame Anode an 3V3, 3× PWM | C273610 | 0,10 $ |
| MLT-5020 + 10 Ω + AO3400A + Diode | Summer (magnetisch, 12 Ω, max. 100 mA, PWM 4 kHz) | C94598 | 0,39 $ |
| Buchse gewinkelt 1×7 | Display aufstecken | | |

ToF, IMU und Mikrofon gibt es bei JLC nur mit **Standard-PCBA**.

## Mechanik

- **Mock-up:** `cad/MF26-RoboBuddy-S3-Mockup.sc`, Bilder `mockup_*.png`. Bauteile als Klötzchen, Lage ungefähr.
- **3D-Bilder (Stand Layout):** `render_*.png` – echte Platinen aus KiCad mit Unterteil, Rad2, Dragwheel2 und Display. ESP, USB-C, Taster, Schalter, Summer, Mikrofon, RGB-LED und Akkubuchse sind Ersatzklötzchen (kein KiCad-3D-Modell); Servos sind Klötzchen; Oberteil nicht gezeigt. Skript: `tools/render3d/`.
- **Display:** Lasche nach unten, Stifte zeigen nach hinten in eine gewinkelte Buchsenleiste oben auf der Platine (x 7,7–16,2). Maße: `cad/MF26-Display-GC9A01.sc`. Unter der Platine geht es nicht, dort liegen die Servos (nur 1,1 mm Luft). Folge: Displaymitte z ≈ 42 statt 35,5, Oberteil vorne ca. 4 mm höher (VorneH ≈ 70). Rahmen nach unten offen, Firmware dreht das Bild um 180°. Die Platine beginnt erst bei x 5,5, die Lasche hängt davor.
- **USB-C** sitzt jetzt direkt auf der Platine, Mitte z ≈ 17,7 statt 27,5: Öffnung im Oberteil tiefer setzen. **Schalter** rückt an der Schräge nach vorne (Platz für den ESP).
- **ESP:** hinten mittig, Antenne an der Hinterkante (dort kein Kupfer).
- **ToF vorne und seitlich:** Der Sensor schaut senkrecht zu seiner Platine. Liegt er auf der Hauptplatine, sieht er nur nach oben. Deshalb je ein kleines **senkrechtes Platinchen** direkt hinter einem Loch in der Wand, gesteckt in eine Buchse auf der Hauptplatine (bei JLC mitgefertigt und bestückt).
- **Seitliche ToF** sitzen hinter den Rädern vorne an den Schrägen (x ≈ 41), parallel zur Schräge: sie schauen 36,5° nach hinten-außen. Auf Sensorhöhe (z ≈ 23,6) reicht das Rad nur bis x ≈ 28, also freie Sicht. USB-C und Schalter sind dafür auf den Schrägen nach hinten gerückt, die RGB-LED (D1) und die Lade-LED (D4) sitzen hinten links neben dem Passstift (x ≈ 54, y ≈ 20).
- **ToF unten:** Auf der Unterseite der Hauptplatine, schaut durch ein Loch in der Bodenplatte.
- **Bodenfreiheit** (aus CAD): Rad Ø 41 mit O-Ring, Achse des Servos ca. 6–7 mm über der Unterkante des Unterteils, also vorne **ca. 13–14 mm** Luft unter dem Unterteil. Hinten hält das Schleifrad (DragH) die Unterkante 12 mm über dem Boden. Die Unterseite der Hauptplatine liegt damit ca. **27 mm** über dem Boden.
- **Liniensensor:** Der ITR8307 sieht nur wenige mm weit. Eigenes Platinchen unter dem Unterteil vorne, Sensoren ca. 3 mm über dem Boden (hängt also ~10 mm unter dem Unterteil). Kabel durch das vorhandene Kabelloch (Ø 7 bei x 6,5 / y 30). **Der JST-SH-Stecker ist ca. 7 × 2,9 mm (Diagonale 7,6): Loch auf ca. 9 mm vergrößern.** Kabel 1:1 (Pin 1 auf Pin 1), also gleichseitig konfektioniert, nicht gekreuzt.
- **Steckverbinder Platinchen:** ToF-Platinchen mit Stiftleiste 1×6 1,27 mm gewinkelt (C22438192), Hauptplatine mit Buchse 1×6 1,27 mm senkrecht (C22438072). Beide THT. Pinfolge: 1 IR, 2 3V3, 3 GND, 4 SDA, 5 SCL, 6 XSHUT. Pin 1 kam mit dem IR-Empfänger dazu, Pins 2–6 liegen genau da, wo vorher 1–5 lagen.
- **IR-Empfänger** (14.12.2026): je ein IRM-H638T auf allen drei ToF-Platinchen, über dem ToF-Sensor, schaut wie dieser senkrecht aus dem Platinchen (vorne, schräg links und rechts). Kuppel Ø 3 mm, steht 4 mm vor der Platine. Das Oberteil braucht dafür je ein **zweites Loch (ca. Ø 4) über dem ToF-Loch** oder ein gemeinsames Fenster. Gedacht für eine Ladestation mit zwei IR-LEDs, die links und rechts verschiedene Codes senden (wie bei Saugrobotern), und für TV-Fernbedienungen (NEC, RC5). Der ToF-Sensor sendet selbst 940 nm, aber nicht mit 38 kHz moduliert; ob der Empfänger das ignoriert, am Muster prüfen.

## GPIO-Belegung

Nach dem Layout gewählt (13.12.2026): Jede Pad-Reihe des ESP bedient die Teile auf ihrer Seite.

| GPIO | Funktion |
|---|---|
| 0 | BOOT-Taster (Strapping) |
| 1 | XSHUT ToF rechts |
| 3 | IR-Empfänger rechts (Strapping nur für die JTAG-Wahl per eFuse, unkritisch) |
| 2, 35 | Servo rechts, links |
| 4 | Summer (PWM über NPN) |
| 5, 6 | Mikrofon PDM CLK, DATA |
| 7 | IR-LEDs der Liniensensoren an |
| 8, 9, 10 | Liniensensor 1–3 (ADC1) |
| 11, 12 | I²C SDA, SCL (INA226, IMU, 4× ToF) |
| 13, 14, 15, 16, 17 | Display SCK, MOSI, DC, CS, RST |
| 18, 37, 47 | XSHUT ToF vorne, links, unten |
| 19, 20 | USB D−, D+ |
| 21 | IMU INT1 |
| 33 | Interrupt ToF unten (die Platinchen führen den ToF-Interrupt nicht heraus: 6 Pins IR 3V3 GND SDA SCL XSHUT) |
| 36 | SERVO_EN (Boost an) |
| 38, 39, 40 | Status-LED rot, grün, blau (aktiv low) |
| 41, 42 | IR-Empfänger links, vorne (aktiv low, Pull-up im Empfänger) |
| 43, 44 | UART an Testpunkten |
| frei | 26, 34, 48. 45, 46 (Strapping) nicht belegen: 45 high beim Start schaltet den Flash auf 1,8 V |

## Idee: Roboter unterhalten sich per Piepsen

Die Roboter schicken sich kurze Nachrichten als Töne. Dafür muss an der Hardware nichts geändert werden, es ist reine Firmware.

- **Senden:** Der Summer MLT-5020 klingt am lautesten um 4 kHz, brauchbar ist er etwa von 3 bis 5 kHz. Darauf passen 4–8 Töne, jeder Ton ist ein Zeichen (FSK, wie Telefon-Wähltöne).
- **Empfangen:** Mikrofon MP34DT05 mit 16 kHz Abtastrate (Töne bis 8 kHz). Der ESP32-S3 erkennt die Töne per Goertzel oder FFT.
- **Tempo:** ca. 10–30 Zeichen/s, reicht für Befehle wie „Hallo“, „folge mir“, „Linie gefunden“.
- **Reichweite:** ruhiger Raum einige Meter, auf dem lauten Festival eher 0,5–1 m.
- **Einschränkung:** Senden und Hören nicht gleichzeitig, also abwechselnd sprechen wie beim Funken.
- **Zuverlässig dazu:** ESP-NOW per Funk (kann der ESP schon). Dann ist das Piepsen vor allem die hörbare Show.

## Layout

- Hauptplatine: `tools/gen_pcb.py` (Platzierung), `tools/route.py` (Freerouting, `ROUTE_VARIANTS=n`), `tools/maze.py` (Rest). Bilder: `tools/render_place.py`.
- Platinchen: `tools/gen_pcb_platinchen.py`, platziert und geroutet in einem Lauf. ToF 10 × 12,5 mm (JLC bestückt erst ab 10 × 10; ursprünglich 7,5 × 10, die 2,5 mm Breite kamen auf der Pin-1-Seite dazu, die 2,5 mm Höhe oben für den IR-Empfänger; Kondensatoren und RC-Filter sitzen hinten). Das Platinchen ragt damit 2,5 mm höher; die seitlichen sitzen im hinteren, niedrigen Teil des Oberteils, dort am neuen Oberteil die Höhe prüfen, Linie 26 × 14 mm (Mock-up 10 mm, nach hinten länger für den Stecker; Sensoren sitzen in Aussparungen, Footprint `Everlight_ITR8307`).
- Fertigung: `tools/export_jlc.py` schreibt Gerber/BOM/CPL für alle drei Platinen nach `fertigung/`.
- ESP sitzt bei y 32,4 (nicht mittig), sonst stößt er an die Taster.
- **Hauptplatine 4 Lagen** (F.Cu, In1 = GND-Fläche, In2 = Signale, B.Cu). Auf 2 Lagen blieben an der ESP-Vorderkante 7 Verbindungen offen (Display-Bus, I²C, USB und ToF unten liegen dort übereinander). Mehrkosten bei JLC für 15 Stück nur wenige Euro, dafür durchgehende Masse unter ESP und Servo-Leitungen. Platinchen bleiben 2-lagig.
- USB-Kreuzung an J8 (A6/B6, A7/B7) und die CC-Vias sind fest vorverlegt (`usb_fanout()` in `gen_pcb.py`), das kann der Autorouter nicht.
- Routing-Kette: Freerouting → `maze.py` (Gitter-Router) → Aufräumen (DRC-Fehler raus, neu verlegen) → Rip-up (nur übernehmen, wenn danach weniger offen) → Leistungsbahnen verbreitern → GND oben + Vias. Ein Lauf ≈ 30 min.
- Unterseite: ToF unten (U8), Linien-Stecker J9, Testpunkte TP1–8 im Raster unter dem ESP, LED-Widerstände R28–R30 neben dem Passstift.
- **Nachtrag IR (14.12.2026), von Hand statt neu generiert:** Buchsen J5–J7 auf 1×6 getauscht (Pins 2–6 auf den alten Positionen), R19 (XSHUT-Pull-up vorne) saß auf dem neuen Pin 1 von J5 und ist nach (124,8 / 120,1) gewandert, die drei IR-Leitungen und was dabei im Weg lag neu mit `maze.py` verlegt. DRC 0 Fehler, alles verbunden; neu ist eine Courtyard-Warnung C14/J5 (Sperrflächen berühren sich, zwischen den Bauteilen bleiben ca. 0,9 mm). `gen_pcb.py` + Routing-Kette würden ein anderes Layout ergeben. `maze.py` setzt jetzt keine Vias mehr in SMD-Pads und hält die lokale Lochfreiheit (H1: 0,5 mm) ein.
- Antennen-Sperrfläche ab x 54,1 (letzte ESP-Pads enden bei 53,9), auf allen 4 Lagen.

## Offen


1. ~~Servos~~: entschieden, nur die 2 Antriebsservos (13.12.2026).
2. ~~Extras~~: entschieden, Status-LED und Summer kommen drauf.
3. ~~Bodenfreiheit~~: aus CAD, siehe Mechanik. Am echten Roboter einmal nachmessen.
4. ~~Mikrofon~~: entschieden, MP34DT05TR-A (PDM). Bei der Bestellung Lager prüfen, Ersatz wäre analog LMA2718 + MCP6001.
5. Status-LED: Grün und Blau haben Vf 2,8–3,6 V, an 3,3 V also nur wenige mA. Helligkeit am Muster prüfen, sonst Widerstände kleiner.
6. 3,3-V-Regler: LDO reicht bis ca. 3,5 V Akkuspannung. Darunter schaltet der ESP ab (Brownout), was als Tiefentladeschutz okay ist.
7. ~~LCSC-Nummern~~: alle eingetragen und Lager bei JLC geprüft (13.12.2026). Akku XY-S2B-PH-SM4-TB C54582899 (3 099; JST-Original C295747 hat 0), Schalter MSK12C02 C431540 (244 083), Display-Buchse 1×7 2,54 gewinkelt C22438148 (1 161), ToF-Buchse 1×5 1,27 C22438071 (1 367), ToF-Stiftleiste 1×5 1,27 gewinkelt C22438191 (2 470), JST-SH 6P C160405 (58 831), Servo 1×3 C2937625 (783 128). Knapp: Mikrofon C2688664 (222).
8. ~~Footprints~~: `robobuddy-s3.pretty` aus `tools/gen_fp.py` (Mikrofon HCLGA nach ST-Land-Pattern, Taster TS-1187A, Summer MLT-5020, RGB-LED 1615, Kelvin-Shunt). Maße aus den Datenblättern, vor der Bestellung einmal gegen ein echtes Teil halten. RGB-LED: Pads nach dem KiCad-Symbol nummeriert (physisch Pin 1 = Anode = Pad 4).
9. ~~Platinchen~~: Schaltpläne fertig (ToF mit VL53L0X, Linie mit 3× ITR8307).
10. ~~ESP-Footprint~~: `RF_Module:ESP32-S2-MINI-1` passt, KiCad verweist darin selbst auf das S3-MINI-1-Datenblatt (65 Pads, 15,4 × 20,5).
11. **Display-Pinfolge:** J4 Pin 1 (VCC) liegt bei großem y (rechts von vorne gesehen). Am echten Display prüfen, sonst Pinfolge im Schaltplan drehen.
12. **THT-Stifte unten:** J2/J3 (Servo) und J4 (Display) stehen unten ca. 1,5 mm über, unter der Platine sind nur 1,1 mm bis zu den Servos. Stifte bündig kürzen (JLC: „Pin-Länge kürzen“ anfragen) oder von Hand abknipsen.
13. **Oberteil:** braucht ein Lichtfenster über D1/D4 (hinten links) und tiefere Öffnungen für USB-C und Schalter.
14. **ToF-Platinchen Pin 1:** Pin 1 links, von vorne auf den Sensor geschaut; die Buchsen J5–J7 sind passend gedreht. Am ersten Muster prüfen.
15. **JLC-Drehung:** `JLC_ROTATION` stammt vom Powerboard. Neue Teile (ESP, LSM6, Mikrofon, LED, Summer, Taster, ITR8307, Stecker) und alle Teile unten im JLC-Viewer prüfen.
16. **Akkustecker J1** zeigt nach −y (zur rechten Seite des Roboters, von vorne). Kabel-Länge am Muster prüfen.
17. **4 Lagen** statt 2 für die Hauptplatine (siehe Layout). Falls es doch 2 Lagen sein sollen: Display-Bus und I²C neu sortieren oder den ToF unten nach vorne verlegen.
18. **IR-Empfänger:** JLC-Drehung des IRM-H638T im Viewer prüfen (Kuppel zur Oberkante des Platinchens). Oberteil: Löcher für die Kuppeln. Bilder (`layout.png`, `render_*.png`) zeigen noch den Stand ohne IR.
