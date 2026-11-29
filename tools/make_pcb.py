#!/usr/bin/env python3
"""
Builds the KiCad board of the word clock controller (ESP32 D1 mini on a
WeMos D1 mini socket, DFPlayer Mini, BME280, LED strip terminal).

Same circuit as the board this fork was developed on (hardware.kicad_sch of
Max), plus a terminal for the speaker.

Steps (needs KiCad 7+ with its Python module and Java for Freerouting):

    python3 tools/make_pcb.py place      # hardware/wortuhr-platine.kicad_pcb, unrouted
    java -jar freerouting.jar -de hardware/wortuhr-platine.dsn \
         -do hardware/wortuhr-platine.ses -mp 30
    python3 tools/make_pcb.py finish     # import routes, ground/5V planes, fill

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

W, H = 62.5, 52.0  # board outline in mm

mm = pcbnew.FromMM


# the board sits in the middle of the A4 sheet, so it prints 1:1 without
# being clipped by the printer margins
OX, OY = 118.0, 80.0


def pt(x, y):
    return pcbnew.VECTOR2I(mm(x + OX), mm(y + OY))


# reference, library, footprint, x, y, rotation, value
PARTS = [
    ("U1", OWN, "ESP32_D1_mini_Socket", 10.6, 4, 0, "ESP32 D1 mini"),
    ("IC1", OWN, "DFPlayer_Mini_Socket", 41.5, 9, 0, "DFPlayer Mini"),
    ("R2", f"{STD}/Resistor_THT.pretty", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", 44, 13.5, 0, "220"),
    ("R1", f"{STD}/Resistor_THT.pretty", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", 44, 21.5, 0, "3R9"),
    ("C1", f"{STD}/Capacitor_THT.pretty", "CP_Radial_D6.3mm_P2.50mm", 40.5, 38, 0, "220uF"),
    ("U2", f"{STD}/Connector_PinSocket_2.54mm.pretty", "PinSocket_1x04_P2.54mm_Vertical", 43.5, 31.5, 90, "BME280"),
    ("J1", f"{STD}/TerminalBlock_Phoenix.pretty", "TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal", 10.1, 47, 0, "LED"),
    ("J2", f"{STD}/Connector_PinHeader_2.54mm.pretty", "PinHeader_2x08_P2.54mm_Vertical", 25.5, 48.04, 90, "5V/GND"),
    ("J3", f"{STD}/TerminalBlock_Phoenix.pretty", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", 57.5, 42, 90, "Speaker"),
    ("H1", f"{STD}/MountingHole.pretty", "MountingHole_3.2mm_M3", 3.5, 3.5, 0, "M3"),
    ("H2", f"{STD}/MountingHole.pretty", "MountingHole_3.2mm_M3", W - 3.5, 3.5, 0, "M3"),
    ("H3", f"{STD}/MountingHole.pretty", "MountingHole_3.2mm_M3", 3.5, H - 3.5, 0, "M3"),
    ("H4", f"{STD}/MountingHole.pretty", "MountingHole_3.2mm_M3", W - 3.5, H - 3.5, 0, "M3"),
]

# net -> list of (reference, pad)
NETS = {
    "+5V": [("U1", "9"), ("IC1", "1"), ("U2", "1"), ("J1", "1"), ("C1", "1")]
    + [("J2", str(n)) for n in range(1, 16, 2)],
    "GND": [("U1", "10"), ("IC1", "7"), ("IC1", "10"), ("U2", "2"), ("J1", "2"), ("C1", "2")]
    + [("J2", str(n)) for n in range(2, 17, 2)],
    "LED_DATA": [("U1", "7"), ("J1", "3")],          # D8 / GPIO 5
    "SCL": [("U1", "14"), ("U2", "3")],              # D1 / GPIO 22
    "SDA": [("U1", "13"), ("U2", "4")],              # D2 / GPIO 21
    "DF_RX": [("U1", "4"), ("IC1", "2")],            # D5 / GPIO 18 -> DFPlayer RX
    "DF_TX": [("U1", "12"), ("IC1", "3")],           # D3 / GPIO 17 <- DFPlayer TX
    "BUSY": [("IC1", "16"), ("R2", "1")],
    "D0_BUSY": [("R2", "2"), ("U1", "3")],           # D0 / GPIO 26
    "SPK1": [("IC1", "8"), ("R1", "1")],
    "SPK_P": [("R1", "2"), ("J3", "1")],
    "SPK2": [("IC1", "6"), ("J3", "2")],
}
POWER = ("+5V", "GND")
SPEAKER = ("SPK1", "SPK_P", "SPK2")

# silkscreen labels: text, x, y, size, rotation
LABELS = [
    ("LED-Streifen", 15.18, 39.0, 0.9, 0),
    ("+5V", 10.1, 40.7, 0.9, 0), ("GND", 15.18, 40.7, 0.9, 0), ("DATA", 20.26, 40.7, 0.9, 0),
    ("GND", 46.7, 45.5, 0.8, 0), ("+5V", 46.7, 48.04, 0.8, 0),
    ("Verteiler +5V / GND", 34.4, 50.9, 0.9, 0),
    ("VIN", 43.5, 29.5, 0.8, 0), ("GND", 46.04, 29.5, 0.8, 0),
    ("SCL", 48.58, 29.5, 0.8, 0), ("SDA", 51.12, 29.5, 0.8, 0),
    ("BME280", 41.2, 31.5, 0.8, 90),
    ("Lautsprecher", 57.5, 32.6, 0.8, 0),
    ("ESP32 D1 mini  (USB unten)", 22.03, 29.0, 1.0, 0),
    ("Antenne steht oben über", 22.03, 1.4, 0.8, 0),
    ("Wortuhr mit Audio", 22.03, 32.4, 1.2, 0),
    ("github.com/maxlin1", 22.03, 34.5, 0.8, 0),
]

# Bodies of the plugged-in modules (x0, y0, x1, y1 in mm). They are bigger
# than their pin headers; drawn on Dwgs.User and checked for clearance.
BODIES = {
    # ESP32 D1 mini 31.4 x 39 mm, antenna above the board edge
    "ESP32 D1 mini": (10.6 - 4.27, 4 - 12.5, 10.6 + 27.13, 4 + 26.5),
    # DFPlayer Mini 20 x 20 mm around its pins
    "DFPlayer Mini": (41.5 - 1.11, 9 - 1.11, 41.5 + 18.89, 9 + 18.89),
    # BME280 board standing upright in its socket, about 10.5 mm wide
    "BME280": (43.5 + 3.81 - 5.25, 31.5 - 1.3, 43.5 + 3.81 + 5.25, 31.5 + 1.3),
    # electrolytic capacitor, 6.3 mm diameter
    "C1": (40.5 + 1.25 - 3.4, 38 - 3.4, 40.5 + 1.25 + 3.4, 38 + 3.4),
}
MIN_GAP = 1.5
STRIP_TOP = 43.0  # top edge of the 5 V plane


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
                {"name": "Default", "clearance": 0.25, "track_width": 0.4,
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
    # terminal blocks and the 2x8 header are tall as well
    boxes["J1"] = (10.1 - 2.54, 47 - 5.2, 10.1 + 12.7, 47 + 4.6)
    boxes["J2"] = (25.5 - 1.27, 48.04 - 2.54 - 1.27, 25.5 + 17.78 + 1.27, 48.04 + 1.27)
    boxes["J3"] = (57.5 - 5.2, 42 - 5.08 - 2.54, 57.5 + 4.6, 42 + 2.54)
    names = list(boxes)
    bad = False
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ax0, ay0, ax1, ay1 = boxes[a]
            bx0, by0, bx1, by1 = boxes[b]
            gx = max(bx0 - ax1, ax0 - bx1)
            gy = max(by0 - ay1, ay0 - by1)
            gap = max(gx, gy)
            if gap < (1.0 if {a, b} == {"J1", "J2"} else MIN_GAP):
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
    fps["C1"].Reference().SetPosition(pt(36.3, 38))
    for ref in ("H1", "H2", "H3", "H4", "J1", "J2", "J3", "U2"):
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
            # no GND traces on the top side of the LED power strip: they
            # would cut the 5 V plane (GND has the whole bottom side there)
            if net[1] == "GND" and layer == pcbnew.F_Cu and \
                    max(y for _, y in pts) > mm(STRIP_TOP + OY):
                continue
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
    # between the LED terminal and the distribution header (LED current).
    add_zone(board, "GND", pcbnew.B_Cu, full)
    add_zone(board, "+5V", pcbnew.F_Cu, [(e, STRIP_TOP), (45.2, STRIP_TOP), (45.2, H - e), (e, H - e)])
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() == "GND" and fp.GetReference() not in ("J1", "J2"):
                pad.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(PCB)
    pcbnew.WriteDRCReport(board, os.path.join(HW, "drc.rpt"), pcbnew.EDA_UNITS_MILLIMETRES, True)
    print("finished", PCB)


if __name__ == "__main__":
    {"place": place, "finish": finish}[sys.argv[1]]()
