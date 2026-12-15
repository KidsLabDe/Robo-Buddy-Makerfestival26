# RoboBuddy S3 · Prüfung vor der Bestellung

**Entscheidung am 14.12.2026 — Noch keine 15 Sets bestellen.** Zuerst Stromversorgung und Lötpads überarbeiten, die Unterseite ins Gehäuse einpassen und die Akkudaten klären. Der neue Stand mit sechs Pins und IR ist in den Fertigungsdaten enthalten.

Geprüft wurde der lokale Arbeitsstand nach 6a72292 mit KiCad 10.0.9. SHA-256-Präfixe der Layouts sind `a6f9f27808ee` (Hauptplatine), `72aa26507024` (ToF) und `05bb4e45c46c` (Linie). Die Prüfung ist eine Analyse der Dateien und Datenblätter. Es gab keinen Test mit realen Bauteilen und keinen Upload zu JLCPCB.

## 1 · Was vor der Fertigung zählt

| Priorität | Befund | Empfohlene Maßnahme |
|---|---|---|
| Hoch | Unter allen elf rückseitigen Bauteilen steht Kunststoff. U8 sieht keinen Boden. | Taschen, Kabelweg und Sichtöffnung konstruieren. Probe mit Platinenattrappe und Steckern einpassen. |
| Hoch | Der Akkustrom zur Spule nimmt einen 95,4 mm langen Umweg. | Shunt und Wandler näher zusammen, Leistungsleitungen zuerst und mit breitem Kupfer verlegen. |
| Hoch | 15 Durchkontaktierungen sitzen in SMD-Pads. | Aus den Lötflächen entfernen oder die Füllung und Kupferabdeckung mit dem Hersteller verbindlich klären. |
| Hoch | Ladestrom, zulässige Last und Verpolschutz bei aktivem USB sind für den konkreten Akku offen. | Zelltyp festlegen und Schutzfunktion vor dem Einsatz labortechnisch prüfen. |
| Hoch | Beim Display widerspricht die Beschreibung der Blickrichtung im Layout. | Pinfolge am echten ARCELI-Modul in Einbaulage abgleichen. |
| Mittel | C14 und J5 verletzen die KiCad-Abstandsregel. USB und Abblockkondensatoren sind ungünstig geroutet. | Beim Überarbeiten der Leistungsleitungen mit korrigieren. |
| Vor Inbetriebnahme | Die vorhandene Firmware ist für den C6. | Eigenes S3-Profil und ein Testprogramm für die Baugruppen erstellen. |

## 2 · Mechanik

![Schnitt durch das vorhandene Unterteil mit den Bauteilen und Lötanschlüssen der Hauptplatine](montage-rev01.svg)

Die Platinenunterseite liegt laut Projekt bei z = 14,5 mm. Die Zeichnung zeigt einen Schnitt 0,01 mm darunter durch `cad/MF26-Roboter-Unterteil.stl`. Zusätzlich wurden senkrechte Schnitte an den Bauteilpositionen und Bohrungen ausgewertet. Das ist eine Platzprüfung auf der Auflageebene. Aus dem Schnitt allein ergibt sich keine passende Taschentiefe.

- **U8** sitzt bei CAD-x 40,5 und y 30 mm. Dort ist von z = 0 bis 14,5 mm Material. Für Sender und Empfänger braucht es ein freies Sichtfeld über die gesamte Wandstärke. Ein enges gerades Loch kann Reflexionen erzeugen. Das Mock-up setzt die Mitte noch auf x = 40 mm.
- **J9** liegt bei x ≈ 35 und y 30 mm. Die Buchse, der eingesteckte Stecker und der Kabelbogen brauchen Platz. Auch der Mittelsteg zwischen den Servos liegt im Kabelweg. Vorne hat die Kabeldurchführung Ø 7 mm. Für den im Konzept geschätzten Stecker mit 7,6 mm Diagonale zunächst Ø 9 mm am Druckmuster testen.
- **Weitere Konflikte** betreffen C20, C21, Q8, R22–R24 und R28–R30. Unter 21 der 35 durchkontaktierten Anschlusspositionen reicht die Auflage ebenfalls bis zur Platine. Das sind J4.4, J5.1 und J5.4–6, alle Pins von J6 und J7 sowie vier USB-Schirmanschlüsse. Bei J2/J3 und den äußeren Displaypins bleiben laut Servomodell nur 1,1 mm. Lötstellen und überstehende Pins mit einplanen.
- **Passstift H1** liegt richtig bei 56,5 / 23 mm. Für die M2-Löcher der Linienplatine bei 6 / 19 und 6 / 41 mm fehlen im vorhandenen Unterteil passende Durchbrüche oder definierte Aufnahmen. Die Abstandshalter sind im Mock-up dargestellt.
- **Oberteil** mit den neuen 10 × 12,5 mm großen ToF-Platinen und den IR-Kuppeln neu prüfen. Die alten Renderbilder und die festen Koordinaten im Render-Skript bilden diese Revision nicht ab. USB, Schalter, LEDs, Displayhöhe, Mikrofon und die seitlichen Sichtfelder im zusammengebauten Zustand prüfen.

## 3 · Versorgung, Ladepfad und Wärme

![Gemessener Leiterbahnweg zwischen R15 und L1 mit Beispielrechnung](strompfad-rev01.svg)

Die Widerstände sind Näherungen aus der Summe der einzelnen Leiterbahnlängen geteilt durch Breite und Kupferdicke. Angesetzt wurden 35 µm außen, 17,5 µm innen und 0,01724 Ω·mm²/m bei 20 °C. Via-, Kontakt-, MOSFET- und Zellwiderstände sowie der Rückweg sind hier nicht eingerechnet. Die Zahlen beschreiben jeweils nur den angegebenen Pfad.

| Pfad | Länge | Näherung | Bedeutung |
|---|---:|---:|---|
| R15.4 → L1.1 | 95,4 mm | 205 mΩ | Bei angenommenen 2 A rund 0,41 V Spannungsabfall und 0,82 W Verlust bei Dauerlast. Davon 38,2 mm mit nur 0,30 mm Breite auf In2. |
| U6.6 → J2.2 | 15,4 mm | 19 mΩ | Kurzer Weg zum linken Servo. |
| U6.6 → J3.2 | 46,3 mm | 117 mΩ | Rechts bei 1 A rund 0,12 V Verlust. Beide Anschlüsse möglichst gleichwertig versorgen. |
| Q5.3 → U12.1 | 45,6 mm | 104 mΩ | Verkleinert die Reserve des 3,3-V-Reglers bei sinkender Zellspannung. |
| U12.5 → U4.3 | 32,9 mm | 82 mΩ | Für kurze Funkstromspitzen lokale Pufferung verbessern. |

**Layout.** C5 ist über rund 51 mm mit dem Eingang von U12 verbunden. C17 und C18 liegen elektrisch etwa 35 und 33 mm vom 3V3-Anschluss des ESP entfernt. C10 erreicht L1 über rund 22 mm. C11 sitzt dagegen mit rund 0,85 mm dicht am Wandlerausgang. C5, C16, C17, C18 und C10 näher an den jeweiligen Verbraucher legen, Massewege kurz halten. Die Route im Bild vor dem restlichen Autorouting festlegen. Als Entwurfsziel für R15 → L1 wären bei 2 A und höchstens 0,1 V Verlust maximal 50 mΩ sinnvoll. Die echten Servoströme entscheiden über das Ziel.

**USB und Akku.** Bei U3 und U7 liegen CE und VOUT zusammen. Das entspricht der Rückstromsperre von TI. Q5 liegt hinter der Zusammenführung. Der frühere direkte Rückweg ist in dieser Netzliste nicht erkennbar. Der Servo-Wandler hängt weiterhin an BAT+. Auch bei USB kann der Akku beim Fahren entladen werden. Der TP4056 sieht die Last am Batterieanschluss. Für den ersten Stand empfehle ich, während des Ladens die Servos abgeschaltet zu lassen. Eine dedizierte VBUS-Erkennung am ESP fehlt. Für eine zuverlässige Verriegelung einen freien GPIO mit geeigneter Pegelanpassung vorsehen.

**Zelle.** Ausgelegt für eine einzelne LiPo-Zelle mit 4,2 V Ladeschluss. R4 = 5,1 kΩ ergibt nach dem Datenblatt zu C16581 mit Faktor 1100 rund **216 mA**. Im Generator stehen 235 mA. Bei 300 mAh wären 216 mA etwa 0,72 C, bei 500 mAh etwa 0,43 C. Beides sind Beispiele. Zulässigen Ladestrom, Entladestrom, Spitzenstrom, Schutzschaltung und JST-Polung nach Datenblatt des konkreten Akkus prüfen. J1.1 ist Plus. TEMP liegt auf Masse, eine Temperaturmessung an der Zelle fehlt. Eine Unterspannungsabschaltung des ESP ist kein definierter Zellschutz. Den DW01A und die beiden parallelen FS8205A auf die tatsächliche Zelle und die Belastbarkeit von Stecker und Kabel abstimmen.

**Verpolung.** Q1 und Q7 sind parallele P-MOSFETs mit Gate über R1 an BATN. Ein aktiver Lader kann bei einer solchen Schaltung selbst die zum Einschalten erforderliche Spannung erzeugen. Ob die gesamte Kombination mit dem Schutz im Minuspfad sicher trennt, ist offen. Die Rückstromsperre U3/U7 löst diesen separaten Fehlerfall nicht. Verpolung nur mit geeigneter strombegrenzter Zellensimulation und fachkundiger Aufsicht untersuchen. Keine echte LiPo-Zelle verpolen oder kurzschließen.

**Wärme.** Für U12 ergeben sich bei 5 V direkt am Reglereingang und 300 mA rund 0,51 W. Bei den im Konzept genannten 700 mA wären es 1,19 W, solange dieser Strom fließt. Eine kurze Spitze ist anders zu bewerten als Dauerlast. Eingebaut bei aktivem WLAN, Display, Sensoren und gleichzeitigem Laden messen. Bei Bedarf Schaltregler vorsehen. Der Strom aus USB umfasst zusätzlich zum System den Lader. Die beiden CC-Widerstände allein bestimmen das verfügbare Strombudget nicht.

**Summer.** 12 Ω Wicklung laut Konzept und 10 Ω an R27 ergeben bei dauerhaft eingeschaltetem Q9 und 5 V rechnerisch 227 mA und 0,52 W an R27. R27 ist mit 0,25 W geplant. Diese Gleichstromrechnung gilt für den Fehlerfall. Den tatsächlichen PWM-Strom bei 4 kHz messen, Dauer-EIN hardwareseitig berücksichtigen und in der Firmware die Tondauer begrenzen.

## 4 · Schaltplan, Bestückung und Fertigung

| Prüfung | Hauptplatine | ToF mit IR | Linie |
|---|---:|---:|---:|
| Platinen pro Auftrag | 15 | 45 | 15 |
| Größe in mm | 53,2 × 53,5 | 10 × 12,5 | 26 × 14 |
| Kupferlagen | 4 | 2 | 2 |
| ERC Fehler / Warnungen | 0 / 2 | 0 / 0 | 0 / 0 |
| DRC Fehler / Warnungen | 1 / 10 | 0 / 0 | 0 / 0 |
| Offene Verbindungen | 0 | 0 | 0 |
| Belegte Pinzuordnungen geprüft | 346 | 28 | 38 |
| Bauteile oben / unten pro Platine | 77 / 11 | 2 / 5 | 11 / 3 |
| Bauteile im Auftrag | 1.320 | 315 | 210 |

KiCad hat die Kupferflächen neu gefüllt und alle Leiterbahnfehler geprüft. Beim separaten Vergleich von Schaltplan und Layout meldet KiCad 262 Abweichungen. Davon entfallen 120 auf Footprint-Bezeichner, 120 auf Felder und 22 auf bewusst unbeschaltete Pins. Der unabhängige Vergleich nach Referenz, Pin und Netz ergab **412 von 412 Übereinstimmungen**. Die Bibliothekszuordnung im Generator sollte erhalten bleiben, damit künftig echte Unterschiede leichter auffallen.

Die zwei ERC-Warnungen betreffen U9.1 und U9.2 an Masse. Die zehn DRC-Warnungen betreffen Masseanschlüsse von J2, R26, C18, J8, R9, U1, J7 und C14. Für J8 und J7 werden auch isolierte Kupferinseln gemeldet. Die Masseverbindungen sind laut DRC durchgängig. An stromführenden Stellen trotzdem die Anbindung verbessern.

**C14/J5.** KiCad wertet die überlappenden Bestückungsfreiräume als Fehler, auch bei einer Prüfung nur auf Fehler. Die gezeichneten Gehäuse haben noch ungefähr 0,8 mm Abstand. Das ist kein nachgewiesener Gehäusekontakt. C14 etwas versetzen und die Abstände mit den tatsächlichen Steckverbindermaßen absichern.

**Vias in Lötpads.** Auf der Hauptplatine liegen 15 unterschiedliche Bohrungsmittelpunkte mit Ø 0,30 mm in SMD-Pads. Betroffen sind C2, C3, C10 (2), C12 (2), C22, J8 (3), Q6, R23, U8, U10 und U11. Doppelt benannte USB-Pads sind nur einmal gezählt. Auf den beiden Zusatzplatinen gab es keine solchen Mittelpunkte. Der Test zählt keine Bohrungen, die ein Pad nur am Rand anschneiden. Die neue Regel in maze.py entfernt vorhandene Bohrungen nicht rückwirkend. Vorzugsweise verschieben. Andernfalls gefüllte und überkupferte Vias einplanen. Einfaches Abdecken mit Lötstoppmaske reicht für diese Stellen nicht.

**Export.** Alle sechs BOM- und CPL-Dateien sind nach erneutem Export aus den Layouts bytegleich. Alle 38 Einträge der drei ZIPs stimmen nach Ausblenden der Zeit- und Versionsangaben überein. Jede Bestückungsreferenz kommt pro Platine genau einmal vor. Die neue ToF-Buchse C22438072 und Stiftleiste C22438192 sind enthalten. Die Fertigungsdaten basieren auf dem manuell angepassten Layout. Das vollständige Neugenerieren über gen_pcb.py kann diese Änderungen überschreiben.

**Vor dem Bezahlen im JLC-Viewer.** Die CPL übernimmt den KiCad-Ursprung. Bei J4 und den ToF-Steckern liegt er auf Pin 1. Bei J4 sind das 7,62 mm bis zur Mitte der Pinreihe, bei J5–J7 und ToF-J1 je 3,175 mm. Prüfen, ob JLC den Versatz korrekt berücksichtigt. Die Stücklisten-Zuordnung ersetzt keine Prüfung von Lötflächen und Drehlagen. Pin 1, Gehäuse und Seite bei U4, U8, U9, U10, U11, beiden Tastern, D4, BZ1, J8 und allen Steckern vergleichen. D4 hat physisch die Anode an Pin 1, im Projekt an Pad 4. Bei ToF-U1 enthält der Export eine Drehkorrektur von 180°. Den IR-Empfänger und alle drei ITR8307 samt Fräsausschnitten separat prüfen. Bei den Schutz-MOSFETs keine ungeprüften Ersatztypen zulassen.

## 5 · Funktion und Firmware

- **ESP32-S3-MINI-1-N8.** Die geprüfte Pinbelegung entspricht dem Modul. GPIO19 ist USB D−, GPIO20 D+. Die Verwendung des S2-Footprintnamens allein belegt keinen Fehler. Die Antennenfläche ist im Layout ausgespart. Die benachbarten LEDs und das Gehäuse lassen wenig seitlichen Platz. WLAN-Reichweite mit eingebautem Akku testen.
- **USB.** D+ hat zwei Vias, D− vier. D− verläuft über rund 16,7 mm auf In2, während D+ auf den Außenlagen bleibt. Die Leitungen bilden kein durchgängig paralleles Paar. Espressif empfiehlt 90 Ω differentiell und 22/33 Ω Serienwiderstände nahe dem Controller. Letztere fehlen. Beim Überarbeiten gepaart mit durchgängiger Referenzfläche führen. Flashen in beiden Steckerlagen testen.
- **ARCELI GC9A01, 1,28 Zoll.** Blick von vorn auf das Gesicht, Lasche unten, Stifte nach hinten. J4 erwartet von links nach rechts **3V3 · GND · SCK · MOSI · DC · CS · RST**. Auf dem Display heißen SCK und MOSI oft SCL und SDA. In KiCad liegt Pin 1 bei X = 137,62 mm, Pin 7 bei 122,38 mm. Von der frontseitigen Platinenkante aus betrachtet ist Pin 1 links. Die Angabe „rechts“ im Konzept ist widersprüchlich. Der Produktname allein belegt die Reihenfolge nicht. Ein Foto mit lesbarer Beschriftung in Einbaulage klärt das vor der Bestellung. Bilddrehung in der Firmware kann eine vertauschte Versorgung nicht beheben.
- **ToF und IR.** Die drei Stecker haben durchgängig IR, 3V3, GND, SDA, SCL, XSHUT. Der IRM-H638T ist für 3,3 V geeignet. GPIO3 rechts ist ein Strapping-Pin für die JTAG-Auswahl. Bei Standard-eFuses wird er dafür ignoriert. Ohne gestecktes Modul einen definierten Ruhepegel vorsehen. Alle vier ToF-Sensoren über XSHUT zunächst deaktivieren, einzeln freigeben und unterschiedliche I²C-Adressen setzen. Auch bei Reset wiederholen. INA226 an 0x45 und IMU an 0x6A prüfen. IR-Empfang mit laufenden ToF-Sensoren und unter Veranstaltungslicht testen.
- **Linie.** J9 und J1 der Zusatzplatine entsprechen einander bei 1:1-Kabel. Pin 1 und Pin 6 vor Anschluss durchmessen. Messwerte an GPIO8–10 bei ein- und ausgeschalteten IR-LEDs sowie Schwarz/Weiß vergleichen. Bodenabstand mechanisch kalibrieren.
- **Firmware.** Das vorhandene PlatformIO-Ziel ist ein ESP32-C6. Die bisherigen Servo-Pins 19/18 würden beim S3 USB D− und den vorderen ToF betreffen. Eigenes S3-Ziel anlegen. Servos links/rechts 35/2, Freigabe 36 zunächst LOW, SPI 13–17, I²C 11/12, IR links/vorn/rechts 41/42/3. Display-Drehung um 180° prüfen. Bei Sensorausfall, Neustart und Verbindungsabbruch Antrieb sicher stoppen.

## 6 · Kosten für 15 Sets

Historischer Bedarf für alle 51 Artikel in `Bedarf-15-Sets.csv` aus Commit `5e87163` · 1.845 Bestückungen ohne Reserve. Leere Preisfelder bedeuten unbekannt. Die Datei ist eine Einkaufshilfe und keine Ersatz-BOM für JLC.

**Budgetansatz rund 800–950 USD für die 75 bestückten Platinen, etwa 53–63 USD je Set.** Das ist eine Modellrechnung ohne verbindliches Angebot. Ohne Versand, Einfuhrabgaben, Steuer, Musterlauf, Display, Servos, Akku, Kabel und Gehäuse. Die Annahmen sind für drei getrennte, beidseitige Standard-PCBA-Aufträge gerechnet.

| Posten | USD | Grundlage |
|---|---:|---|
| Neun im Konzept bepreiste Artikel | 297,75 | 19,85 USD je Set, darunter 114,75 USD für 45 VL53L0X |
| Vergleichswert für die gemeinsame Versorgungselektronik | 51,15 | Historischer Materialpreis des Powerboards laut Projekt, 34,10 USD für 10. Nur Näherung. |
| Einrichtung und Schablonen | 202,62 | 3 × (51,12 + 16,42) laut JLC |
| Bauteilzuführungen | 87,21 | 45 + 6 + 6 Typen je Auftrag zu 1,53 USD. THT und mehrfache Zuführungen können abweichen. |
| Bestückung und Handlöten | ca. 30 | Grob nach Padanzahl, 735 THT-Pins und zwei Aufträgen mit Handarbeit |
| Beispiel Röntgenprüfung | ca. 66 | Falls 45 ToF-Bauteile zu 0,82 USD und 60 Hauptplatinenbauteile zu 0,49 USD berechnet werden |
| Übrige Elektronik, Stecker | 30–60 | Budgetreserve von 2–4 USD je Set |
| Leiterplatten, Nutzen und Vorrichtungen | 30–150 | Budgetreserve ohne Lieferantenangebot |

JLC nennt für Standard-PCBA 70 × 70 mm als Mindest-Verarbeitungsformat. Alle drei einzelnen Platinen sind kleiner. Die 10-mm-Grenze bezieht sich bei JLC auf Economic-PCBA. Fertigungsnutzen mit Rand, Passermarken und Platz für die überstehenden Winkelstifte bestätigen lassen. Die tatsächliche Liefermenge je Nutzen, die Prüfungskosten, der aktuelle Bestand und mögliche Zuschläge für gefüllte Vias müssen im Angebot geklärt werden. Die Reserven sind keine garantierten Obergrenzen.

**Sparoption.** Bei den 45 ToF-Platinen prüfen, ob sich die vier rückseitigen Passivteile ohne verschlechterte Abblockung auf die Sensorseite verschieben lassen. Falls dadurch einseitige SMT-Bestückung möglich wird, sinken Einrichtung und Schablone um 33,77 USD. Die THT-Leiste auf der Rückseite vorher mit JLC klären. Eine Einsparung durch zwei Kupferlagen auf der Hauptplatine würde ich bei diesem Layout nicht priorisieren.

## 7 · Freigabe am Muster

1. **Vor der Musterbestellung** Displayfoto, Servo-Typ und Zellendaten abgleichen. Stromwege, Abblockung, Vias und mechanische Konflikte beheben. ERC, DRC, Netz- und Exportvergleich wiederholen. Pro Platine die Bestückungsansicht freigeben.
2. **Mechanische Probe** mit überarbeiteter Bodenplatte und Gehäuse. Alle Stecker, Kabelradien, Servoabstände, Fenster und Bedienelemente einpassen. Kein Druck auf Lötstellen oder LiPo.
3. **Elektrischer Start** mit strombegrenzter Versorgung und Zellensimulator. Ohne Servos zuerst 3V3, USB, Reset und Boot testen. Akku allein, USB allein und beide Quellen jeweils bei Schalter AUS und EIN prüfen. Ladestrom und Ladeende, Rückspeisung und Temperatur protokollieren. Erst danach die freigegebene Zelle einsetzen.
4. **Lasttest** mit beiden realen Servos, WLAN und Display. Bei vollem und niedrigem Akkustand Stromspitzen und Spannung an R15, L1, U12, ESP und beiden Servoanschlüssen messen. Kein Reset, keine ungewollte Bewegung und keine unzulässige Erwärmung.
5. **Funktionstest** mit allen Sensoren, Mikrofon, Summer und RGB-LED. Tischkantenerkennung über gesicherter Fläche bei verschiedenen Untergründen und Lichtbedingungen prüfen. Bei fehlender Messung anhalten.
6. **Bestellstrategie** nach der Überarbeitung 3–5 Hauptplatinen als Muster, wenn JLC das wirtschaftlich anbietet. Da zwei Aufträge doppelte Einrichtung verursachen können, für die kleinen Sensorplatinen die Kosten für Muster und Gesamtlos vergleichen. Bei 15 benötigten Geräten bedeutet jede defekte Platine ohne Reserve ein unvollständiges Set.

## Quellen zur Nachprüfung

- [Espressif S3-MINI-1, Pinbelegung und Boot](https://documentation.espressif.com/esp32-s3-mini-1_mini-1u_datasheet_en.pdf) · [Layout und Antenne](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html) · [USB-Beschaltung](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)
- [TI LM66100](https://www.ti.com/lit/ds/symlink/lm66100.pdf) · [TI TLV757P](https://www.ti.com/lit/ds/symlink/tlv757p.pdf) · [TI TPS61023](https://www.ti.com/lit/ds/symlink/tps61023.pdf) · [TI INA226](https://www.ti.com/lit/ds/symlink/ina226.pdf)
- [TP4056 für C16581, Ladestrom](https://datasheet.lcsc.com/datasheet/pdf/d328ee101cbb1f3719611cd61db479c2.pdf?productCode=C16581) · [Analog Devices AN-171, Verpolschutz bei aktivem Lader](https://www.analog.com/en/resources/app-notes/an-171.html)
- [ST VL53L0X](https://www.st.com/resource/datasheet/vl53l0x.pdf) · [ST VL53L4CD](https://www.st.com/resource/en/datasheet/dm00818320.pdf) · [ST mehrere ToF-Sensoren](https://www.st.com/resource/en/application_note/dm00280486-using-multiple-vl53l0x-in-a-single-design-stmicroelectronics.pdf) · [Everlight IRM-H638T](https://files.waveshare.com/upload/c/c0/IRM-H638T-TR2.pdf) · [Everlight ITR8307](https://www.everlighteurope.com/custom/files/datasheets/DRX-0000322.pdf)
- [JLCPCB Preise](https://jlcpcb.com/help/article/pcb-assembly-price) · [Bestückungsformate](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) · [Via-Abdeckung](https://jlcpcb.com/de/help/article/pcb-via-covering) · [Kupferdicken](https://jlcpcb.com/de/help/article/jlcpcb-copper-weight)
