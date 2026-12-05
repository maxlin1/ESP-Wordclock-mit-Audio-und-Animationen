# Platine für die Wortuhr mit Audio

Eine längliche, zweilagige Platine (120 × 32 mm, vier M3-Löcher). Darauf sitzen ESP32 D1 mini, DFPlayer Mini und BME280, dazu kommen Anschlüsse für alles, was die Firmware unterstützt:

- **5-V-Eingang** (Schraubklemme) für eine USB-C-Buchse am Gehäuse oder ein 5-V-Netzteil
- **Lautsprecher** (Schraubklemme)
- **LED-Streifen:** Sammelschiene mit 6 × +5V und 6 × GND zum Einspeisen an mehreren Stellen, daneben der DATA-Pin
- **Lichtsensor LDR** für die automatische Helligkeit
- **I2C** für einen BH1750-Lichtsensor oder einen abgesetzten BME280
- **drei Taster** (Ein/Aus, Modus, Geschwindigkeit)

Links sitzen die Klemmen für den 5-V-Eingang und den Lautsprecher, daneben der ESP32 D1 mini quer zur Platine (die Antenne ragt oben über den Rand), dann die LED-Anschlüsse, der DFPlayer und rechts die Anschlüsse für I2C, Taster, LDR und BME280. Alle Module werden gesteckt. Gelötet werden nur Buchsenleisten, Klemmen, Stiftleisten, drei Widerstände und ein Elko.

<img src="platine/oben.png" alt="Platine Oberseite" width="760"/>

<img src="platine/unten.png" alt="Platine Unterseite" width="760"/>

**Platz für die Module:** Die Module sind größer als ihre Stiftleisten. Die grauen Rahmen zeigen, wie viel Fläche sie einnehmen. Angenommen sind folgende Maße: ESP32 D1 mini 31,4 × 39 mm, DFPlayer 20 × 20 mm, BME280 etwa 10,5 mm breit, senkrecht gesteckt. Zwischen Modulen und hohen Teilen bleiben mindestens 1,5 mm frei. `tools/make_pcb.py` prüft das bei jedem Neuerzeugen. Die Antenne des ESP ragt oben über den Rand (gut für den WLAN-Empfang).

<img src="platine/mit-modulen.png" alt="Platine mit den Umrissen der Module" width="760"/>

**Dateien**
- [`hardware/wortuhr-platine.kicad_pcb`](../hardware/wortuhr-platine.kicad_pcb) – das Layout (KiCad 7, lässt sich in KiCad 7–9 öffnen)
- [`hardware/wortuhr-platine-gerber.zip`](../hardware/wortuhr-platine-gerber.zip) – Gerber- und Bohrdaten für Hersteller, die keine KiCad-Dateien annehmen
- [`docs/platine/papiertest-1zu1.pdf`](platine/papiertest-1zu1.pdf) – Oberseite mit den Modul-Umrissen im Maßstab 1:1 zum Ausdrucken
- `tools/make_pcb.py` – erzeugt das Layout neu (Platzierung, Freerouting, Masseflächen)

> **Ungetestet:** Diese Platine wurde noch nicht gefertigt. Die Prüfung in KiCad (DRC) läuft fehlerfrei durch und alle Verbindungen sind vorhanden. Mach vor der Bestellung trotzdem den Papiertest unten.

## Bei Aisler bestellen

1. Auf [aisler.net](https://aisler.net) die Datei **`wortuhr-platine.kicad_pcb`** in das Upload-Feld ziehen. Aisler liest KiCad-Dateien direkt; Gerber-Dateien braucht es nicht.
2. Aisler zeigt eine Vorschau. Sie sollte aussehen wie die Bilder oben.
3. Für eine **schwarze Platine** im Checkout **„Beautiful Boards+“** wählen und als Farbe Schwarz einstellen (die normalen „Beautiful Boards“ gibt es nur in einer Farbe). 2 Lagen, 1,6 mm, sonst Standard-Einstellungen. Die Leiterbahnen (Signale 0,3 mm, Strom 1,2 mm) und Abstände (≥ 0,2 mm) liegen über den Mindestwerten.
4. In den Warenkorb legen und bestellen. Aisler fertigt meist drei Platinen pro Bestellung.

Andere Hersteller (JLCPCB, PCBWay …) nehmen die `wortuhr-platine-gerber.zip`.

## Papiertest vor der Bestellung

`docs/platine/papiertest-1zu1.pdf` **in Originalgröße** drucken (Druckdialog: „Tatsächliche Größe“ bzw. 100 %, nicht „An Seite anpassen“). Die Platine muss 120 mm lang sein. Die grauen Rahmen auf dem Ausdruck sind die Umrisse der Module. Leg die echten Teile auf das Papier:

- **ESP32 D1 mini:** Das Modul darf nicht über seinen Rahmen hinausragen (die Antenne darf oben über den Rand). Ist deins größer als 31,4 × 39 mm, gib mir die Maße. Die inneren Stiftreihen sitzen auf den mit RST/3V3 und TX/GND/5V beschrifteten Löchern, USB zeigt nach unten. Für die äußeren Reihen und die zwei letzten inneren Pins gibt es freie Löcher, damit dort angelötete Stifte nicht auf die Platine drücken. Diese Löcher sind nicht angeschlossen.
- **DFPlayer Mini:** Die beiden Stiftreihen liegen 17,78 mm auseinander. Der Kartenschlitz zeigt zur oberen Kante („microSD“).
- **BME280:** Pinfolge VIN, GND, SCL, SDA. Bei anderer Reihenfolge auf deinem Modul nicht einstecken!

## Stückliste

| Bauteil | Wert / Typ | Hinweis |
|---|---|---|
| U1 | ESP32 D1 mini + 2 × Buchsenleiste 1×8, RM 2,54 mm | Buchsenleisten 8,5 mm hoch |
| IC1 | DFPlayer Mini + 2 × Buchsenleiste 1×8, RM 2,54 mm | |
| U2 | BME280-Modul (4 Pins) + Buchsenleiste 1×4 | das Modul steht senkrecht |
| R1 | **3,3 Ω**, Metallschicht ½ W (orange-orange-schwarz-silber-braun) | Lautsprecherleitung; 3,3–4,7 Ω gehen, mit 8-Ω-Lautsprecher zur Not auch eine Drahtbrücke |
| R2 | **220 Ω**, Metallschicht ½ W (rot-rot-schwarz-schwarz-braun) | BUSY-Leitung |
| R3 | **10 kΩ**, Metallschicht ½ W (braun-schwarz-schwarz-rot-braun) | Spannungsteiler für den LDR; nur mit LDR nötig |
| C1 | Elko **100 µF / 16 V** (100–220 µF, ≥ 10 V), Ø 5–6,3 mm, RM 2–2,5 mm | langes Beinchen (+) ins eckige Lötauge |
| J4 | Schraubklemme 2-polig, RM 3,5 mm (z. B. Phoenix PT 1,5/2-3,5-H) | 5-V-Eingang: +5V, GND |
| J3 | Schraubklemme 2-polig, RM 3,5 mm (z. B. Phoenix PT 1,5/2-3,5-H) | Lautsprecher |
| J2 | Stiftleiste 2×6, RM 2,54 mm | Sammelschiene LED: obere Reihe GND, untere Reihe +5V |
| J1 | Stiftleiste 1×1 | DATA des LED-Streifens |
| J5 | Stiftleiste 1×2 | LDR (z. B. GL5528) zwischen 3V3 und A0 |
| J6 | Stiftleiste 1×4 | I2C: 3V3, GND, SCL, SDA |
| J7 | Stiftleiste 1×4 | Taster: GND, PWR, MOD, SPD |
| | 4 × Schraube M3 + Abstandshalter | |

**Außerhalb der Platine**

| Teil | Hinweis |
|---|---|
| Elko 2200 µF / 16 V | am Anfang des LED-Streifens zwischen +5V und GND (langes Beinchen an +5V); fängt Stromspitzen ab |
| Lautsprecher 8 Ω, 3 W | an J3 |
| USB-C-Einbaubuchse 2-polig oder PD-Trigger-Platine (auf 5 V!) + Netzteil 5 V, ≥ 3 A | an J4 |
| microSD-Karte bis 32 GB, FAT32 | für den DFPlayer |

Die Widerstände sind ungepolt, die Richtung ist egal. Die Farbringe gelten für Metallschicht-Widerstände mit 5 Ringen; der braune Ring (Toleranz 1 %) ist der hintere.

R1 und R2 liegen unter dem DFPlayer. Sie werden zuerst eingelötet, danach die Buchsenleisten. Was du nicht brauchst (LDR, I2C, Taster), lässt du einfach weg.

## Anschlüsse

**5-V-Eingang (J4):** Rot an +5V, Schwarz an GND. Zwei Möglichkeiten für USB-C:
- **2-polige USB-C-Einbaubuchse** (Panelmontage, mit roten/schwarzen Litzen): sitzt sauber im Gehäuse. Damit sie auch mit einem USB-C-auf-USB-C-Kabel Strom bekommt, braucht sie innen zwei 5,1-kΩ-Widerstände an CC. Bei billigen Buchsen fehlen die manchmal; dann liefert das Netzteil nur mit einem USB-A-auf-C-Kabel. Vor dem Einbau mit einem C-auf-C-Kabel und einem Multimeter prüfen, ob 5 V ankommen.
- **USB-C-PD-Triggerplatine** (mit DIP-Schalter und Schraubklemme): funktioniert mit jedem USB-C-Netzteil und Kabel. **Die DIP-Schalter unbedingt auf 5 V stellen und vor dem Anschließen nachmessen!** Bei 9, 12, 15 oder 20 V gehen ESP, DFPlayer und LEDs sofort kaputt. Die Schalter danach am besten mit einem Tropfen Kleber oder Klebeband sichern.
Ein USB-C-Netzteil liefert ohne Schnellladeprotokoll höchstens 3 A. Das reicht für eine Wortuhr, weil nur die Wörter leuchten. Bei voller Helligkeit in Weiß können 114 LEDs mehr ziehen. Dann die Helligkeit begrenzen oder ein 5-V-Netzteil mit mehr Strom an J4 (5V/GND) anschließen.

**LED-Streifen (J1, J2):** DATA an J1. +5V und GND holst du von der Sammelschiene J2. Hat die Uhr mehrere Streifen oder Einspeisepunkte, nimmst du für jeden ein eigenes +5V/GND-Paar. Jeder Pin verträgt etwa 3 A.

**Taster (J7):** Jeder Taster kommt zwischen GND und seinen Pin, Widerstände braucht es nicht. Die Firmware nutzt D4 (Ein/Aus), D6 (Modus) und D7 (Geschwindigkeit). Bei einer bestehenden Uhr trägst du die Pins einmal in der Weboberfläche im Abschnitt „Hardware-Pins“ ein: Power-Taste 16, Mode-Taste 19, Speed-Taste 23. Neue Uhren und Uhren nach einem Werksreset haben sie schon voreingestellt.

**LDR (J5):** Fotowiderstand zwischen 3V3 und A0. R3 (10 kΩ) ist der zweite Teil des Spannungsteilers. Die automatische Helligkeit schaltest du in der Weboberfläche ein.

**I2C (J6):** Für einen BH1750-Lichtsensor (wird bevorzugt, wenn er gefunden wird) oder einen BME280 an einem Kabel. Am selben Bus hängt auch der BME280 auf der Platine.

## Strom

Der LED-Strom fließt von der 5-V-Klemme links neben dem ESP hinunter und an der unteren Kante entlang zur Sammelschiene. Dort liegt oben eine breite +5V-Fläche und unten die Massefläche.
