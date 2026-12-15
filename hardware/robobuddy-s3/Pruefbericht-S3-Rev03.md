# RoboBuddy S3 · Prüfung der Rev. 0.3

**15. Dezember 2026 · IR-Sender und Touch-Lötpads eingebaut, digitale Prüfungen bestanden.** Rev. 0.3 ergänzt drei IR-Sender auf den ToF-Platinchen, zwei Lötpads für Touch-Elektroden und einen I²C-Portexpander für XSHUT. Es gab keinen Hardwaretest, keine Firmware für den S3 und keine Bestellung. Alle offenen Punkte aus dem [Prüfbericht Rev. 0.2](Pruefbericht-S3-Rev02.md) gelten weiter, vor allem die Stromreserve von Akkustecker und Zelle.

[Schaltplan](robobuddy-s3.pdf) · [ToF-Platinchen](tof/robobuddy-s3-tof.pdf) · [Layout](layout.png) · [Pinbelegung](KONZEPT.md) · [Stückliste für 15 Sets](Bedarf-15-Sets.csv) · [Fertigung](fertigung/) · [Auftrag](CLAUDE-HANDOFF-S3-Rev03.md)

## 1 · Was sich geändert hat

| Bereich | Rev. 0.2 | Rev. 0.3 |
|---|---|---|
| ToF-Stecker J5–J7 / ToF-J1 | 1×6, C22438072 / C22438192 | 1×7, C22438073 / C22438193. Pinfolge 1 XSHUT, 2 IR, 3 3V3, 4 GND, 5 SDA, 6 SCL, 7 IR_TX |
| ToF-Platinchen | 10 × 12,5 mm, Empfänger | 13 × 12,5 mm, Empfänger und Sender D1 NTD3528I7, Q1 AO3400A, R2–R4, C4 |
| XSHUT vorne, links, rechts | GPIO18, 37, 1 mit 10 kΩ Pull-up | U13 PCA9536 P0, P1, P2 (0x41), ohne externen Widerstand |
| XSHUT unten | GPIO47 | GPIO47, unverändert |
| IR-Sender vorne, links, rechts | – | GPIO18, 37, 34 (bisherige XSHUT-Leitungen vorne/links weiterverwendet) |
| IR-Empfänger rechts | GPIO3 mit R37 | GPIO26, R37 entfällt |
| Touch links, rechts | – | GPIO1, GPIO3 → R39/R40 470 Ω → Lötpads TP9/TP10 |
| Servo rechts | GPIO2 | GPIO2, unverändert |
| Aufdruck | v0.2 Astra | Rev 0.3 |

Neue Kaufteile: PCA9536DGKR C2649389, NTD3528I7 C7464751, 470 Ω C23179 und die beiden 1×7-Stecker. AO3400A (C20917), 100 Ω, 100 kΩ, 4,7 µF und 100 nF waren schon im Projekt. Weggefallen: R19–R22 (10 kΩ), R37 (100 kΩ) und die 1×6-Stecker.

## 2 · Abweichungen vom Auftrag und Gründe

- **Touch als Lötpads statt fester Kupferflächen.** So gewünscht: Die Elektroden werden später angelötet. Die Pads sitzen hinten rechts an der Schräge, knapp außerhalb der Antennensperrfläche (ca. 0,9 mm). Die Drähte vom Antennenbereich weg führen.
- **Pinfolge der Stecker.** Der Auftrag sah IR_RX … XSHUT, IR_TX vor. Umgesetzt ist XSHUT auf dem neuen Pin 1 und IR_TX auf Pin 7. Die Kontakte IR bis SCL bleiben an ihrer bisherigen Stelle. Die alte XSHUT-Leitung vom ESP trägt jetzt das Sendesignal desselben GPIO. Das spart das Neuverlegen der langen Leitungen nach vorne und links. Alte sechspolige Module dürfen nicht gesteckt werden.
- **PCA9536 statt TCA9534A.** 8 statt 16 Pins, passt an den linken Rand. Vier Ausgänge reichen, weil XSHUT unten direkt an GPIO47 bleibt. Adresse 0x41 ist fest und kollidiert mit keinem anderen Teilnehmer (INA226 0x45, IMU 0x6A, ToF 0x29 und umadressiert).
- **Startzustand.** Der PCA9536 startet mit Eingängen und internen 100-kΩ-Pull-ups, die drei Steck-ToF sind beim Kaltstart also an. Pulldowns würden gegen die internen Pull-ups arbeiten und einen undefinierten Pegel ergeben. Die Firmware setzt zuerst das Ausgangsregister auf 0 und dann die Richtung. Nach einem reinen ESP-Reset behält der Expander seinen Zustand. Die Firmware muss deshalb beim Start alle Sensoren gemeinsam zurücksetzen.
- **Pinplan am ESP.** Servo rechts bleibt auf GPIO2 und Touch rechts geht auf GPIO3. Der rechte IR-Empfänger zieht auf GPIO26. Grund ist die Leitungsführung am dicht belegten ESP. GPIO3 wirkt nur bei gebrannter JTAG-eFuse als Strapping-Pin, GPIO26 ist nur beim N8 ohne PSRAM frei.

## 3 · IR-Sender

Strom je LED: (3,3 V − 1,2…1,5 V) / 100 Ω ≈ **18–21 mA**. Das Datenblatt erlaubt 100 mA dauernd und 300 mA gepulst. Dauer-HIGH ist zulässig. R2 setzt ca. 40 mW um (0603, 100 mW). Alle drei Sender zusammen ziehen höchstens rund 65 mA aus 3V3. Das ist zusätzliche Last für U12, im Sendebetrieb mit 38 kHz und Pausen im Mittel deutlich weniger. Abstrahlwinkel 30°. Die Strahlstärke liegt linear geschätzt bei etwa einem Fünftel der 65 mW/sr bei 100 mA, also im Bereich einer Fernbedienung. Das ist keine Messung. Die Reichweite wurde bewusst nicht erhöht.

Der AO3400A ist bei 2,5 V Gate-Spannung spezifiziert (max. 48 mΩ). R4 100 kΩ hält das Gate bis zum Start der Firmware unten. Ein gemeinsamer GND-Pfad mit dem Empfänger bleibt. Ob der Empfänger die eigene LED sieht, muss am Muster geprüft werden.

## 4 · Was digital geprüft ist

`tools/check_revision.py` mit KiCad 10.0.9 bestanden:

- **ERC:** 0 Fehler. Zwei bekannte Warnungen an U9 (wie Rev. 0.2).
- **DRC** mit neu gefüllten Zonen und Schaltplanabgleich: 0 Fehler, 0 offene Verbindungen, 0 Abweichungen zum Schaltplan. Warnungen nur zu lokal angepassten Footprints: U4, H1, J8, U13 (Pin-1-Dreieck entfernt, lag zu nah am Rand) und ToF-J1.
- **Netzliste:** alle Pads gegen den Schaltplan, LCSC-Felder, keine Via-Bohrung in SMD-Pads. Hauptplatine 400 Pins, 288 Vias. ToF 44 Pins, 20 Vias.
- **Neue Tests:** 7-polige ToF-Verbindung auf beiden Seiten mit fester Pinfolge, Sendepfad R2/D1/Q1/R3/R4 auf dem Platinchen, U13 mit Kanalreihenfolge, beide Touchkanäle bis zum Lötpad, R14 für Servo rechts und die ESP-Pinbelegung aus der Tabelle oben.
- **Selbsttest:** Vertauschte Sender vorne/links in einer Kopie der Netzliste werden erkannt (`Selbsttest: vertauschte IR-Sender erkannt bei J5`).
- **Fertigungsdaten:** BOM und CPL aller drei Platinen stimmen mit dem Export überein. `Bedarf-15-Sets.csv` passt zu den drei Stücklisten (56 LCSC-Nummern, 2265 Teile ohne Reserve).

Behoben beim Prüfen: Der ToF-Generator lud über den Suchpfad das ältere `maze.py` des Powerboards ohne Via-Sperre an SMD-Pads. Dadurch lagen elf Vias in Pads. `gen_sch.py` und `gen_lib.py` hängen den Powerboard-Ordner jetzt hinten an.

## 4b · Bestellprüfung im JLC-Viewer (15.12.2026)

Alle drei Platinen sind mit den endgültigen Dateien bei JLC hochgeladen und Teil für Teil im Viewer geprüft. Gefunden und behoben:

- **Liniensensor:** C81632 ist der ITR8307/S17/**TR8**, ein SMD-Teil mit Knickbeinen (2,7 × 3,4 mm, 4,6 mm über die Beinspitzen). Der KiCad-Footprint war für den bedrahteten ITR8307/S17 mit Fräsausschnitt gedacht. Die Beine hätten das Pad nur 0,2 mm überlappt. Neuer Footprint `Everlight_ITR8307_S17_TR8` (gen_fp.py) ohne Ausschnitt, Linienplatine neu erzeugt. Der Sensor steht jetzt 1,5 mm unter der Platine statt im Ausschnitt.
- **Unterseite:** Für Teile auf der Unterseite braucht JLC den gespiegelten Winkel (180° − KiCad + Korrektur). J9 und Q8 lagen vorher um 180° falsch. `export_jlc.py` rechnet das jetzt.
- **Neue Korrekturen:** NTD3528-IR-LED 180° (Anode sonst auf dem Kathodenpad), 1×7-Winkelstiftleiste ToF 90°, ITR8307 90°, VL53L4CD 180°, dazu die SOT-23-, DYD-, LGA-, SOT-23-6-, VSSOP- und Steckerkorrekturen und die Steckermitte auf der Pinreihe.
- **Summer:** Pads nach Datenblatt auf 3,5 mm Mittenabstand, Leiterbahn und Via angepasst.

Im Warenkorb: Hauptplatine 15, ToF 50/45, Linie 15, jeweils mit „Confirm Production file“ und „Confirm Parts Placement“ ohne automatische Freigabe. JLC wartet also auf eure Freigabe der Fertigungsdaten und der Bestückung.

## 5 · Offen

| Wann | Punkt |
|---|---|
| Nach der Bestellung | In Order History > DFM Analysis die Fertigungsdaten und die Bestückung freigeben (läuft nicht automatisch weiter). |
| Gehäuse | Liniensensor ragt jetzt 1,5 mm unter die Platine, also näher am Boden. Abstand am Muster prüfen. |
| Gehäuse | Pro ToF-Modul ein drittes Loch für die LED im Oberteil. Druckmodelle sind nicht geändert. |
| Muster | IR-Reichweite, Winkel, Eigenblendung, Betrieb neben den ToF-Lasern. Touch mit angelöteten Elektroden durch das Oberteil. Einfluss der Touch-Drähte auf WLAN. |
| Firmware | S3-Testprogramm fehlt (laut Absprache nur Hardware). Startfolge für U13 und GPIO47, RMT für drei TX- und drei RX-Kanäle, Touch-Rohwerte. |
| Weiter aus Rev. 0.2 | Stromreserve J1 und Zelle, Wärme U12 (jetzt bis ca. 65 mA mehr), Displaypolung, Ladepfad. |

## 6 · Befehle

```sh
cd hardware/robobuddy-s3
python3 tools/gen_sch.py && python3 tools/gen_sch_platinchen.py
python3 tools/gen_pcb_platinchen.py tof
python3 tools/export_jlc.py
cd tools && python3 check_revision.py
```

Die Hauptplatine wird nicht neu generiert. Änderungen erfolgen auf `robobuddy-s3.kicad_pcb`.
