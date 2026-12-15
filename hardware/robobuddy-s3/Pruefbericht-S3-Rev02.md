# RoboBuddy S3 · Prüfung der Rev. 0.2 Astra

**15. Dezember 2026 · Vor der Serie zuerst die Antriebsströme messen.** Der Entwurf besteht die digitalen Prüfungen. Die größte offene Frage ist, ob Akkustecker, Kabel und Zelle beide Servos auch beim Anfahren versorgen können. Die echten Lastkurven und das Datenblatt der vorgesehenen Zelle fehlen. Es gab keinen Hardwaretest und keine Bestellung.

[Schaltplan](robobuddy-s3.pdf) · [Layout](layout.png) · [Pinbelegung](KONZEPT.md) · [Stückliste für 15 Sets](Bedarf-15-Sets.csv) · [Fertigung](fertigung/) · [Vorherige Prüfung](Pruefbericht-S3-Rev01.md)

## 1 · Was über die nächste Bestellung entscheidet

| Priorität | Befund | Prüfschritt und Entscheidung |
|---|---|---|
| Vor der Musterbestellung | Die [Akkubuchse J1, C54582899](https://jlcpcb.com/partdetail/XYECONN-1x2P_2mm_PH/C54582899) ist mit 2 A angegeben. | Beide echten Servos zusammen am 5-V-Labornetzteil messen. Anlauf, Richtungswechsel und zulässige kurzzeitige Spitzen erfassen. Bei unzureichender Reserve Stecker, Gegenstück und Leitung für die Last auslegen oder den Antrieb hardwareseitig begrenzen. |
| Vor der Musterbestellung | Gleich aussehende Display- und Akkustecker können anders belegt sein. | Am konkreten Display Pin 1 und Versorgung prüfen. J1.1 ist Akku-Plus. Polung des Gegensteckers separat prüfen. Beim Linienkabel alle sechs Kontakte 1:1 durchmessen. |
| Vor der Musterbestellung | Die Bestückungsdaten sind abgeglichen. Drehlagen beim Fertiger, Materialbestand und Nutzenaufteilung sind offen. | JLC-Vorschau beider Seiten und Angebot für die drei Baugruppen prüfen. Bei U12 nur DYD mit Wärmefläche einplanen. |
| Vor Anschluss einer echten Zelle | Zellschutz, Ladestrom, Rückstrom und Verpolschutz sind für den gewählten Akku unbestätigt. | Zunächst strombegrenzten, stromaufnahmefähigen Zellensimulator verwenden. Nur eine spezifizierte 1S-Zelle mit 4,2 V Ladeschluss und passenden Stromgrenzen freigeben. |
| Vor 15 Sets | Aktuelle Firmware ist für den C6 vorgesehen. Versorgung, Sensoren und Funk wurden am S3 noch nicht gemeinsam getestet. | Eigenes S3-Testprogramm und Musterlauf nach Abschnitt 4. Für den Workshop erst nach bestandenem Belastungstest freigeben. |

**Beispiel für die Stromreserve.** Mit 5,06 V am Servoausgang, zusammen 1,5 A Last, 3,3 V am Wandlereingang und angenommenen 85 % Wirkungsgrad ergibt sich 5,06 × 1,5 / (3,3 × 0,85) ≈ **2,71 A**. Die Logik kommt hinzu. Bei angenommenen 0,30 A für die Logik bleiben aus einem 2-A-Budget rechnerisch nur rund **0,94 A für beide Servos zusammen** bei 5,06 V. Das ist eine Abschätzung ohne Reserve. Betriebsstrom und kurze Spitzen separat mit den Herstellergrenzen abgleichen. J1 bleibt im Entwurf bis zur Auswahl des Akkukabels erhalten.

## 2 · Was sich auf der Platine geändert hat

Die Hauptplatine bleibt vierlagig und misst 53,2 × 53,5 mm. Die Leistungspfade sind breit geführt, mit paarweisen Durchkontaktierungen an den Hauptübergängen. In1 dient als Masseebene, In2 führt Signale und Versorgung. Oben und unten liegen Masseflächen mit zusätzlichen Masseverbindungen. Der Antennenbereich ist von Kupfer freigehalten.

| Leiterbahnabschnitt | Rev. 0.1 · Länge / Widerstand | Rev. 0.2 · Länge / Widerstand |
|---|---:|---:|
| Shunt R15.4 → Spule L1.1 | 95,4 mm / 205 mΩ | 35,8 mm / 7,6 mΩ |
| Wandler U6.6 → Servo links J2.2 | 15,4 mm / 19 mΩ | 29,7 mm / 11,1 mΩ |
| Wandler U6.6 → Servo rechts J3.2 | 46,3 mm / 117 mΩ | 52,4 mm / 17,0 mΩ |
| Schalter Q5.3 → Regler U12.1 | 45,6 mm / 104 mΩ | 3,7 mm / 3,3 mΩ |
| Regler U12.5 → ESP U4.3 | 32,9 mm / 82 mΩ | 18,3 mm / 17,2 mΩ |

Bei 2 A sinkt der rechnerische Spannungsabfall von R15 bis L1 von rund **410 auf 15 mV**, die Verlustleistung von 0,82 auf 0,03 W. Die Rechnung summiert pro Abschnitt Länge × spezifischen Widerstand / Kupferquerschnitt. Annahmen bei 20 °C sind 0,01724 Ω·mm²/m, außen 35 µm und innen 17,5 µm Kupfer. Für die Via-Paare zählt die Mitte. Vias, Rückleiter, Bauteile, Zelle und Kontakte fehlen in dieser Rechnung. Der gemeinsame Abschnitt zu J2 und J3 führt die Summe der Ströme. Die Werte sind keine Messung der gesamten Versorgung.

- **Abblockung und Fertigung.** C10 liegt elektrisch rund 3,6 statt 22 mm von L1 entfernt, C18 rund 1,7 statt 33 mm vom 3,3-V-Pin des ESP. C17 und C18 sitzen unten. Die Kollision C14/J5 ist behoben. Alle 15 zuvor in SMD-Flächen liegenden Via-Bohrungen wurden verlegt. Die Servo-Beschriftung folgt der Kontaktfolge Signal, Plus, Masse.
- **USB und Antrieb.** Q11 zieht die Freigabe des TPS61023 bei VBUS auf LOW. R33 trennt den GPIO36 über 1 kΩ vom Schaltknoten, R10 hält die Freigabe beim Start unten. Q12 meldet USB an GPIO48 als LOW. Die Sperre gilt für die Dauer von VBUS. Bleibt GPIO36 HIGH, kann der Wandler nach Abziehen sofort wieder anlaufen. Deshalb muss die Firmware die Anforderung löschen und bis zu einem neuen Befehl gesperrt bleiben.
- **USB-Daten.** D− liegt an GPIO19, D+ an GPIO20. Je 22 Ω an R31/R32 nahe dem Modul, U11 als ESD-Schutz. D+ ohne Lagenwechsel, D− mit zwei Vias nahe der Buchse. Der tatsächliche Lagenaufbau und 90 Ω differentiell sind noch zu prüfen.
- **Akku.** Q10 steuert die Freigabe von Q1/Q7 aus der Spannung am Zellanschluss. R1 zieht die Gates bei fehlender Freigabe zur Source. U3 und U7 haben CE an VOUT für die Rückstromsperre. Zellschutz mit DW01A und zwei FS8205A bleibt erhalten. Der TP4056 mit R4 = 5,1 kΩ ergibt nach dem Datenblatt zu C16581 rund 216 mA. Bei 300 bzw. 500 mAh entspricht das 0,72 bzw. 0,43 C. TEMP liegt an Masse, die Zelltemperatur wird nicht erfasst. Keine unbekannten Altzellen für den Workshop einplanen.
- **Wärme.** U12 ist jetzt ein TLV75733PDYDR mit verlötetem Massepad und zwei nahen Massevias. Laut TI sinkt der Wärmewiderstand gegenüber DBV auf dem Evaluierungsboard von 100,8 auf 60,3 °C/W. Die eigene Platine kann abweichen. Bei 5 V am Eingang fallen bei 300 mA rund 0,51 W und bei 700 mA rund 1,19 W an. Hohe Dauerlast ist kritisch. Bei zu hoher Temperatur einen Schaltregler vorsehen. Bei sinkender Akkuspannung kann der Linearregler 3,3 V nicht mehr halten.
- **Summer.** R27 und R38 teilen die Verlustleistung. Bei zweimal 22 Ω, 12 Ω Wicklung und 5 V dauerhaft EIN ergeben sich rund 89 mA und 175 mW je 250-mW-Widerstand. Toleranzen, Erwärmung und Lautstärke bei 4 kHz am Muster prüfen.

## 3 · Was digital geprüft ist

| KiCad 10.0.9 | Hauptplatine | ToF mit IR | Linie |
|---|---:|---:|---:|
| Größe in mm | 53,2 × 53,5 | 10 × 12,5 | 26 × 14 |
| Kupferlagen | 4 | 2 | 2 |
| Schaltplanfehler / Warnungen | 0 / 2 | 0 / 0 | 0 / 0 |
| Layoutfehler / Warnungen | 0 / 3 | 0 / 1 | 0 / 0 |
| Offene Verbindungen | 0 | 0 | 0 |
| Abweichungen zwischen Schaltplan und Layout | 0 | 0 | 0 |
| Pinzuordnungen einschließlich explizit unbeschalteter Pins | 391 | 30 | 38 |
| Durchkontaktierungen / davon Bohrung auf SMD-Fläche | 271 / 0 | 8 / 0 | 18 / 0 |
| Bestückung oben / unten | 86 / 13 | 2 / 5 | 11 / 3 |
| Gerber-, Bohr- und Auftragsdateien im ZIP | 14 | 12 | 12 |

**Die sechs Warnungen.** U9 hat zwei im Symbol bidirektionale Pins an Masse. Das setzt SA0 auf LOW und legt SDx für den vorgesehenen I²C-Betrieb fest. Vier lokale Footprints unterscheiden sich von der Standardbibliothek. U4 betrifft die Antennen- und Platzierungsfläche, H1 den Passstift, J8 die Buchse am Rand und ToF-J1 den auf die Fertigungszeichnung verschobenen Aufdruck. Vor einem Bibliotheksupdate diese Änderungen vergleichen.

**Wiederholen.** Im Verzeichnis dieser Datei mit KiCad 10, installierten Standardbibliotheken, Python mit pcbnew und NumPy den Befehl `python3 tools/check_revision.py` ausführen. Er prüft die aktiven KiCad-Regeln mit neu gefüllten Flächen, Pad-Netze, Stecker, ausgewählte Schaltungsfunktionen, Bauteilnummern und die Bestellmengen. Der Vergleich mit temporär neu exportierten Dateien umfasst BOM, CPL und alle 38 Archiveinträge, ohne Zeitstempel und Generatorangaben. Die geroutete KiCad-Datei ist der Ausgangspunkt für weitere Änderungen. Das alte Platzierungsskript ist gegen versehentliches Überschreiben der Hauptplatine gesperrt.

## 4 · Prüfplan am ersten Muster

| Reihenfolge | Test | Erwartung für die Freigabe |
|---|---|---|
| 1 · Sichtkontrolle | Vor dem Einschalten Lötstellen, Kurzschlüsse, Polarität, Pin 1, USB-Schirm und Versorgungsnetze prüfen. | Keine Brücken, Bestückung stimmt auf beiden Seiten. Auf dem GC9A01 von vorn mit Lasche unten und Stiften nach hinten von links nach rechts 3V3, GND, SCK, MOSI, DC, CS, RST. |
| 2 · Versorgung | Ohne Servos Akku-Simulation, USB und beide zusammen jeweils mit Schalter AUS und EIN. Ruhestrom, VSYS, 3V3, Ladekurve, Abschaltung und Rückstrom messen. | Nur der vorgesehene Ladepfad lädt. Kein Rückspeisen zum USB-Port. Zellgrenzen eingehalten. Verpolung nur fachkundig mit strombegrenztem Simulator untersuchen, niemals mit echter Zelle. |
| 3 · USB und Boot | Beide Steckerorientierungen, Flashen, BOOT/RESET, Start ohne IR-Modul und mit aktivem Empfänger an GPIO3. VBUS im Betrieb an- und abstecken. | USB stabil, bei VBUS bleibt U6 aus, auch bei HIGH an GPIO36. Keine Rückspeisung über Servo-PWM. Nach Reset, USB-Abzug oder Verbindungsverlust keine Bewegung ohne neuen Befehl. |
| 4 · Sensoren | Beim Start alle vier ToF per XSHUT deaktivieren und einzeln von der gemeinsamen Startadresse 0x29 auf eindeutige Adressen umstellen. INA226 an 0x45 und IMU an 0x6A prüfen. | Wiederholbar nach Reset. Keine Busfehler. Messwerte mit Referenzabständen und externem Strommesser vergleichen. Bei ungültiger Bodenmessung Antrieb stoppen. Kantenerkennung auf gesichertem Prüfstand testen. |
| 5 · Umgebung | Linie auf Schwarz und Weiß mit und ohne IR-Beleuchtung, IR-Empfang mit laufenden ToF, RGB, Display, Mikrofon und Summer prüfen. | Klare Trennung der Messbereiche bei Raum- und Veranstaltungslicht, keine Fehlbefehle. Funk mit angeschlossenem Akku und aktivem Display prüfen. |
| 6 · Last und Wärme | 3V3 direkt am ESP, BAT+ und beide 5-V-Anschlüsse beim gleichzeitigen Anfahren und Richtungswechsel aufzeichnen. Separat USB mit Laden, WLAN und Display bis zur stabilen Temperatur testen. | Kein Reset, keine unerwartete Bewegung, ausreichende Spannungsreserve, alle Strom- und Temperaturgrenzen der konkreten Bauteile eingehalten. Anschließend Laufzeit und Abschaltung bei leerer Zelle ermitteln. |

Die vorhandene C6-Firmware verwendet GPIO19/18 für Servos. Am S3 sind diese Pins für USB D− und den vorderen ToF vorgesehen. Das S3-Programm muss GPIO35/2 für links/rechts verwenden, GPIO36 beim Start auf LOW halten und GPIO48 auswerten. Während USB aktiv ist, auch die PWM-Ausgänge LOW halten. Die Firmware wurde hier nicht portiert. Die Druckmodelle blieben unverändert. Im bisherigen Unterteil fehlen unter anderem Platz für J9 und freie Sicht für U8.

## 5 · Was fünf oder 15 Sets kosten könnten

Ein Set enthält eine Hauptplatine, drei identische ToF-Platinen mit IR und eine Linienplatine. Für 15 Sets sind das **75 Platinen, 2.010 bestückte Bauteile und 53 verschiedene LCSC-Nummern** ohne Reserve. Die folgenden Beträge sind ein Planungsmodell in USD. Nur für neun Artikel liegen Projektpreise vor. Für die anderen 44 gibt es einen pauschalen Ansatz. Die tatsächliche Rechnung kann außerhalb dieser Spanne liegen.

| Kosten in USD | 5 Sets | 15 Sets |
|---|---:|---:|
| Einrichtung und Schablonen für drei beidseitige Standard-Aufträge | 202,62 | 202,62 |
| Bauteilzuführungen, geschätzt | 90,27 | 90,27 |
| Lötstellen und Handarbeit, geschätzt | 15,44 | 32,01 |
| Röntgenprüfung, Beispielszenario | 32,80 | 73,65 |
| Neun Artikel aus der Projektkalkulation à 19,85 USD je Set | 99,25 | 297,75 |
| Weitere 44 Artikel, Annahme 6–10 USD pro Set | 30–50 | 90–150 |
| Leiterplatten, Nutzen und Vorrichtungen, pauschal pro Los | 60–165 | 60–165 |
| **Gesamtes Los, gerundet** | **530–655** | **846–1.011** |
| **Bestückte Platinen je Roboter** | **106–131** | **56–67** |

**Rechenweg.** Nach der [JLCPCB-Preistabelle](https://jlcpcb.com/help/article/pcb-assembly-price) sind je Design 51,12 USD Einrichtung und 16,42 USD Schablonen angesetzt. Die 47 + 6 + 6 Artikel je Auftrag zählen hier einschließlich THT pauschal mit je 1,53 USD. Je Set sind 492 SMD- und 53 THT-Lötstellen mit 0,0016 und 0,0164 USD veranschlagt. Bei zwei Aufträgen kommen je 3,58 USD Handarbeit hinzu. Für Röntgen sind beispielhaft fünf Bauteile pro Hauptplatine und eines pro ToF mit Mengenstaffel je Auftrag eingerechnet. Es fehlt ein verbindliches Angebot einschließlich tatsächlicher Einstufung der Bauteile, Mindestmengen, Zuschlägen und Verfügbarkeit.

**Nicht enthalten** sind Display, Akku, Servos, Kabel, Gehäuse, Versand, Einfuhrabgaben, Steuern, Ausschuss, Nacharbeit und ein zusätzlicher Musterlauf.

**Meine Empfehlung.** Vor dem ersten Auftrag Servostrom und Pinfolgen klären. Dann fünf Hauptplatinen mit einem kleinen Satz Sensorplatinen kalkulieren lassen. Erst nach den Funktionstests über die restlichen Geräte entscheiden. Wer alle drei Designs zweimal fertigen lässt, zahlt nach dieser Rechnung rund 293 USD für Einrichtung, Schablonen und Zuführungen erneut. Deshalb auch ein Angebot für die Sensorplatinen in einem Los einholen. Die vier Lagen der Hauptplatine würde ich beibehalten.

## Datenblätter und Abgleich

- [ESP32-S3-MINI-1](https://documentation.espressif.com/esp32-s3-mini-1_mini-1u_datasheet_en.pdf) · [USB und Beschaltung](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) · [LSM6DS3TR-C, Tabelle 2](https://www.st.com/resource/en/datasheet/lsm6ds3tr-c.pdf)
- [LM66100](https://www.ti.com/lit/ds/symlink/lm66100.pdf) · [TPS61023](https://www.ti.com/lit/ds/symlink/tps61023.pdf) · [TLV757P, Abschnitte 5.4 und 5.5](https://www.ti.com/lit/ds/symlink/tlv757p.pdf) · [U12 bei JLCPCB](https://jlcpcb.com/partdetail/TexasInstruments-TLV75733PDYDR/C22399950)
- [TP4056 für C16581](https://datasheet.lcsc.com/datasheet/pdf/d328ee101cbb1f3719611cd61db479c2.pdf?productCode=C16581) · [Verpolschutz mit Lader, AN-171](https://www.analog.com/en/resources/app-notes/an-171.html) · [Mehrere ToF-Sensoren am selben Bus](https://www.st.com/resource/en/application_note/dm00280486-using-multiple-vl53l0x-in-a-single-design-stmicroelectronics.pdf)
