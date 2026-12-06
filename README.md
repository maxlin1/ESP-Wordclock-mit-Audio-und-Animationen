# Wortuhr mit Sound, Animationen & Home Assistant

[![Firmware ESP32](https://github.com/maxlin1/ESP-Wordclock-mit-Audio-und-Animationen/actions/workflows/firmware-esp32.yml/badge.svg)](https://github.com/maxlin1/ESP-Wordclock-mit-Audio-und-Animationen/actions/workflows/firmware-esp32.yml)
[![Release](https://img.shields.io/github/v/release/maxlin1/ESP-Wordclock-mit-Audio-und-Animationen?label=Firmware)](https://github.com/maxlin1/ESP-Wordclock-mit-Audio-und-Animationen/releases/latest)

Dieser Fork von [ESPWortuhr](https://github.com/ESPWortuhr/Multilayout-ESP-Wordclock) bringt die Funktionen der Wortuhr **Wortuhr_mp3 von Manfred Hofmann** auf einen **ESP32**: Töne und Ansagen über einen DFPlayer Mini, die 58 Animationen (plus eigene wie den Adventskranz), Ereignisse wie Geburtstage und ein Raumklima-Sensor – alles direkt in der Weboberfläche der Uhr und per MQTT in Home Assistant.

Die Hardware einer bestehenden Wortuhr_mp3 (WeMos D1 mini, DFPlayer, BME280) kann weiterverwendet werden: Statt des WeMos D1 mini steckt einfach ein **ESP32 D1 mini** im selben Sockel. Die SD-Karte mit den Sounds bleibt unverändert. Diese Firmware unterstützt nur den ESP32, der ESP8266 (WeMos D1 mini) wird nicht mehr unterstützt.

**Inhalt:** [Neue Funktionen](#neue-funktionen) · [Weboberfläche](#weboberfläche) · [Hardware](#hardware-und-schaltbild) · [Layouts und Sounds](#layouts-und-sounds) · [Uhr bauen](#uhr-bauen) · [Installation](#installation) · [Einrichten](#einrichten) · [Updates](#updates) · [Home Assistant](#home-assistant) · [Zurück zur alten Firmware](#zurück-zur-alten-firmware) · [Lizenz](#danke--lizenz)

## Neue Funktionen

| | |
|---|---|
| 🔔 **Stundengong** | 17 Klänge (Kirche, Westminster, Kuckuck, Vicki/Hans …), pro Wochentag wählbar, Einzelschlag oder Stundenzahl |
| 🗣️ **Ansagen** | Uhrzeit, Datum und Raumklima mit den Sprechern Vicki oder Hans |
| 🎞️ **Animationen** | alle 58 Animationen der alten Uhr (Herz, Feuerwerk, Kerze, Pacman …) plus ein Adventskranz mit 1–4 Kerzen, fest in der Firmware |
| ⏰ **Zur vollen Stunde** | Animation passend zur Uhrzeit (`Z0800` um 8 Uhr …), eine zufällige oder eine bestimmte Animation |
| 🎂 **Ereignisse** | Geburtstage, Feiertage usw. mit Uhrzeit, Ende, Wiederholung, Lauftext (Alter über „YY“), Ton und Animationen; Import der `events.json` der alten Uhr; an den vier Adventssonntagen automatisch ein Adventskranz (abschaltbar) |
| 🎲 **Zufallstöne** | ein zufälliger Titel aus Geburtstag, Weihnachten, Silvester, Natur, Tiere oder Musik |
| 🌈 **Automatischer Farbwechsel** | neue Farbe alle 5 Minuten, stündlich oder täglich – sanft überblendet – oder fließend durch alle Farben |
| 🔊 **Sound-Einstellungen** | Lautstärke, nachts leiser, Wochenende später laut, Nachtruhe; keine Töne, wenn die Uhr aus ist |
| 🌡️ **Raumklima** | Temperatur, Luftfeuchte und Luftdruck mit BME280 / BMP280 |
| 🏠 **Home Assistant** | alles per MQTT mit automatischer Erkennung: Schalter, Auswahlen, Tasten, Sensoren, Nachrichten mit Ton und Animation |
| 🗣️ **Alexa ohne Home Assistant** | unter **Smart Home** einschaltbar: Die Uhr meldet sich bei einem Echo im selben WLAN wie eine Hue-Lampe (Ein/Aus, Helligkeit, Farbe; ohne Cloud und Skill). Mit Home Assistant ausgeschaltet lassen. |
| ⬆️ **Firmware-Update** | in der Weboberfläche mit Fortschrittsanzeige |

## Weboberfläche

Die Erweiterungen sind in die bestehenden Seiten der Uhr eingebaut, Änderungen werden sofort gespeichert.

| Wo | Was |
|---|---|
| **Funktionen → Übergang** | wie die Buchstaben wechseln, wenn sich die Uhrzeit ändert (alle 5 Minuten): Überblenden, Matrix-Regen … („Keines“ = sofort); „Vorschau“ lässt die Uhr zum Ansehen schnell vorlaufen. Gehört zum Original-Projekt. |
| **Funktionen → Zur vollen Stunde** | Stundengong (Klang, auch pro Wochentag) und Animation zur vollen Stunde – beides einzeln ein/aus und zum Testen |
| **Anzeigeoptionen → Formulierung** | wann „ES IST“ mitleuchtet und wie z. B. 9:15 heißt (Original-Projekt) |
| **Funktionen → Animationen & Ansagen** | Animationen und Töne abspielen, Uhrzeit, Datum und Raumklima ansagen |
| **Ereignisse** | Geburtstage, Feiertage usw.; „events.json importieren“ übernimmt die Ereignisse der alten Uhr |
| **Farben → Automatischer Farbwechsel** | neue Farbe in festen Abständen oder fließend |
| **Einstellungen → Sound** | Lautstärke, Nachtruhe, Sprecher, Anschlüsse des MP3-Players |
| **Einstellungen → Raumklima** | Messwerte, Höhe über dem Meer (für den Luftdruck), Temperatur-Korrektur |
| **Einstellungen → Firmware-Update** | neue Firmware über WLAN einspielen |

**Ereignisse** – eigener Menüpunkt mit Datum, Uhrzeit, Wiederholung, Text, Ton und Animationen:

<img src="pics/extras/uebersicht.png" alt="Ereignisse in der Weboberfläche" width="800"/>

| Funktionen → Zur vollen Stunde | Funktionen → Animationen & Ansagen |
|---|---|
| <img src="pics/extras/volle-stunde.png" alt="Stundengong und Animation zur vollen Stunde" width="420"/> | <img src="pics/extras/animationen-ansagen.png" alt="Animationen und Ansagen" width="420"/> |

| Farben → Automatischer Farbwechsel | Einstellungen → Firmware-Update |
|---|---|
| <img src="pics/extras/farbwechsel.png" alt="Automatischer Farbwechsel" width="420"/> | <img src="pics/extras/firmware-update.png" alt="Firmware-Update" width="420"/> |

| Einstellungen → Sound | Einstellungen → Raumklima | Auf dem Handy |
|---|---|---|
| <img src="pics/extras/sound.png" alt="Sound-Einstellungen" width="300"/> | <img src="pics/extras/raumklima.png" alt="Raumklima" width="300"/> | <img src="pics/extras/handy-ereignisse.png" alt="Ereignisse auf dem Handy" width="200"/> |

## Hardware und Schaltbild

![Schaltbild ESP32 D1 mini mit DFPlayer Mini, BME280 und LED-Streifen](pics/extras/schaltbild-esp32.svg)

| Funktion | WeMos D1 mini (alt) | ESP32 D1 mini (neu) | Anschluss |
|---|---|---|---|
| LED-Daten | D8 | GPIO 5 | DIN des LED-Streifens |
| ESP → DFPlayer | D5 | GPIO 18 | RX des DFPlayers (direkt) |
| DFPlayer → ESP | D3 | GPIO 17 | TX des DFPlayers (direkt) |
| DFPlayer BUSY | D0 | GPIO 26 | BUSY über 220 Ω (LOW, solange ein Ton spielt) |
| I²C SCL | D1 | GPIO 22 | SCL des BME280 |
| I²C SDA | D2 | GPIO 21 | SDA des BME280 |
| LDR (optional) | A0 | GPIO 36 | Spannungsteiler LDR / 4,7 kΩ |
| Versorgung | 5V / GND | 5V / GND | Netzteil 5 V (≥ 4 A für 114 LEDs) |

**Bauteile auf der Platine** (nach dem KiCad-Schaltplan der Platine):

| Bauteil | Farbringe | sitzt zwischen | wofür |
|---|---|---|---|
| R2 220 Ω | rot-rot-braun-gold | D0 und BUSY des DFPlayers | Schutzwiderstand in der BUSY-Leitung |
| R1 3,9 Ω | orange-weiß-gold-gold | SPK1 und Lautsprecher | begrenzt den Strom zum Lautsprecher |
| C1 Elko 220 µF | | +5 V und GND | puffert die Versorgung |
| J1 Schraubklemme 3-polig | | +5 V, GND, D8 | Anschluss des LED-Streifens |
| J2 Stiftleiste 2 × 8 | | ungerade Pins +5 V, gerade Pins GND | Verteiler, um die LED-Streifen an mehreren Stellen einzuspeisen |
| 4,7 kΩ (optional) | gelb-violett-rot-gold | A0 und GND | Spannungsteiler für einen LDR; auf der Platine nicht bestückt |

Die Datenleitungen zwischen ESP und DFPlayer (RX/TX) haben **keine** Widerstände.

**Sind die Widerstände nötig?**
- **R1 (3,9 Ω, Lautsprecher):** empfohlen. Er begrenzt den Strom, damit der Verstärker des DFPlayers bei großer Lautstärke die 5 V nicht so stark belastet. Sonst kann der ESP neu starten oder es knackt. Bei einem 8-Ω-Lautsprecher und mittlerer Lautstärke geht es auch ohne, der Ton wird dann etwas lauter. Statt 3,9 Ω gehen auch 3,3 Ω oder 4,7 Ω.
- **R2 (220 Ω, BUSY):** nicht zwingend, ESP32 und DFPlayer arbeiten beide mit 3,3 V Logik. Er schützt beide Seiten, falls der Pin einmal falsch eingestellt ist. Ohne ihn einfach eine Drahtbrücke setzen.

Manfreds Original-Platine (`Platine_Plan_Wortuhr_mp3.pdf`) hat dagegen 2,2 kΩ an BUSY, einen Elko mit 1800 µF, eine Verpolschutz-Diode und einen Anschluss für den Touch-Sensor (TTP223). Beides funktioniert mit dieser Firmware.

- **ESP32 D1 mini**: Nur die D1-mini-kompatible (innere) Stiftreihe wird gebraucht, dann passt er in den Sockel des WeMos D1 mini. Auf die Ausrichtung achten: 5V/GND und 3V3 müssen auf denselben Plätzen landen wie beim WeMos.
- **DFPlayer Mini** an 5 V, Lautsprecher (3 W, 4–8 Ω) an SPK1/SPK2. Auf der microSD-Karte liegen die Sounds im Ordner `mp3` (`0001_….mp3` …), wie bei Wortuhr_mp3.
- **BME280 / BMP280**: Auf der Platine an 5 V. Das ist nur mit einem Modul mit eigenem Spannungsregler in Ordnung (die üblichen Breakout-Platinen mit vier Pins). Module ohne Regler gehören an 3,3 V. Ein BMP280 liefert keine Luftfeuchte.
- **LED-Kette**: 114 LEDs (110 Buchstaben + 4 Minuten-LEDs). Die Minuten-LEDs sind die ersten 4 LEDs der Kette, danach folgen die Buchstaben in Schlangenlinie von oben links (`MINUTE_LEDS_FIRST` in `include/ExtrasConfig.h`).
- Alle Pins lassen sich später in der Weboberfläche ändern (Einstellungen → Hardware-Pins bzw. Sound).
- Das Schaltbild wird mit `python3 tools/draw_wiring.py` erzeugt.
- **Eigene Platine:** Ein fertiges Layout (120 × 32 mm, mit 5-V-Eingang für USB-C, LDR, I2C und Tastern) zum Bestellen, z. B. bei Aisler, mit Stückliste und Bestückungshinweisen: **[docs/PLATINE.md](docs/PLATINE.md)**.

## Layouts und Sounds

- **[Übersicht aller Layouts](docs/LAYOUTS.md)** – die Buchstaben jeder Frontplatte und eine Anleitung **[„Welches Layout habe ich?“](docs/LAYOUTS.md#welches-layout-habe-ich)**. Es zählt nur, wo die Wörter stehen, nicht die Füllbuchstaben: Eine Front mit „…S E C H S F M U H R“ unten ist z. B. **„🇩🇪 10 × 11 Nero“** (UHR ganz rechts), mit „…F U H R Y“ das Standard-„🇩🇪 10 × 11“.
- **[Übersicht der Sounds](docs/SOUNDS.md)** – welche Nummer welcher Ton ist (Gong, Effekte, Musik, Tiere, Ansagen).

**Die mp3-Dateien sind nicht Teil dieses Repositorys.** Das Sound-Paket enthält unter anderem Ausschnitte bekannter Musikstücke und Aufnahmen, deren Rechte bei den Urhebern und Plattenfirmen liegen; sie dürfen hier nicht veröffentlicht werden. Wer eine Wortuhr_mp3 hat, verwendet einfach die vorhandene SD-Karte weiter. Ansonsten kann man eigene Dateien nach dem gleichen Schema benennen (`0720_name.mp3` im Ordner `mp3`) – zum Beispiel selbst aufgenommene oder frei lizenzierte Töne.

**Sound zu leise?** Die eingestellte Lautstärke wird mit „Nachts leiser“ je nach Uhrzeit verringert (morgens um 6 Uhr z. B. auf 30 %, am Wochenende mit „Wochenende 2 Std. später laut“ noch zwei Stunden länger). Zum Testen „Nachts leiser“ unter **Einstellungen → Sound** kurz ausschalten. Außerdem: Lautsprecher in ein Gehäuse oder hinter eine Öffnung setzen (frei liegend klingt er deutlich leiser), 4 Ω statt 8 Ω oder R1 durch eine Drahtbrücke ersetzen, und leise aufgenommene MP3-Dateien vorher normalisieren.

## Uhr bauen

**[Bauanleitung](docs/BAUANLEITUNG.md)** – Aufbau in Schichten, Größe und LED-Abstand, Weg A (Fräse/Laser, z. B. Edelstahl 45 × 45 cm) und Weg B (3D-Drucker, z. B. Bambu Lab A1), Zusammenbau. Die Dateien für Front, Lichtgitter, Rückwand und den 3D-Druck (SVG, DXF, STL, 3MF) erzeugt `tools/make_front.py` aus jedem Layout:

```sh
python3 tools/make_front.py de-10-11-nero --size 450 --letter 22 --tool 1.5   # Fräse/Laser
python3 tools/make_front.py de-08-08 --pitch 16.67 --font normal              # 3D-Druck
```

<img src="docs/bau/3d-explosion.png" alt="Teile einer gedruckten Wortuhr" width="600"/>

## Installation

1. Unter **[Releases](https://github.com/maxlin1/ESP-Wordclock-mit-Audio-und-Animationen/releases/latest)** die Datei **`wortuhr-esp32-komplett.bin`** herunterladen.
2. In Chrome oder Edge **[web.esphome.io](https://web.esphome.io)** öffnen → **Connect** → Port auswählen → **Install** → Datei auswählen.
   Klappt die Verbindung nicht, beim Einstecken **IO0** mit **GND** verbinden (Flash-Modus) bzw. den Treiber für den USB-Chip installieren (z. B. [CH9102/CH340](https://github.com/WCHSoftGroup/ch34xser_macos)).

Alternativ mit esptool:

```
esptool.py --chip esp32 write_flash 0x0 wortuhr-esp32-komplett.bin
```

## Einrichten

1. Nach dem Start öffnet die Uhr ein WLAN **„Connect_to_Wordclock“**. Damit verbinden und das eigene WLAN eintragen.
2. Die Webseite der Uhr öffnen: **`http://espwordclock.local`** (klappt auf Mac, iPhone, Android und Windows 10/11 im selben WLAN; mit einem eigenen Hostnamen `http://<hostname>.local`). Alternativ die IP: Sie läuft nach jedem Start als Lauftext über die Front („IP:192.168.…“), steht in Home Assistant unter den Diagnosewerten und lässt sich mit einer Netzwerk-Scanner-App (z. B. Fing) finden.
3. **Anzeigeoptionen → Front**: Layout prüfen – voreingestellt ist **„🇩🇪 10 × 11 Nero“** ([Welches Layout habe ich?](docs/LAYOUTS.md#welches-layout-habe-ich)). Steht „ES IST … UHR“ an der falschen Stelle, passt das Layout nicht zur Frontplatte ([Übersicht](docs/LAYOUTS.md)).
4. **Einstellungen**: LED-Typ **WS2812 GRB**.
5. **Smart Home → MQTT**: Broker, Benutzer und Passwort eintragen, MQTT aktivieren, „Sende HA Discovery“ anklicken (siehe [Home Assistant](#home-assistant)).

## Updates

Neue Versionen erscheinen unter **[Releases](https://github.com/maxlin1/ESP-Wordclock-mit-Audio-und-Animationen/releases/latest)** als **`wortuhr-esp32-update.bin`**. Auf der Webseite der Uhr unter **Einstellungen → Firmware-Update** die Datei auswählen und **„Update starten“** klicken – die Seite zeigt den Fortschritt und lädt sich nach dem Neustart selbst neu. (Notfalls geht es über die einfache Seite `http://<IP-der-Uhr>:81/update`.)

Feste Versionen heißen `v1.0.0`, `v1.1.0` usw., ihre Änderungen stehen im **[CHANGELOG](CHANGELOG.md)**. Daneben gibt es das Release **„firmware“** mit dem jeweils neuesten Stand. Welche Version auf der Uhr läuft, steht unter **Einstellungen → Firmware-Update**.

Nach einem Update mit neuen Home-Assistant-Funktionen einmal **Smart Home → MQTT → „Sende HA Discovery“** klicken.

Neuerungen vom Original-Projekt holt man auf GitHub mit **„Sync fork“** in diesen Fork; danach wird die Firmware automatisch neu gebaut.

## Home Assistant

**Einrichten:** In Home Assistant die App **Mosquitto broker** installieren und starten, einen eigenen Benutzer anlegen (Einstellungen → Personen → Benutzer, z. B. `wortuhr`) und die Integration **MQTT** hinzufügen („Die offizielle Mosquitto Mqtt Broker-App verwenden“). Auf der Uhr unter **Smart Home → MQTT** die IP von Home Assistant, Port `1883`, Benutzer und Passwort eintragen, speichern und **„Sende HA Discovery“** klicken. Die Uhr erscheint dann unter Einstellungen → Geräte & Dienste → MQTT.

| Entität | Typ | Funktion |
|---|---|---|
| *Name der Uhr* | Licht | an/aus, Helligkeit, Farbe, Modus (Wortuhr, Sekunden, Lauftext …) – auf den Namen tippen |
| Sound | Schalter | alle Töne an/aus |
| Lautstärke | Zahl | 0–100 % |
| Stundengong | Schalter | Gong zur vollen Stunde |
| Gong-Klang | Auswahl | Klang für alle Wochentage |
| Sprecher | Auswahl | Vicki / Hans |
| Nachtruhe | Schalter | in der eingestellten Zeit (Einstellungen → Sound) keine Töne |
| Animation zur vollen Stunde | Auswahl | Aus, Passend zur Uhrzeit (`Zhhmm`), Zufällige Animation oder eine bestimmte |
| Ereignisse | Schalter | Geburtstage usw. |
| Adventskranz | Schalter | Adventskranz an den Adventssonntagen |
| Automatischer Farbwechsel | Auswahl | Aus, alle 5 Minuten, stündlich, täglich, fließend |
| Animation abspielen | Auswahl | spielt die gewählte Animation |
| Sound abspielen (Nr.) | Zahl | spielt die mp3 mit dieser Nummer ([Übersicht](docs/SOUNDS.md)) |
| Nachricht: Text / Ton / Animation | Text / Auswahl | Nachricht vorbereiten (Ton auch „Zufall: Geburtstag“ usw.) |
| Nachricht abspielen | Taste | Animation → Lauftext → Animation, dazu der Ton |
| Kurznachricht | Benachrichtigung | Text einmal als Lauftext, danach wieder die Uhrzeit |
| Uhrzeit / Datum / Raumklima ansagen | Taste | Ansage |
| Sound/Animation stoppen | Taste | stoppt alles |
| Lauftext-Modus: Text | Text | Text für den Modus „Lauftext“ |
| Übergang, Übergang: Dauer / Einfärben / Geschwindigkeit | Auswahl / Zahl | wie unter Funktionen → Übergang |
| Temperatur, Luftfeuchtigkeit, Luftdruck | Sensoren | vom BME280 |

Text an die Uhr schicken (z. B. in einer Automation):

```yaml
action: notify.send_message
target:
  entity_id: notify.wortuhr_kurznachricht   # Entitäts-ID der Uhr
data:
  message: "Die Waschmaschine ist fertig"
```

Nachricht mit Ton und Animationen direkt per MQTT:

```yaml
action: mqtt.publish
data:
  topic: ESPWordclock/extras/event/set   # "ESPWordclock" = MQTT-Topic der Uhr
  payload: '{"text": "Essen ist fertig!", "sound": 701, "pre": "HERZ", "post": "HERZ"}'
```

Weitere MQTT-Befehle (Topic jeweils `<Topic der Uhr>/extras/<Befehl>/set`):

| Befehl | Payload |
|---|---|
| `play` | Nummer der mp3, z. B. `720`; zufällig aus einer Kategorie: `3001` Geburtstag, `3002` Weihnachten, `3003` Silvester, `3004` Natur, `3005` Tiere, `3006` Musik |
| `animation` | Name, z. B. `FEUERWERK` |
| `announce` | `time`, `date` oder `climate` |
| `stop` | beliebig |
| `volume` | `0`–`100` |
| `color_auto` | `Aus`, `Alle 5 Minuten`, `Stündlich`, `Täglich`, `Fließend` |
| `hour_animation` | `Aus`, `Passend zur Uhrzeit`, `Zufällige Animation` oder Name |
| `sound`, `chime`, `quiet`, `events` | `ON` / `OFF` |

Für Skripte gibt es außerdem den Aufruf der alten Uhr:
`http://<IP-der-Uhr>:81/setEvent?text=Hallo&audio=701&preani=HERZ&postani=HERZ`

## Zurück zur alten Firmware

Ein vorher gesichertes Flash-Abbild der alten Uhr lässt sich jederzeit zurückspielen, z. B. auf den alten WeMos D1 mini:

```
esptool.py --port <PORT> write_flash 0x0 wortuhr_backup.bin
```

## Danke & Lizenz

- [ESPWortuhr](https://github.com/ESPWortuhr/Multilayout-ESP-Wordclock) – Basis dieser Firmware (BSD-3-Clause)
- **Manfred Hofmann** – Wortuhr_mp3: Animationen, Sound-Paket und Ideen (GPLv3)

Die Animationen in `data/animations` stehen unter der GPLv3, damit gilt für die gebaute Firmware dieses Forks die GPLv3.

Der Lizenztext von ESPWortuhr steht in [LICENSE](LICENSE).
