# Platine für die Wortuhr mit Audio

Eine kleine zweilagige Platine (62,5 × 52 mm, vier M3-Löcher) für ESP32 D1 mini, DFPlayer Mini, BME280 und den LED-Streifen. Die Schaltung entspricht dem [Schaltbild in der README](../README.md#hardware-und-schaltbild), dazu kommt eine Schraubklemme für den Lautsprecher. Alle Module werden gesteckt, gelötet werden nur Buchsenleisten, Klemmen und drei Bauteile.

| Oberseite | Unterseite |
|---|---|
| <img src="platine/oben.png" alt="Platine Oberseite" width="420"/> | <img src="platine/unten.png" alt="Platine Unterseite" width="420"/> |

**Platz für die Module:** Die Module sind größer als ihre Stiftleisten. Die grauen Rahmen zeigen, wie viel Fläche sie einnehmen. Angenommen sind folgende Maße: ESP32 D1 mini 31,4 × 39 mm, DFPlayer 20 × 20 mm, BME280 etwa 10,5 mm breit, senkrecht gesteckt. Zwischen den Modulen bleiben mindestens 1,5 mm frei. `tools/make_pcb.py` prüft das bei jedem Neuerzeugen.

<img src="platine/mit-modulen.png" alt="Platine mit den Umrissen der Module" width="520"/>

**Dateien**
- [`hardware/wortuhr-platine.kicad_pcb`](../hardware/wortuhr-platine.kicad_pcb) – das Layout (KiCad 7, lässt sich in KiCad 7–9 öffnen)
- [`hardware/wortuhr-platine-gerber.zip`](../hardware/wortuhr-platine-gerber.zip) – Gerber- und Bohrdaten für Hersteller, die keine KiCad-Dateien annehmen
- [`docs/platine/papiertest-1zu1.pdf`](platine/papiertest-1zu1.pdf) – Oberseite im Maßstab 1:1 zum Ausdrucken
- `tools/make_pcb.py` – erzeugt das Layout neu (Platzierung, Freerouting, Masseflächen)

> **Ungetestet:** Diese Platine wurde noch nicht gefertigt. Die Prüfung in KiCad (DRC) läuft fehlerfrei durch und alle Verbindungen sind vorhanden. Mach vor der Bestellung trotzdem den Papiertest unten.

## Bei Aisler bestellen

1. Auf [aisler.net](https://aisler.net) die Datei **`wortuhr-platine.kicad_pcb`** in das Upload-Feld ziehen. Aisler liest KiCad-Dateien direkt; Gerber-Dateien braucht es nicht.
2. Aisler zeigt eine Vorschau. Sie sollte aussehen wie die Bilder oben.
3. Fertigung **„Beautiful Boards“** wählen: 2 Lagen, 1,6 mm, Standard-Einstellungen. Die Leiterbahnen (0,4 mm, Strom 1,2 mm) und Abstände (≥ 0,25 mm) liegen weit über den Mindestwerten.
4. In den Warenkorb legen und bestellen. Aisler fertigt meist drei Platinen pro Bestellung.

Andere Hersteller (JLCPCB, PCBWay …) nehmen die `wortuhr-platine-gerber.zip`.

## Papiertest vor der Bestellung

`docs/platine/papiertest-1zu1.pdf` **in Originalgröße** drucken (Druckdialog: „Tatsächliche Größe“ bzw. 100 %, nicht „An Seite anpassen“). Die Platine muss 62,5 mm breit sein. Die grauen Rahmen auf dem Ausdruck sind die Umrisse der Module. Leg die echten Teile auf das Papier:

- **DFPlayer Mini:** Die beiden Stiftreihen liegen 17,78 mm auseinander und müssen auf die Lötaugen von IC1 passen. Der Kartenschlitz zeigt zur rechten Kante („SD >“).
- **ESP32 D1 mini:** Das Modul darf nicht über seinen Rahmen hinausragen. Ist deins größer als 31,4 × 39 mm, gib mir die Maße, dann rücke ich den DFPlayer weiter weg. Die inneren Stiftreihen sitzen auf den mit RST/TX und 3V3/5V beschrifteten Löchern. Antenne oben (steht über den Rand hinaus), USB unten. Für die äußeren Reihen und die zwei untersten inneren Pins gibt es freie Löcher, damit dort angelötete Stifte nicht auf die Platine drücken. Diese Löcher sind nicht angeschlossen.
- **BME280:** Pinfolge VIN, GND, SCL, SDA. Bei anderer Reihenfolge auf deinem Modul nicht einstecken!

## Stückliste

| Bauteil | Wert / Typ | Hinweis |
|---|---|---|
| U1 | ESP32 D1 mini + 2 × Buchsenleiste 1×8, RM 2,54 mm | Buchsenleisten 8,5 mm hoch |
| IC1 | DFPlayer Mini + 2 × Buchsenleiste 1×8, RM 2,54 mm | |
| U2 | BME280-Modul (4 Pins) + Buchsenleiste 1×4 | das Modul steht senkrecht |
| R1 | 3,9 Ω, 0,25–0,6 W, Metallschicht | in der Lautsprecherleitung |
| R2 | 220 Ω, 0,25 W | in der BUSY-Leitung |
| C1 | Elko 220 µF, ≥ 10 V, Ø 6,3 mm, RM 2,5 mm | auf die Polung achten: + ist das eckige Lötauge |
| J1 | Schraubklemme 3-polig, RM 5,08 mm | LED-Streifen und Netzteil: +5V, GND, DATA |
| J2 | Stiftleiste 2×8, RM 2,54 mm | Verteiler: obere Reihe GND, untere Reihe +5V |
| J3 | Schraubklemme 2-polig, RM 5,08 mm | Lautsprecher |
| | 4 × Schraube M3 + Abstandshalter | |

R1 und R2 liegen unter dem DFPlayer. Sie werden zuerst eingelötet, danach die Buchsenleisten.

## Strom

Der LED-Strom (bis etwa 4 A bei 114 LEDs und voller Helligkeit) fließt nur zwischen J1 und J2. Dort liegen große Kupferflächen: +5V oben und GND auf der ganzen Unterseite. Wenn du die LEDs über J2 an mehreren Stellen einspeist, verteilt sich der Strom. Schließ das Netzteil an J1 an.
