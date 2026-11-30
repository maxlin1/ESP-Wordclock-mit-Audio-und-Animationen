#!/usr/bin/env python3
"""
Builds the KiCad board of the word clock controller: 120 x 32 mm with an
ESP32 D1 mini (on a WeMos D1 mini compatible socket), DFPlayer Mini, BME280,
terminals for the USB-C power socket and the speaker, a 5 V / GND
distribution header plus data pin for the LED strip, and connectors for an
LDR, an I2C sensor (BH1750) and three buttons.

Steps (needs KiCad 7+ with its Python module and Java for Freerouting):

    python3 tools/make_pcb.py place      # hardware/wortuhr-platine.kicad_pcb, unrouted
    java -jar freerouting.jar -de hardware/wortuhr-platine.dsn \
         -do hardware/wortuhr-platine.ses -mp 30
    python3 tools/make_pcb.py finish     # import routes, ground/5V planes, fill, DRC

Freerouting is not deterministic: if the DRC report (hardware/drc.rpt) lists
unconnected pads, simply run the three steps again.

Then check it with  kicad-cli pcb drc hardware/wortuhr-platine.kicad_pcb
"""
import json
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.normpath(os.path.join(HERE, "..", "hardware"))
PCB = os.path.join(HW, "wortuhr-platine.kicad_pcb")
PRO = os.path.join(HW, "wortuhr-platine.kicad_pro")
DSN = os.path.join(HW, "wortuhr-platine.dsn")
SES = os.path.join(HW, "wortuhr-platine.ses")
STD = "/usr/share/kicad/footprints"
OWN = os.path.join(HW, "Wordclock.pretty")

W, H = 120.0, 32.0  # board outline in mm: long and narrow

mm = pcbnew.FromMM


# the board sits in the middle of the A4 sheet, so it prints 1:1 without
# being clipped by the printer margins
OX, OY = 118.0, 80.0


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x + OX), mm(y + OY))


RES = (f"{STD}/Resistor_THT.pretty", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal")
TB35 = f"{STD}/TerminalBlock_Phoenix.pretty"
HDR = f"{STD}/Connector_PinHeader_2.54mm.pretty"
SOCK = f"{STD}/Connector_PinSocket_2.54mm.pretty"
HOLE = (f"{STD}/MountingHole.pretty", "MountingHole_3.2mm_M3")

# ESP32 D1 mini: pin 1 of its socket. It stands across the board, the
# antenna sticks out over the top edge.
ESP_X, ESP_Y = 21.5, 3.5
# DFPlayer: pin 16 of its socket, microSD slot towards the top edge
DF_X, DF_Y = 72.4, 26.5

# reference, library, footprint, x, y, rotation, value
PARTS = [
    # left end: USB-C power (entry towards the top edge) and speaker (bottom)
    ("J4", TB35, "TerminalBlock_Phoenix_PT-1,5-4-3.5-H_1x04_P3.50mm_Horizontal", 13.4, 5.4, 180, "USB-C"),
    ("J3", TB35, "TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal", 3.5, 26.6, 0, "Speaker"),
    ("R4", *RES, 2.0, 13.6, 0, "5k1"),
    ("R5", *RES, 2.0, 17.1, 0, "5k1"),
    ("U1", OWN, "ESP32_D1_mini_Socket", ESP_X, ESP_Y, 0, "ESP32 D1 mini"),
    # LED strip: 5 V / GND distribution header and the data pin
    ("J2", HDR, "PinHeader_2x06_P2.54mm_Vertical", 52.0, 27.4, 90, "5V/GND"),
    ("J1", HDR, "PinHeader_1x01_P2.54mm_Vertical", 68.5, 27.4, 0, "DATA"),
    ("C1", f"{STD}/Capacitor_THT.pretty", "CP_Radial_D6.3mm_P2.50mm", 54.0, 14.0, 0, "220uF"),
    ("IC1", OWN, "DFPlayer_Mini_Socket", DF_X, DF_Y, 90, "DFPlayer Mini"),
    ("R2", *RES, 77.0, 22.0, 90, "220"),
    ("R1", *RES, 85.0, 22.0, 90, "3R9"),
    # right end: I2C and buttons at the top, LDR and BME280 at the bottom
    ("J6", HDR, "PinHeader_1x04_P2.54mm_Vertical", 94.0, 3.2, 90, "I2C"),
    ("J7", HDR, "PinHeader_1x04_P2.54mm_Vertical", 105.3, 3.2, 90, "Taster"),
    ("J5", HDR, "PinHeader_1x02_P2.54mm_Vertical", 94.2, 28.8, 90, "LDR"),
    ("U2", SOCK, "PinSocket_1x04_P2.54mm_Vertical", 101.0, 28.8, 90, "BME280"),
    ("R3", *RES, 95.0, 17.0, 0, "10k"),
    ("H1", *HOLE, 13.0, 28.5, 0, "M3"),
    ("H2", *HOLE, 52.5, 3.5, 0, "M3"),
    ("H4", *HOLE, 117.0, 3.5, 0, "M3"),
    ("H5", *HOLE, 117.0, 28.5, 0, "M3"),
]

# net -> list of (reference, pad)
NETS = {
    "+5V": [("U1", "9"), ("IC1", "1"), ("U2", "1"), ("C1", "1"), ("J4", "1")]
    + [("J2", str(n)) for n in range(1, 12, 2)],
    "GND": [("U1", "10"), ("IC1", "7"), ("IC1", "10"), ("U2", "2"), ("C1", "2"),
            ("J4", "2"), ("R3", "2"), ("R4", "2"), ("R5", "2"), ("J6", "2"), ("J7", "1")]
    + [("J2", str(n)) for n in range(2, 13, 2)],
    "+3V3": [("U1", "8"), ("J5", "1"), ("J6", "1")],
    "LED_DATA": [("U1", "7"), ("J1", "1")],          # D8 / GPIO 5
    "SCL": [("U1", "14"), ("U2", "3"), ("J6", "3")],  # D1 / GPIO 22
    "SDA": [("U1", "13"), ("U2", "4"), ("J6", "4")],  # D2 / GPIO 21
    "DF_RX": [("U1", "4"), ("IC1", "2")],            # D5 / GPIO 18 -> DFPlayer RX
    "DF_TX": [("U1", "12"), ("IC1", "3")],           # D3 / GPIO 17 <- DFPlayer TX
    "BUSY": [("IC1", "16"), ("R2", "1")],
    "D0_BUSY": [("R2", "2"), ("U1", "3")],           # D0 / GPIO 26
    "SPK1": [("IC1", "8"), ("R1", "1")],
    "SPK_P": [("R1", "2"), ("J3", "1")],
    "SPK2": [("IC1", "6"), ("J3", "2")],
    "LDR": [("U1", "2"), ("J5", "2"), ("R3", "1")],   # A0 / GPIO 36, LDR to 3V3, 10k to GND
    "CC1": [("J4", "3"), ("R5", "1")],               # 5.1k: USB-C charger delivers 5 V
    "CC2": [("J4", "4"), ("R4", "1")],
    "BTN_POWER": [("U1", "11"), ("J7", "2")],        # D4 / GPIO 16
    "BTN_MODE": [("U1", "5"), ("J7", "3")],          # D6 / GPIO 19
    "BTN_SPEED": [("U1", "6"), ("J7", "4")],         # D7 / GPIO 23
}
POWER = ("+5V", "GND")
SPEAKER = ("SPK1", "SPK_P", "SPK2")

# silkscreen labels: text, x, y, size, rotation
LABELS = [
    # USB-C terminal (pins from right to left) and speaker
    ("5V", 13.4, 9.9, 0.8, 0), ("GND", 9.9, 9.9, 0.8, 0), ("CC1", 6.4, 9.9, 0.8, 0), ("CC2", 2.9, 9.9, 0.8, 0),
    ("USB-C Netzteil", 8.1, 11.2, 0.8, 0),
    ("Lautsprecher", 6.0, 20.6, 0.8, 0),
    ("LS", 3.5, 22.0, 0.8, 0), ("LS", 7.0, 22.0, 0.8, 0),
    ("ESP32 D1 mini", ESP_X + 11.43, 12.0, 1.0, 0),
    ("Antenne oben, USB unten", ESP_X + 11.43, 14.0, 0.8, 0),
    # LED strip
    ("LED-Streifen", 59.5, 21.0, 0.9, 0),
    ("GND", 58.35, 22.8, 0.8, 0),
    ("+5V", 49.3, 27.4, 0.8, 90),
    ("DATA", 68.5, 24.6, 0.8, 0),
    ("microSD", DF_X + 9.4, 5.8, 0.8, 0),
    # I2C and buttons
    ("3V3", 94.0, 6.5, 0.8, 90), ("GND", 96.54, 6.5, 0.8, 90), ("SCL", 99.08, 6.5, 0.8, 90), ("SDA", 101.62, 6.5, 0.8, 90),
    ("I2C", 97.81, 9.0, 0.9, 0),
    ("GND", 105.3, 6.5, 0.8, 90), ("PWR", 107.84, 6.5, 0.8, 90), ("MOD", 110.38, 6.5, 0.8, 90), ("SPD", 112.92, 6.5, 0.8, 90),
    ("Taster", 109.11, 9.0, 0.9, 0),
    # LDR and BME280
    ("3V3", 94.2, 25.5, 0.8, 90), ("A0", 96.74, 25.5, 0.8, 90),
    ("LDR", 95.47, 23.0, 0.9, 0),
    ("VIN", 101.0, 25.5, 0.8, 90), ("GND", 103.54, 25.5, 0.8, 90), ("SCL", 106.08, 25.5, 0.8, 90), ("SDA", 108.62, 25.5, 0.8, 90),
    ("BME280", 104.81, 23.0, 0.9, 0),
    ("Wortuhr mit Audio", 106.0, 12.3, 1.2, 0),
    ("github.com/maxlin1", 106.0, 14.5, 0.8, 0),
]

# Bodies of the plugged-in modules and tall parts (x0, y0, x1, y1 in mm).
# The modules are bigger than their pin headers; drawn on Dwgs.User and
# checked for clearance.
BODIES = {
    # ESP32 D1 mini 31.4 x 39 mm, antenna over the top board edge
    "ESP32 D1 mini": (ESP_X - 4.27, ESP_Y - 12.5, ESP_X + 27.13, ESP_Y + 26.5),
    # DFPlayer Mini 20 x 20 mm around its pins
    "DFPlayer Mini": (DF_X - 1.11, DF_Y - 18.89, DF_X + 18.89, DF_Y + 1.11),
    # BME280 board standing upright in its socket, about 10.5 mm wide
    "BME280": (104.81 - 5.25, 28.8 - 1.3, 104.81 + 5.25, 28.8 + 1.3),
    # electrolytic capacitor, 6.3 mm diameter
    "C1": (55.25 - 3.4, 14.0 - 3.4, 55.25 + 3.4, 14.0 + 3.4),
}
TALL = {
    "J4": (13.4 - 12.75, 5.4 - 4.1, 13.4 + 2.25, 5.4 + 3.1),
    "J3": (3.5 - 2.25, 26.6 - 3.1, 3.5 + 5.75, 26.6 + 4.1),
    "J2": (52.0 - 1.27, 27.4 - 2.54 - 1.27, 52.0 + 5 * 2.54 + 1.27, 27.4 + 1.27),
    "J1": (68.5 - 1.27, 27.4 - 1.27, 68.5 + 1.27, 27.4 + 1.27),
    "J6": (94.0 - 1.27, 3.2 - 1.27, 94.0 + 3 * 2.54 + 1.27, 3.2 + 1.27),
    "J7": (105.3 - 1.27, 3.2 - 1.27, 105.3 + 3 * 2.54 + 1.27, 3.2 + 1.27),
    "J5": (94.2 - 1.27, 28.8 - 1.27, 94.2 + 2.54 + 1.27, 28.8 + 1.27),
}
MIN_GAP = 1.5
# The 5 V plane on the top side runs from the USB-C terminal down past the
# ESP and along the bottom edge to the distribution header (LED current).
POWER_ZONE = [(12.4, 1.0), (17.6, 1.0), (17.6, 27.75), (49.0, 27.75), (49.0, 23.4),
              (67.0, 23.4), (67.0, 31.3), (12.4, 31.3)]


def write_project():
    """Net classes: thick power traces, medium speaker traces."""
    pro = {
        "board": {"design_settings": {
            "defaults": {"board_outline_line_width": 0.1},
            "rules": {"min_clearance": 0.2, "min_track_width": 0.2,
                      "min_via_diameter": 0.6, "min_through_hole_diameter": 0.3,
                      "min_copper_edge_clearance": 0.5},
        }},
        "meta": {"filename": os.path.basename(PRO), "version": 1},
        "net_settings": {
            "classes": [
                {"name": "Default", "clearance": 0.2, "track_width": 0.3,
                 "via_diameter": 0.8, "via_drill": 0.4, "diff_pair_gap": 0.25,
                 "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25,
                 "microvia_diameter": 0.3, "microvia_drill": 0.1,
                 "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
                 "schematic_color": "rgba(0, 0, 0, 0.000)",
                 "wire_width": 6, "bus_width": 12},
                {"name": "Power", "clearance": 0.3, "track_width": 1.2,
                 "via_diameter": 1.2, "via_drill": 0.6, "diff_pair_gap": 0.25,
                 "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25,
                 "microvia_diameter": 0.3, "microvia_drill": 0.1,
                 "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
                 "schematic_color": "rgba(0, 0, 0, 0.000)",
                 "wire_width": 6, "bus_width": 12},
                {"name": "Speaker", "clearance": 0.25, "track_width": 0.8,
                 "via_diameter": 1.0, "via_drill": 0.5, "diff_pair_gap": 0.25,
                 "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25,
                 "microvia_diameter": 0.3, "microvia_drill": 0.1,
                 "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
                 "schematic_color": "rgba(0, 0, 0, 0.000)",
                 "wire_width": 6, "bus_width": 12},
            ],
            "meta": {"version": 3},
            "net_colors": None,
            "netclass_assignments": None,
            "netclass_patterns": [{"netclass": "Power", "pattern": n} for n in POWER]
            + [{"netclass": "Speaker", "pattern": n} for n in SPEAKER],
        },
    }
    with open(PRO, "w") as f:
        json.dump(pro, f, indent=2)


def check_bodies():
    """The module bodies must not touch each other or the terminals."""
    boxes = dict(BODIES)
    boxes.update(TALL)
    names = list(boxes)
    bad = False
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ax0, ay0, ax1, ay1 = boxes[a]
            bx0, by0, bx1, by1 = boxes[b]
            gx = max(bx0 - ax1, ax0 - bx1)
            gy = max(by0 - ay1, ay0 - by1)
            gap = max(gx, gy)
            if gap < (0.5 if a in TALL and b in TALL else MIN_GAP):
                print(f"  too close: {a} / {b}: {gap:.2f} mm")
                bad = True
    print("bodies: ok" if not bad else "bodies: CHECK")


def place():
    board = pcbnew.NewBoard(PCB)
    nets = {}
    for name in NETS:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n

    fps = {}
    for ref, lib, name, x, y, rot, value in PARTS:
        fp = pcbnew.FootprintLoad(lib, name)
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.SetPosition(pt(x, y))
        fp.SetOrientationDegrees(rot)
        board.Add(fp)
        fps[ref] = fp

    for name, pads in NETS.items():
        for ref, num in pads:
            pad = fps[ref].FindPadByNumber(num)
            assert pad is not None, (ref, num)
            pad.SetNet(nets[name])

    # keep the reference designators small and out of the way
    for fp in fps.values():
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        fp.Reference().SetTextThickness(mm(0.12))
        fp.Value().SetVisible(False)
    fps["C1"].Reference().SetPosition(pt(50.3, 14.0))
    # resistor names inside their bodies
    for ref in ("R1", "R2", "R3", "R4", "R5"):
        fp = fps[ref]
        a, b = [p_.GetPosition() for p_ in fp.Pads()]
        fp.Reference().SetPosition(pcbnew.VECTOR2I((a.x + b.x) // 2, (a.y + b.y) // 2))
    # mounting holes: only the hole matters, the screw heads clear the modules
    for ref in ("H1", "H2", "H4", "H5"):
        for item in list(fps[ref].GraphicalItems()):
            if item.GetLayer() == pcbnew.F_CrtYd:
                fps[ref].Remove(item)
    # keep traces 0.7 mm away from the board edge
    k = 0.7
    for x0, y0, x1, y1 in [(0, 0, W, k), (0, H - k, W, H), (0, 0, k, H), (W - k, 0, W, H)]:
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
        z.SetDoNotAllowCopperPour(False)
        cu = pcbnew.LSET(); cu.AddLayer(pcbnew.F_Cu); cu.AddLayer(pcbnew.B_Cu)
        z.SetLayerSet(cu)
        ol = z.Outline(); ol.NewOutline()
        for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
            ol.Append(mm(x + OX), mm(y + OY))
        board.Add(z)
    for ref in ("H1", "H2", "H4", "H5", "J1", "J2", "J3", "J4", "J5", "J6", "J7", "U2"):
        fps[ref].Reference().SetVisible(False)

    # outline with rounded corners
    r = 2.0
    segs = [((r, 0), (W - r, 0)), ((W, r), (W, H - r)),
            ((W - r, H), (r, H)), ((0, H - r), (0, r))]
    for a, b in segs:
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pt(*a)); s.SetEnd(pt(*b))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
        board.Add(s)
    for cx, cy, sx, sy in [(r, r, 0, r), (W - r, r, W - r, 0),
                           (W - r, H - r, W, H - r), (r, H - r, r, H)]:
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetCenter(pt(cx, cy)); s.SetStart(pt(sx, sy))
        s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
        board.Add(s)

    for text, x, y, size, rot in LABELS:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(text)
        t.SetPosition(pt(x, y))
        t.SetLayer(pcbnew.F_SilkS)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        t.SetTextThickness(mm(size * 0.15))
        t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
        board.Add(t)

    for name, (x0, y0, x1, y1) in BODIES.items():
        r_ = pcbnew.PCB_SHAPE(board)
        r_.SetShape(pcbnew.SHAPE_T_RECT)
        r_.SetStart(pt(x0, y0)); r_.SetEnd(pt(x1, y1))
        r_.SetLayer(pcbnew.Dwgs_User); r_.SetWidth(mm(0.15))
        board.Add(r_)
        t = pcbnew.PCB_TEXT(board)
        t.SetText(name); t.SetLayer(pcbnew.Dwgs_User)
        t.SetPosition(pt((x0 + x1) / 2, max(y0, 0) + 1.5))
        t.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        board.Add(t)
    check_bodies()

    board.Save(PCB)
    write_project()
    board = pcbnew.LoadBoard(PCB)  # picks up the net classes
    classes = board.GetDesignSettings().m_NetSettings.m_NetClasses
    for name in POWER:
        board.FindNet(name).SetNetClass(classes["Power"])
    for name in SPEAKER:
        board.FindNet(name).SetNetClass(classes["Speaker"])
    board.BuildConnectivity()
    ok = pcbnew.ExportSpecctraDSN(board, DSN)
    print("placed", PCB, "dsn", ok)


def add_zone(board, net, layer, corners, priority=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(board.FindNet(net))
    ol = z.Outline()
    ol.NewOutline()
    for x, y in corners:
        ol.Append(mm(x + OX), mm(y + OY))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefSpokeWidth(mm(1.0))
    z.SetThermalReliefGap(mm(0.4))
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.25))
    z.SetAssignedPriority(priority)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)
    return z


def parse_sexpr(text):
    """Tiny s-expression parser (enough for Specctra session files)."""
    import re
    tokens = re.findall(r'"[^"]*"|\(|\)|[^\s()]+', text)
    stack = [[]]
    for t in tokens:
        if t == "(":
            stack.append([])
        elif t == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(t.strip('"'))
    return stack[0][0]


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def import_ses(board, path):
    """Adds the wires and vias of a Freerouting session (KiCad 7 has no
    scriptable SES import)."""
    ses = parse_sexpr(open(path).read())
    routes = find(ses, "routes")[0]
    res = find(routes, "resolution")[0]
    scale = {"um": 1000.0, "mm": 1e6, "mil": 25400.0}[res[1]] / float(res[2])  # nm per unit
    layers = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    vias = {}
    for ps in find(find(routes, "library_out")[0], "padstack"):
        circle = find(find(ps, "shape")[0], "circle")[0]
        vias[ps[1]] = int(float(circle[2]) * scale)
    count = 0
    for net in find(find(routes, "network_out")[0], "net"):
        ni = board.FindNet(net[1])
        for wire in find(net, "wire"):
            path_ = find(wire, "path")[0]
            layer, width = layers[path_[1]], int(float(path_[2]) * scale)
            xy = [float(v) for v in path_[3:]]
            pts = [(int(xy[i] * scale), int(-xy[i + 1] * scale)) for i in range(0, len(xy), 2)]
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(x1, y1)); t.SetEnd(pcbnew.VECTOR2I(x2, y2))
                t.SetWidth(width); t.SetLayer(layer); t.SetNet(ni)
                board.Add(t); count += 1
        for via in find(net, "via"):
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pcbnew.VECTOR2I(int(float(via[2]) * scale), int(-float(via[3]) * scale)))
            d = vias[via[1]]
            v.SetWidth(d)
            v.SetDrill(d // 2)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            v.SetNet(ni)
            board.Add(v); count += 1
    return count


def finish():
    board = pcbnew.LoadBoard(PCB)
    for t in list(board.GetTracks()):
        board.Remove(t)
    print("ses items", import_ses(board, SES))
    e = 0.3
    full = [(e, e), (W - e, e), (W - e, H - e), (e, H - e)]
    # GND plane on the bottom, 5 V plane on the top along the power strip
    # between USB-C input, LED terminal and distribution header (LED current).
    add_zone(board, "GND", pcbnew.B_Cu, full)
    add_zone(board, "+5V", pcbnew.F_Cu, POWER_ZONE)
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() == "GND" and fp.GetReference() not in ("J2", "J4"):
                pad.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(PCB)
    pcbnew.WriteDRCReport(board, os.path.join(HW, "drc.rpt"), pcbnew.EDA_UNITS_MILLIMETRES, True)
    print("finished", PCB)


if __name__ == "__main__":
    {"place": place, "finish": finish}[sys.argv[1]]()
