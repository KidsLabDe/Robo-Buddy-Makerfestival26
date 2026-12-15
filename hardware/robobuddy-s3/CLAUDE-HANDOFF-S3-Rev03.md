# RoboBuddy S3 · Auftrag für Claude Code · Rev. 0.3

**Implementiere drei einzeln ansteuerbare IR-Sender und zwei kapazitive Berührungsflächen.** Erstelle einen gerouteten KiCad-Entwurf mit konsistenten Schaltplänen, überprüfbaren Fertigungsdaten und einem kleinen S3-Funktionstest. Arbeite lokal. Keine Bestellung, kein Upload, kein Push. Druckmodelle unverändert lassen. Weitere Kantensensoren, Radencoder, Kompass und Helligkeitssensor gehören nicht zu diesem Auftrag.

## 1 · Richtigen Stand öffnen

Starte im Git-Repository mit Branch `Astra-Vorschlag` und dem Hardwarestand `edde7f4` in seiner Historie. Der nachfolgende Dokumentationscommit enthält diese Übergabe. Im ursprünglichen Arbeitsordner liegt die richtige Kopie unter `Astra-Arbeit/`. Das übergeordnete Repository enthält den älteren Stand. Für einen anderen Rechner das vollständige Bundle mit folgendem Befehl in ein neues Verzeichnis klonen.

```sh
git clone -b Astra-Vorschlag Astra-Vorschlag-Handoff.bundle RoboBuddy-S3
cd RoboBuddy-S3
```

In der gewählten Arbeitskopie zuerst prüfen und einen neuen Entwicklungsbranch anlegen. Bestehende Änderungen erhalten.

```sh
git status --short --branch
git merge-base --is-ancestor edde7f4 HEAD
git switch -c s3-rev03-ir-touch
cd hardware/robobuddy-s3
python3 tools/check_revision.py
```

Lies [Konzept](KONZEPT.md), [Prüfbericht](Pruefbericht-S3-Rev02.md), [Schaltplan](robobuddy-s3.pdf) und [Stückliste](Bedarf-15-Sets.csv). Ausgangsbefund mit KiCad 10.0.9 sind null ERC- und DRC-Fehler, null offene Verbindungen, zwei ERC-Warnungen an U9 und vier lokale Footprint-Abweichungen an U4, H1, J8 und ToF-J1. Prüfe neue Warnungen einzeln. Der frühere Powerboard-Entwurf und die C6-Pinbelegung sind keine Vorlage für die S3-Verdrahtung.

## 2 · Ziele und Pinplan

Die zwei Funktionen sind gesetzt. Die folgende Zuordnung ist ein Entwurf. Prüfe vor dem Routen Pinout, Verfügbarkeit, Einschaltpegel, Bibliotheken und Platz. Dokumentiere begründete Änderungen in Konzept, Firmware und automatischem Test gemeinsam.

| Signal | Rev. 0.2 | Vorschlag Rev. 0.3 |
|---|---|---|
| XSHUT vorne, links, rechts, unten | GPIO18, 37, 1, 47 | U13 P0, P1, P2, P3 in dieser Reihenfolge |
| TOUCH_L, TOUCH_R | fehlt | GPIO1 und GPIO2, Modulpads 5 und 6 |
| SERVO_R vor R14 | GPIO2 | GPIO47, Modulpad 27 |
| IR_TX_V, IR_TX_L, IR_TX_R | fehlt | GPIO18, 37, 34, Modulpads 22, 33, 29 |
| IR_V, IR_L, IR_R als Eingänge | GPIO42, 41, 3 | unverändert, R37 für GPIO3 erhalten |
| I²C SDA, SCL | GPIO11, 12 | unverändert, U13 zusätzlich am Bus |

GPIO35 Servo links, GPIO36 DRIVE_REQ, GPIO48 USB_N, GPIO19/20 USB, GPIO43/44 UART und alle übrigen Funktionen erhalten. GPIO0/3/45/46 nicht neu belasten. GPIO26 bleibt Reserve. Ausschließlich das ESP32-S3-MINI-1-N8 ohne PSRAM zugrunde legen. In der alten Firmware liegen die C6-Servos auf 19/18. Diese Belegung ist für den S3 falsch.

**U13 als Vorschlag.** TCA9534A an 3V3 mit 100 nF nahe VCC, A2/A1/A0 an GND, 7-Bit-Adresse 0x38. Die A-Variante beachten. SDA/SCL nutzen R17/R18. Busanstiegszeit mit vollständigem Ausbau prüfen. P4–P7 definiert beschalten bzw. konfigurieren. INT kann bei reiner Ausgangsnutzung unbeschaltet bleiben und ist dann als NC zu markieren. Die Bauteilnummer und den passenden Footprint beim Fertiger verifizieren.

**Startzustand.** R19–R22 sind bisher 10-kΩ-Pull-ups. Für die XSHUT-Ausgänge bevorzugt Pulldowns vorsehen, damit alle vier Sensoren beim Kaltstart aus bleiben. Gegen die Datenblätter beider Sensortypen und eventuelle weitere Pull-ups prüfen. Beim Start zuerst das Ausgangsregister auf LOW setzen, dann P0–P3 als Ausgänge konfigurieren. Auch nach einem reinen ESP-Reset alle vier Sensoren gemeinsam zurücksetzen. Erst danach die Sensoren einzeln aktivieren und von 0x29 auf z. B. 0x30–0x33 umadressieren. INA226 bleibt auf 0x45 und die IMU auf 0x6A. Bei fehlendem Expander, Busfehler oder ungültiger Bodenmessung bleibt der Antrieb gesperrt.

## 3 · IR-Hardware und Protokoll

- Drei identische ToF-Platinen behalten. J5 vorne, J6 links und J7 rechts samt ToF-J1 auf zueinander passende 1×7-Steckverbinder erweitern. Pins 1–6 möglichst in bisheriger Lage erhalten. Reihenfolge ab Pin 1 ist IR_RX, 3V3, GND, SDA, SCL, XSHUT, IR_TX. Benennung des bisherigen RX-Netzes darf bleiben. Pin 1 und TX deutlich markieren. Prüfen, ob ein altes Modul versetzt gesteckt werden könnte. Verpol- und Versatzschutz bei der Auswahl berücksichtigen.
- Je Modul eine nach außen gerichtete 940-nm-IR-LED mit 3V3 → Vorwiderstand → LED → N-MOSFET → GND. Ansteuerung über Pin 7 mit Gate-Serienwiderstand und Gate-Pulldown. MOSFET mit spezifiziertem Einschaltwiderstand bei höchstens 2,5 V Gate-Spannung auswählen. Eigene lokale Pufferung vorsehen. Den Sender direkt aus 3V3 speisen, den gefilterten Empfängerzweig hinter R1 und C3 getrennt lassen.
- Mit rund 15–20 mA als erstem Entwurfswert beginnen. Widerstand aus maximaler Versorgung, minimaler LED-Flussspannung, Bauteiltoleranzen und zulässigem Dauerstrom bestimmen. Auch versehentliches Dauer-HIGH muss zulässig sein. Bauteile, Abstrahlwinkel, Strom- und Wärmebudget sowie optische Sicherheit dokumentieren. Keine ungeprüfte Leistungssteigerung für mehr Reichweite.
- LED, IRM-H638T und VL53L0X so platzieren, dass die Sichtfelder frei bleiben. Optische Trennung und Test auf Eigenblendung vorsehen. Die bisherige Platine misst 10 × 12,5 mm. Bei Platzbedarf vergrößern und neue Maße dokumentieren. Die drei Module müssen auch mit dem längeren Stecker auf die Hauptplatine passen.
- 38-kHz-Träger per ESP-RMT mit kurzen Bursts und Pausen nach Empfängerdatenblatt. Für den ersten Test pro Richtung nacheinander eine bekannte Kennung senden, z. B. als NEC-Testframe. Während eigener Sendung empfangene Echos ausblenden und Erholzeit messen. Gegenstelle protokolliert Kennung, Empfängerkanal und Fehlerrate. Timing-Ressourcen für drei TX- und drei RX-Kanäle zusammen mit den anderen Peripherien prüfen.
- Sichtkontakt, schräge Winkel, Reflexionen, mehrere Roboter und gleichzeitigen ToF-Betrieb testen. Die seitlichen Sensoren schauen bislang etwa 36,5° nach hinten außen. Für Roboter, die einander folgen sollen, vor dem Layout die Abdeckung vorne prüfen. Ein digitaler IR-Empfänger liefert keine genaue Peilung oder Entfernung.

## 4 · Touchflächen

- Zwei getrennte Kupferflächen auf der Oberseite, links und rechts unter einer zugänglichen isolierenden Abdeckung. Als Startwert etwa 10–12 mm Durchmesser je Elektrode. Lötstoppmaske geschlossen lassen, keine Pastenöffnung. Keine Durchkontaktierungen in den Elektroden. Keine alte Servo- oder XSHUT-Beschaltung an GPIO1/2 behalten.
- Je Kanal Platz für einen Serienwiderstand nahe am ESP vorsehen. Elektroden, Abstand zu Masse, Rückseitenkupfer und Leitungsführung nach Espressifs Touch-Empfehlungen auslegen. Kurze getrennte Leitungen abseits von Spule, Servo-Versorgung, IR-Treiber, USB, SPI, Antenne und Schaltknoten. Die Masseebene unter schnellen Signalen erhalten. Wenn das Display beide Flächen verdecken würde, separate passive Elektroden über kurze Anschlüsse prüfen.
- Rohwerte auf beiden Kanälen loggen. Grundwert ohne Berührung bestimmen, langsame Drift nur im Ruhezustand nachführen, Hysterese und Entprellung vorsehen. Ereignisse für links, rechts, beide, langes Halten und Reihenfolge ausgeben. Berührung darf allein keinen Fahrbefehl auslösen. Ohne angeschlossene Servos testen, anschließend mit laufenden Servos, WLAN, USB, IR und Display. Unterschiedliche Kunststoffdicken am Prüfstand vergleichen.

## 5 · Umsetzung im Projekt

1. **Schaltung.** Hauptplatine in `tools/gen_sch.py` und ToF in `tools/gen_sch_platinchen.py` ändern. Ggf. `tools/gen_fp.py`, `tools/gen_lib.py` und die Projektbibliotheken ergänzen. Alle neuen Kaufteile mit geprüften LCSC-Nummern, Werten und Gehäusen versehen. Bei Änderungen der Reihenfolge die Zuordnung zwischen Symbol und Footprint prüfen.
2. **Layout.** Auf der gerouteten Datei `robobuddy-s3.kicad_pcb` weiterarbeiten. Das historische `tools/gen_pcb.py` kennt die manuelle Leistungsverdrahtung nicht. Seine Sperre erhalten. ToF-Platzierung in `tools/gen_pcb_platinchen.py` nachziehen. Beide betroffenen Platinen vollständig routen. Vier Lagen auf der Hauptplatine, kurze und breite Leistungspfade und paarweise Lastvias erhalten. Kein Kupfer unter der Antenne, keine Via-Bohrungen in SMD-Pads. Das Linienmodul bleibt funktional unverändert.
3. **Versorgung.** Änderungen aus Rev. 0.2 erhalten, insbesondere Q10 für Verpolschutz, USB-Sperre Q11, USB-Meldung Q12, U12 mit DYD-Wärmefläche, USB-Serienwiderstände und Summerwiderstände. Strombedarf mit drei Sendern, Display und WLAN neu bilanzieren. Das alte Problem bleibt offen. J1 ist mit 2 A angegeben. 1,5 A Servolast bei 5,06 V würden bei 3,3 V und 85 % Wirkungsgrad rund 2,71 A vor der Logik erfordern. Reale Anlaufströme und Akkudaten vor Freigabe prüfen. Keine pauschale Akku-Freigabe. Der Lader ist für 1S mit 4,2 V Ladeschluss und rechnerisch 216 mA ausgelegt, ohne Zelltemperaturmessung.
4. **Software.** Separates S3-Testziel anlegen, bestehendes C6-Ziel lauffähig lassen. Verwendetes Framework und verfügbare Touch- und RMT-Unterstützung prüfen. Pinbelegung zentral halten. USB_N ist aktiv LOW. GPIO36 und beide Servo-PWM-Ausgänge während Boot, USB-Betrieb und bei Fehlern auf LOW halten. USB-Abziehen darf keinen Wiederanlauf auslösen. Neuer ausdrücklicher Fahrbefehl erforderlich. Sensorstart, I²C-Scan, IR-Senderwahl, Empfang und Touch-Rohwerte über die Konsole testbar machen. Spielideen sind spätere Anwendungen.
5. **Prüfungen.** In `tools/check_revision.py` zuerst die bisher sechs Pins in der ToF-Prüfung auf sieben erweitern. J9 zur Linienplatine bleibt sechspolig. Die alten direkten U4-XSHUT-Verbindungen und SERVO_R ersetzen. Neue Tests für U13 samt Adresse und Kanalreihenfolge, beide Touchkanäle bis zur Elektrode, R14, drei unabhängige TX-Pfade, RX-Zuordnung und Gate-Pulldowns ergänzen. Bestehende Schutz-, USB-, Netzlisten- und Fertigungstests erhalten. Testweise eine vertauschte TX-Zuordnung in einer temporären Kopie simulieren und zeigen, dass der Test fehlschlägt.
6. **Fertigungsstand.** Schaltplan-PDFs, Layoutübersicht und Revisionsaufdruck aktualisieren. Mit `python3 tools/export_jlc.py` Gerber, Bohrungen, BOM und CPL erzeugen. Danach `Bedarf-15-Sets.csv` aus den drei Stücklisten neu abgleichen und `python3 tools/check_revision.py` ausführen. Die siebenpoligen Stecker, LED-Polarität und Drehlagen auf beiden Seiten besonders prüfen. Für fünf und 15 Sets Kosten mit und ohne Erweiterungen vergleichen. Pro 15 Sets sind 45 IR-Treiber samt LEDs, 45 Steckerpaare und 15 Expander zu berücksichtigen. Neue Stecker ersetzen die alten. Unbekannte Preise ausdrücklich ausweisen.
7. **Abgabe.** Konzept, GPIO-Tabelle und Prüfbericht auf Rev. 0.3 bringen. Die Ergebnisse von ERC, DRC, Netzlistenvergleich, beiden Firmware-Builds und offenen Mustertests getrennt dokumentieren. Lokale Commits für Schaltung, Layout, Software und Prüfergebnisse anlegen. Mit einer kurzen Liste der Änderungen, Kosten, offenen Risiken und exakten Testbefehle abschließen.

## 6 · Abnahme am Muster

Die folgenden Zahlen sind vorgeschlagene Testziele, keine bereits erreichten Messwerte.

| Test | Ziel und Protokoll |
|---|---|
| Einschalten, Reset, USB-Wechsel | Zehn Wiederholungen, keine ungewollte Bewegung oder Dauersendung. Vier ToF-Adressen nach jedem Start. Fehlenden Expander und fehlendes ToF-Modul separat testen. |
| Zwei RoboBuddys | Pro Richtung und Distanz 100 Pakete bei 20 cm, 50 cm und 1 m mit Sichtkontakt. Bei 50 cm mindestens 95 korrekt dekodierte Pakete als erstes Ziel. Fremdlicht, Winkel und falsche Zuordnungen protokollieren. |
| Gleichzeitiger Betrieb | ToF, IR, Mikrofon, Display, Linie und WLAN aktiv. Keine selbst ausgelösten Befehle. Messausfälle und Versorgungsminimum gegenüber ausgeschalteten Sendern vergleichen. |
| Touch | Je 20 Betätigungen links, rechts und gemeinsam, mindestens 19 korrekt pro Fall. Zehn Minuten ohne Berührung unter wechselnder Last ohne Fehlauslösung. Dicke der Abdeckung und Messwerte festhalten. |
| Fertigungsfreigabe | Null ERC- und DRC-Fehler, keine offenen Netze, Warnungen bewertet. Alle Prüfungen aus dem Rev.-0.2-Bericht zu Akku, Wärme, Last, Displaypolung und Sensorik weiterhin durchführen. Fehlende Hardwaretests als offen markieren. |

## Referenzen

[ESP32-S3-MINI-1, Tabelle der Modulpins](https://documentation.espressif.com/esp32-s3-mini-1_mini-1u_datasheet_en.pdf) · [Touch-Layout von Espressif](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html) · [ESP-IDF RMT](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/rmt.html) · [TI TCA9534A, Adressen und Register](https://www.ti.com/lit/ds/symlink/tca9534a.pdf) · [Everlight IRM-H638T/TR2](https://files.waveshare.com/upload/c/c0/IRM-H638T-TR2.pdf)
