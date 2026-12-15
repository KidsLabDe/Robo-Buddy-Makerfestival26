# RoboBuddy S3 – Konzept

Neue Variante neben dem Powerboard für die Kinder (`../powerboard/`). 10–15 Stück, von Gregor gebaut, fertig bestückt. Die Teilnehmer steuern und programmieren nur noch.

**Stand 15.12.2026 · Rev. 0.3 · Musterentwurf mit IR-Sendern und Touch-Lötpads.** [Prüfung Rev. 0.3](Pruefbericht-S3-Rev03.md) · [Prüfung und Kosten Rev. 0.2](Pruefbericht-S3-Rev02.md) · [Schaltplan](robobuddy-s3.pdf) · [Material für 15 Sets](Bedarf-15-Sets.csv). Die Platine ist elektrisch noch nicht am Muster getestet. Die bisherigen 3D-Bilder, Gehäuse und das C6-Programm passen nicht zu dieser Revision. Für Rev. 0.3 gibt es noch keine S3-Firmware.

Grundlage war der [Umsetzungsauftrag](CLAUDE-HANDOFF-S3-Rev03.md). Abweichungen davon stehen im Prüfbericht und unten in der GPIO-Tabelle.

## Ziele

- SMD und durchgesteckte Stecker von JLC bestücken lassen. Von Hand nur noch **stecken**: Display, Servos, Akku, Sensor-Platinchen.
- Keine Ports für eigenes Zubehör mehr (Analog, I²C, Servo 3/4 entfallen). Nur die 2 Antriebsservos.
- ESP direkt auf der Platine: **ESP32-S3-MINI-1-N8** (C2913206).
- Kontur vom Powerboard übernommen, ein Passstift H1 bei (56,5 / 23). Die Bauteile auf der Unterseite benötigen zusätzlichen Platz.

## Was bleibt vom Powerboard

Akku an JST-PH, Verpolschutz, Zellschutz DW01A + FS8205A, INA226, Lader TP4056, Ein/Aus, LM66100, Boost TPS61023 für die Servos. Das S3-Layout und die Änderungen an Verpolschutz und USB-Sperre müssen am Muster geprüft werden.

## Stromversorgung und Ladepfad

Fehler beim früheren Powerboard: LM66100 mit CE an GND sperrt nicht rückwärts. USB-5 V lief über VSYS → LM66100 → Body-Diode des Schalt-FETs Q5 direkt in den Akku, am TP4056 vorbei, auch bei Schalter AUS.

Jetzt:
- USB (VBUS) und Akku gehen je über eine **LM66100 mit CE an VOUT** (ideale Diode, sperrt rückwärts) auf `VSYS_IN`.
- Erst **danach** der Schalter Q5 (`VSYS_IN` → `VSYS`). Seine Body-Diode zeigt von VSYS weg, nie zum Akku.
- **TP4056 hängt nur an VBUS.** Einziger Weg von USB in den Akku ist der Lader (per Netzliste geprüft).
- Lade-LED aus VBUS: leuchtet beim Laden auch bei Schalter AUS.
- Bei USB soll der ESP nur mit eingeschaltetem Schalter laufen. Ladeende und Rückstrom am Muster prüfen.
- Der Boost liegt an BAT+. R10 zieht EN beim Start auf Masse. Q11 sperrt bei VBUS die Freigabe über R33. Q12 meldet USB an GPIO48 (LOW). Q10 steuert die Gate-Freigabe der Verpolschutz-FETs. Für einen 1S-LiPo mit 4,2 V Ladeschluss dimensioniert. R4 ergibt rechnerisch rund 216 mA.

## Neu

| Teil | Zweck | JLC | Preis |
|---|---|---|---|
| ESP32-S3-MINI-1-N8 | MCU, WLAN, BLE, natives USB | C2913206 | 4,70 $ |
| USB-C + ESD-Schutz | Flashen, Laden | | |
| TLV75733PDYDR | LDO 3,3 V mit Massepad | C22399950 | |
| BOOT- und RESET-Taster | | | |
| 3× VL53L0X | Abstand vorne, links, rechts (bis 2 m) | C91199 | 2,55 $ |
| VL53L4CD | Abstand unten, Tischkante (misst ab 1 mm, der Boden ist nur ~27 mm entfernt) | C3178291 | 2,70 $ |
| LSM6DS3TR-C | Lage, Stoß, Drehen | C967633 | 1,32 $ |
| 3× IRM-H638T/TR2 | IR-Empfänger 38 kHz auf den ToF-Platinchen (Ladestation finden, Fernbedienung) | C91447 | 0,25 $ |
| MP34DT05TR-A | PDM-Mikrofon | C2688664 | 1,91 $ |
| 3× ITR8307 | Liniensensor | C81632 | 0,11 $ |
| TJ-S1615SW6TGLCCYRGB-A5 | Status-LED RGB, gemeinsame Anode an 3V3, 3× PWM | C273610 | 0,10 $ |
| MLT-5020 + 2 × 22 Ω + AO3400A + Diode | Summer (magnetisch, 12 Ω, max. 100 mA, PWM 4 kHz) | C94598 | 0,39 $ |
| Buchse gewinkelt 1×7 | Display aufstecken | | |

Die Rechnung setzt **Standard-PCBA** voraus. Die Preise stammen aus der Projektplanung. Verfügbarkeit und Angebot vor der Bestellung prüfen.

## Mechanik des bisherigen Entwurfs

Die Maße und Vorschläge hier dokumentieren die ursprüngliche Planung. Für Rev. 0.2 wurde keine Gehäusepassung vorausgesetzt.

- **Mock-up:** `cad/MF26-RoboBuddy-S3-Mockup.sc`, Bilder `mockup_*.png`. Bauteile als Klötzchen, Lage ungefähr.
- **3D-Bilder (älterer Stand):** `render_*.png` – echte Platinen aus KiCad mit Unterteil, Rad2, Dragwheel2 und Display. ESP, USB-C, Taster, Schalter, Summer, Mikrofon, RGB-LED und Akkubuchse sind Ersatzklötzchen (kein KiCad-3D-Modell); Servos sind Klötzchen; Oberteil nicht gezeigt. Skript: `tools/render3d/`.
- **Display:** Lasche nach unten, Stifte zeigen nach hinten in eine gewinkelte Buchsenleiste oben auf der Platine (x 7,7–16,2). Maße: `cad/MF26-Display-GC9A01.sc`. Unter der Platine geht es nicht, dort liegen die Servos (nur 1,1 mm Luft). Folge: Displaymitte z ≈ 42 statt 35,5, Oberteil vorne ca. 4 mm höher (VorneH ≈ 70). Rahmen nach unten offen, Firmware dreht das Bild um 180°. Die Platine beginnt erst bei x 5,5, die Lasche hängt davor.
- **USB-C** sitzt jetzt direkt auf der Platine, Mitte z ≈ 17,7 statt 27,5: Öffnung im Oberteil tiefer setzen. **Schalter** rückt an der Schräge nach vorne (Platz für den ESP).
- **ESP:** hinten mittig, Antenne an der Hinterkante (dort kein Kupfer).
- **ToF vorne und seitlich:** Der Sensor schaut senkrecht zu seiner Platine. Liegt er auf der Hauptplatine, sieht er nur nach oben. Deshalb je ein kleines **senkrechtes Platinchen** direkt hinter einem Loch in der Wand, gesteckt in eine Buchse auf der Hauptplatine (bei JLC mitgefertigt und bestückt).
- **Seitliche ToF** sitzen hinter den Rädern vorne an den Schrägen (x ≈ 41), parallel zur Schräge: sie schauen 36,5° nach hinten-außen. Auf Sensorhöhe (z ≈ 23,6) reicht das Rad nur bis x ≈ 28, also freie Sicht. USB-C und Schalter sind dafür auf den Schrägen nach hinten gerückt, die RGB-LED (D4) und die Lade-LED (D1) sitzen hinten links neben dem Passstift (x ≈ 54, y ≈ 20).
- **ToF unten:** Auf der Unterseite der Hauptplatine, schaut durch ein Loch in der Bodenplatte.
- **Bodenfreiheit** (aus CAD): Rad Ø 41 mit O-Ring, Achse des Servos ca. 6–7 mm über der Unterkante des Unterteils, also vorne **ca. 13–14 mm** Luft unter dem Unterteil. Hinten hält das Schleifrad (DragH) die Unterkante 12 mm über dem Boden. Die Unterseite der Hauptplatine liegt damit ca. **27 mm** über dem Boden.
- **Liniensensor:** Der ITR8307 sieht nur wenige mm weit. Eigenes Platinchen unter dem Unterteil vorne, Sensoren ca. 3 mm über dem Boden (hängt also ~10 mm unter dem Unterteil). Kabel durch das vorhandene Kabelloch (Ø 7 bei x 6,5 / y 30). **Der JST-SH-Stecker ist ca. 7 × 2,9 mm (Diagonale 7,6): Loch auf ca. 9 mm vergrößern.** Kabel 1:1 (Pin 1 auf Pin 1), also gleichseitig konfektioniert, nicht gekreuzt.
- **Steckverbinder Platinchen (Rev. 0.3):** ToF-Platinchen mit Stiftleiste 1×7 1,27 mm gewinkelt (C22438193), Hauptplatine mit Buchse 1×7 1,27 mm senkrecht (C22438073). Beide THT. Pinfolge: **1 XSHUT, 2 IR (Empfänger), 3 3V3, 4 GND, 5 SDA, 6 SCL, 7 IR_TX (Sender)**. Die Kontakte IR bis SCL liegen an derselben Stelle wie in Rev. 0.2. Der neue Kontakt kam am anderen Ende dazu. Die alte XSHUT-Leitung vom ESP führt jetzt zum Sender (Pin 7), XSHUT kommt vom Portexpander an Pin 1. Alte sechspolige Module nicht stecken: um einen Kontakt versetzt läge 3V3 auf deren Masse.
- **IR-Empfänger** (14.12.2026): je ein IRM-H638T auf allen drei ToF-Platinchen, über dem ToF-Sensor, schaut wie dieser senkrecht aus dem Platinchen (vorne, schräg links und rechts). Kuppel Ø 3 mm, steht 4 mm vor der Platine. Das Oberteil braucht dafür je ein **zweites Loch (ca. Ø 4) über dem ToF-Loch** oder ein gemeinsames Fenster. Gedacht für eine Ladestation mit zwei IR-LEDs, die links und rechts verschiedene Codes senden (wie bei Saugrobotern), und für TV-Fernbedienungen (NEC, RC5). Der ToF-Sensor sendet selbst 940 nm, aber nicht mit 38 kHz moduliert; ob der Empfänger das ignoriert, am Muster prüfen.

## Rev. 0.3: IR-Sender und Touch

**Drei einzeln ansteuerbare IR-Sender.** Jede der drei identischen ToF-Platinen hat neben dem IRM-H638T eine 940-nm-LED NTD3528I7 (C7464751, 30°) mit eigenem Treiber: 3V3 → R2 100 Ω → LED → AO3400A (C20917) → GND. Das Gate hängt über R3 100 Ω an Pin 7, R4 100 kΩ hält es beim Start unten. C4 4,7 µF puffert lokal. Der Empfängerzweig hinter R1/C3 bleibt getrennt. Strom: (3,3 V − 1,2…1,5 V) / 100 Ω ≈ 18–21 mA, weit unter den 100 mA Dauerstrom der LED. Ein versehentliches Dauer-HIGH ist damit zulässig: 3 Sender kosten zusammen höchstens rund 65 mA aus 3V3, R2 setzt je ca. 40 mW um (0603, 100 mW). Der ESP moduliert 38 kHz per RMT. Der Empfängerkanal gibt nur einen groben Richtungshinweis.

**ToF-Platinchen 13 × 12,5 mm** (vorher 10 × 12,5). LED am linken Rand neben dem ToF-Sensor (von vorne gesehen), Treiber auf der Rückseite. Das **Oberteil braucht pro Modul ein drittes Loch** für die LED (Lage siehe `tof/robobuddy-s3-tof.kicad_pcb`, D1), am besten mit einem Steg zwischen LED und Empfänger gegen Eigenblendung.

**Touch als Lötpads.** Statt fester Kupferflächen gibt es zwei Lötpads TP9 (links) und TP10 (rechts), Ø 1 mm, hinten rechts an der Schräge. Daran werden später Drähte zu eigenen Elektroden gelötet, z. B. Kupferfolie innen im Oberteil. R39/R40 (470 Ω) sitzen nahe am ESP. Die Pads liegen knapp neben der Antenne: die Drähte vom Antennenbereich weg führen und kurz halten. Keine Fahrbewegung allein durch Berührung auslösen.

**XSHUT über I²C.** U13 ist ein **PCA9536DGKR** (C2649389, VSSOP-8, Adresse **0x41 fest**) statt des vorgeschlagenen TCA9534A. Er braucht nur 8 statt 16 Pins und passt so an den linken Rand. Für die drei Steckmodule genügen vier Ausgänge. P0 vorne, P1 links, P2 rechts, P3 frei. Der ToF unten behält seine direkte Leitung von GPIO47 (kurzer Weg zu U8). Beim Einschalten sind die PCA9536-Pins Eingänge mit internem 100-kΩ-Pull-up, die drei Steck-ToF sind also zunächst an. Externe Pulldowns würden dagegen arbeiten und sind deshalb weggelassen. Die Firmware schreibt zuerst Ausgang = 0, dann Richtung = Ausgang (Register 1 = 0x00, Register 3 = 0xF8), setzt GPIO47 LOW und gibt die Sensoren danach einzeln zum Umadressieren frei. R19–R22 entfallen.

## GPIO-Belegung der Rev. 0.3

Nach dem Layout gewählt (13.12.2026, angepasst 15.12.2026): Jede Pad-Reihe des ESP bedient die Teile auf ihrer Seite. Nur ESP32-S3-MINI-1-**N8** (ohne PSRAM), sonst ist GPIO26 belegt.

| GPIO | Funktion |
|---|---|
| 0 | BOOT-Taster (Strapping) |
| 1, 3 | Touch links, rechts (Touch-Kanal 1 und 3, über R39/R40 an TP9/TP10). GPIO3 ist Strapping nur bei gebrannter JTAG-eFuse |
| 2, 35 | Servo rechts, links |
| 4 | Summer (PWM über Q9) |
| 5, 6 | Mikrofon PDM CLK, DATA |
| 7 | IR-LEDs der Liniensensoren an |
| 8, 9, 10 | Liniensensor 1–3 (ADC1) |
| 11, 12 | I²C SDA, SCL (INA226 0x45, IMU 0x6A, PCA9536 0x41, 4× ToF) |
| 13, 14, 15, 16, 17 | Display SCK, MOSI, DC, CS, RST |
| 18, 37, 34 | IR-Sender vorne, links, rechts (HIGH = LED an) |
| 47 | XSHUT ToF unten |
| 19, 20 | USB D−, D+ |
| 21 | IMU INT1 |
| 33 | Interrupt ToF unten |
| 36 | DRIVE_REQ über R33, bei USB gesperrt |
| 48 | USB_N, LOW bei VBUS |
| 38, 39, 40 | Status-LED rot, grün, blau (aktiv low) |
| 42, 41, 26 | IR-Empfänger vorne, links, rechts (aktiv low, Pull-up im Empfänger; ohne Modul internen Pull-up einschalten) |
| 43, 44 | UART an Testpunkten |
| frei | 45, 46 (Strapping) nicht belegen: 45 high beim Start schaltet den Flash auf 1,8 V |

**Änderungen gegenüber dem Vorschlag im Auftrag:** Servo rechts bleibt auf GPIO2 und Touch rechts geht auf GPIO3, weil die Servoleitung von Rev. 0.2 sonst neu durch das dichte Feld am ESP gemusst hätte. Der rechte IR-Empfänger zieht dafür von GPIO3 auf GPIO26, R37 entfällt. XSHUT unten bleibt an GPIO47 (siehe oben).

## Idee: Roboter unterhalten sich per Piepsen

Die Roboter schicken sich kurze Nachrichten als Töne. Dafür muss an der Hardware nichts geändert werden, es ist reine Firmware.

- **Senden:** Der Summer MLT-5020 klingt am lautesten um 4 kHz, brauchbar ist er etwa von 3 bis 5 kHz. Darauf passen 4–8 Töne, jeder Ton ist ein Zeichen (FSK, wie Telefon-Wähltöne).
- **Empfangen:** Mikrofon MP34DT05 mit 16 kHz Abtastrate (Töne bis 8 kHz). Der ESP32-S3 erkennt die Töne per Goertzel oder FFT.
- **Tempo:** ca. 10–30 Zeichen/s, reicht für Befehle wie „Hallo“, „folge mir“, „Linie gefunden“.
- **Reichweite:** ruhiger Raum einige Meter, auf dem lauten Festival eher 0,5–1 m.
- **Einschränkung:** Senden und Hören nicht gleichzeitig, also abwechselnd sprechen wie beim Funken.
- **Zuverlässig dazu:** ESP-NOW per Funk (kann der ESP schon). Dann ist das Piepsen vor allem die hörbare Show.

## Layout

Die KiCad-Datei ist der verbindliche Layoutstand. Das ursprüngliche Platzierungsskript für die Hauptplatine enthält keine manuelle Leitungsführung der Rev. 0.2. Änderungen in KiCad auf der gerouteten Datei vornehmen. Bei einem Schaltplan-Update die projektspezifischen Anpassungen an U4, J8 und H1 erhalten.

- Hauptplatine mit vier Lagen. Oben und unten liegen Massefüllungen, In1 ist die Masseebene und In2 führt Signale und Versorgung. Unter der Antenne gilt auf allen vier Lagen ein Kupferverbot. [Layout von oben, In2 und von unten](layout.png).
- Die ToF-Platine mit IR-Empfänger und -Sender misst 13 × 12,5 mm, die Linienplatine 26 × 14 mm. Beide sind zweilagig. Die Buchsen J5–J7 haben sieben Kontakte.
- Rev. 0.3 wurde auf der gerouteten Datei geändert (Skripte und `tools/maze.py`). `tools/gen_pcb.py` bleibt gesperrt. Die ToF-Platine entsteht weiter ganz aus `tools/gen_pcb_platinchen.py`.
- Für den Schaltplan zuerst das Bauteil in den Generatoren ändern. Den Fertigungsstand nach freigegebenen Layoutänderungen mit `python3 tools/export_jlc.py` exportieren. Anschließend `python3 tools/check_revision.py` mit KiCad 10 ausführen.

## Offen

1. ~~Servos~~: entschieden, nur die 2 Antriebsservos (13.12.2026).
2. ~~Extras~~: entschieden, Status-LED und Summer kommen drauf.
3. ~~Bodenfreiheit~~: aus CAD, siehe Mechanik. Am echten Roboter einmal nachmessen.
4. ~~Mikrofon~~: entschieden, MP34DT05TR-A (PDM). Bei der Bestellung Lager prüfen, Ersatz wäre analog LMA2718 + MCP6001.
5. Status-LED: Grün und Blau haben Vf 2,8–3,6 V, an 3,3 V also nur wenige mA. Helligkeit am Muster prüfen, sonst Widerstände kleiner.
6. U12 mit freiliegendem Massepad bei gleichzeitiger Funk- und USB-Last messen. Ein Brownout ersetzt keinen Zellschutz.
7. LCSC-Bestand, Drehlagen und Gehäuse je Auftrag erneut bestätigen, insbesondere U12 (DYD), Q10, J5–J7 und ToF-J1.
8. ~~Footprints~~: `robobuddy-s3.pretty` aus `tools/gen_fp.py` (Mikrofon HCLGA nach ST-Land-Pattern, Taster TS-1187A, Summer MLT-5020, RGB-LED 1615, Kelvin-Shunt). Maße aus den Datenblättern, vor der Bestellung einmal gegen ein echtes Teil halten. RGB-LED: Pads nach dem KiCad-Symbol nummeriert (physisch Pin 1 = Anode = Pad 4).
9. ~~Platinchen~~: Schaltpläne fertig (ToF mit VL53L0X, Linie mit 3× ITR8307).
10. ~~ESP-Footprint~~: `RF_Module:ESP32-S2-MINI-1` passt, KiCad verweist darin selbst auf das S3-MINI-1-Datenblatt (65 Pads, 15,4 × 20,5).
11. **Display-Pinfolge** von vorne bei Lasche unten und Stiften nach hinten prüfen. Von links nach rechts erwartet J4 3V3, GND, SCK, MOSI, DC, CS und RST.
12. **THT-Stifte unten:** J2/J3 (Servo) und J4 (Display) stehen unten ca. 1,5 mm über, unter der Platine sind nur 1,1 mm bis zu den Servos. Stifte bündig kürzen (JLC: „Pin-Länge kürzen“ anfragen) oder von Hand abknipsen.
13. **Oberteil:** braucht ein Lichtfenster über D1/D4 (hinten links) und tiefere Öffnungen für USB-C und Schalter.
14. **ToF-Platinchen Pin 1:** Pin 1 links, von vorne auf den Sensor geschaut; die Buchsen J5–J7 sind passend gedreht. Am ersten Muster prüfen.
15. **JLC-Drehung:** `JLC_ROTATION` stammt vom Powerboard. Neue Teile (ESP, LSM6, Mikrofon, LED, Summer, Taster, ITR8307, Stecker) und alle Teile unten im JLC-Viewer prüfen.
16. **Akkustecker J1** zeigt nach −y (zur rechten Seite des Roboters, von vorne). Kabel-Länge am Muster prüfen.
17. **4 Lagen** statt 2 für die Hauptplatine (siehe Layout). Falls es doch 2 Lagen sein sollen: Display-Bus und I²C neu sortieren oder den ToF unten nach vorne verlegen.
18. **IR-Empfänger:** JLC-Drehung des IRM-H638T im Viewer prüfen (Kuppel zur Oberkante des Platinchens). Oberteil: Löcher für die Kuppeln. 3D-Bilder (`render_*.png`) zeigen noch den Stand ohne IR.
19. **Rev. 0.3, JLC-Viewer:** Drehlage und Polarität der IR-LED D1 (Kathode = kleines Pad 1, Datenblatt-Anode ist das große Pad), AO3400A Q1 und PCA9536 U13 prüfen. Für U13 fehlt die Pin-1-Markierung im Druck (lag zu nah am Rand), Pin 1 ist die Ecke am Platinenrand, die nach hinten zeigt.
20. **Rev. 0.3, Muster:** Reichweite und Eigenblendung der IR-Sender, Touch durch das Oberteil mit nachträglich angelöteten Elektroden, Einfluss der Touch-Drähte auf die Antenne. S3-Firmware fehlt noch.
