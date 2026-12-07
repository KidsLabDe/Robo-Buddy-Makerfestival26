# Zubehör für den Robo-Buddy

Ohren, Brillen, Hörner, Anhängerkupplung: Zubehör wird über ein
LEGO®-Technic-Kreuzloch am Roboter befestigt. Am einfachsten verbindet
eine echte LEGO-Kreuzachse (z. B. 3L) Roboter und Zubehör, beide haben
dann ein Kreuzloch. Alternativ bekommt das Zubehör einen gedruckten
Kreuzzapfen.

## Dateien

| Datei | Wozu |
|---|---|
| `MF26-Kreuz-Testdruck.stl` | Einmal drucken, um die Passung für euren Drucker zu finden (siehe unten) |
| `MF26-Vorlage-Kreuzloch.stl` | Tinkercad-Vorlage: Kreuzloch für das eigene Zubehör |
| `MF26-Vorlage-Kreuzzapfen.stl` | Tinkercad-Vorlage: gedruckter Kreuzzapfen |
| `MF26-Zubehoer-Kit.sc` | SolidCraft-Datei mit allem; Maße als Parameter (`Spiel`, `Untermass`) |
| `MF26-Beispiel-Hasenohren.stl` | 2 Ohren mit Zapfen, flach drucken |
| `MF26-Beispiel-Brille.stl` | Brille, steckt vorne in den zwei Löchern neben dem Display |
| `MF26-Beispiel-Kupplung.stl` | Haken für hinten, auf der Seite liegend drucken |
| `MF26-Beispiel-Antenne.stl` | Antenne mit Kreuzloch, oben in die Mitte, mit LEGO-Achse 2L |
| `MF26-Zubehoer-Beispiele.sc` | SolidCraft-Datei der Beispiele |

## In Tinkercad

**Kreuzloch:** STL importieren, auf **Bohrung** stellen, ins eigene Teil
schieben. Die Vorlage ist 9 mm lang: 8 mm Loch, 1 mm soll oben aus dem
Teil herausstehen. Beides markieren, **Gruppieren**.

**Kreuzzapfen:** STL importieren, 1 mm tief ins eigene Teil schieben
(8 mm schauen heraus), **Gruppieren**.

Zubehör möglichst leicht halten (Richtwert: höchstens 10 g), die Servos
sind klein.

## Passung testen

Der Testdruck hat zwei Teile:

- **Leiste** mit vier Kreuzlöchern, 8 mm tief, größer als die Achse um
  +0,1 / +0,2 / +0,3 / +0,4 mm (eingraviert).
- **Kamm** mit vier Kreuzzapfen, kleiner um 0 / −0,1 / −0,2 / −0,3 mm.

1. Eine echte LEGO-Kreuzachse in die Löcher stecken: Welches Loch hält
   die Achse fest, lässt sie sich aber noch von Hand einstecken?
2. Die Zapfen des Kamms in dieses Loch stecken: Welcher sitzt gut?

Ergebnis des ersten Testdrucks (Dezember 2026): Loch **+0,3** und Zapfen
**−0,1** passen zusammen (ebenso +0,1 / −0,3). Vorlagen und Gehäuse
nutzen +0,3 / −0,1. Auf einem anderen Drucker kann ein neuer Testdruck
andere Werte ergeben: `Spiel`/`Untermass` im Kit, `KreuzSpiel` in Ober-
und Unterteil.

## Kreuzlöcher am Roboter

| Wo | Für | Tiefe |
|---|---|---|
| Oberteil, oben auf der Kuppel, links und rechts | Ohren, Hörner | 8 mm |
| Oberteil, oben in der Mitte | Antenne, LEGO-Teile | 8 mm |
| Oberteil, vorne links und rechts neben dem Display | Brille, Schnurrbart, Arme | 8 mm |
| Unterteil, hinten in der Spitze | Anhängerkupplung | 5 mm (dahinter sitzt die Schraube) |
