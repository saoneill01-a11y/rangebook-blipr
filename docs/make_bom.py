"""Build docs/BLIPR_BOM.xlsx: the parts that end up inside one BLIPR, with what they cost to buy.

Run:  python docs/make_bom.py
Leaves out bench and workshop supplies (hot glue, filament, breadboard and jumpers, hookup wire,
heat-shrink). Prices are estimates before shipping and tax, except where noted; the PCB is the real
order: about $100 for the 5-board minimum.
"""
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "BLIPR_BOM.xlsx")
AMZ = "https://www.amazon.com/s?k="
DK = "https://www.digikey.com/en/products/result?keywords="

# (part, where it goes / refs, qty used, you buy, supplier, part no., cost, link, note)
SECTIONS = [
    ("Main electronics", [
        ("Radar module RFbeam K-LC5-RFB-00C (3.3 V)", "Front of the case", 1, "1", "DigiKey", "2012-K-LC5-RFB-00C-ND", 45.00,
         DK + "K-LC5-RFB-00C", "Order the -00C (3.3 V) version."),
        ("RB BLIPR circuit board v1.2", "Main board", 1, "5 (order minimum)", "PCBWay", "RBBLIPR_PCB_v1.2_gerbers.zip", 100.00,
         "https://www.pcbway.com/orderonline.aspx", "Actual order: about $100 for 5 boards with shipping, $20 a board."),
        ("Teensy 4.1 with pins", "U5 (socket)", 1, "1", "Amazon", "B08CTM3279", 40.22,
         "https://www.amazon.com/dp/B08CTM3279", "The one used in the build. PJRC sells it direct for $35.50 (TEENSY41_PINS)."),
        ("ESP32-C3 SuperMini, 16-pin", "U4 (socket)", 1, "5-pack", "Amazon (ACEIRMC)", "B0FQ9VTL9K", 18.99,
         "https://www.amazon.com/dp/B0FQ9VTL9K", "The one used in the build. Bluetooth link to Range Book."),
        ("0.96\" OLED display, SSD1306 I2C, 4-pin", "Under the lid, wired to J3", 1, "5-pack", "Amazon (Hosyond)", "B09T6SJBV5", 14.99,
         "https://www.amazon.com/dp/B09T6SJBV5", "The one used in the build."),
        ("microSD card, 32 GB, A1", "In the Teensy", 1, "1", "Amazon", "SanDisk / Samsung 32GB A1", 7.00,
         AMZ + "microSD+card+32GB+A1", "Stores shot recordings."),
    ]),
    ("Power", [
        ("18650 battery holder, 5 V boost, power button, USB-C", "BT1, in the base", 1, "2-pack (1-holder)", "Amazon (FORIOT)", "B0CJR1Y967", 12.89,
         "https://www.amazon.com/dp/B0CJR1Y967", "The one used in the build. Its button is BLIPR's on/off switch."),
        ("18650 cell, button top, name brand", "In the holder", 1, "1", "Battery retailer", "Samsung / Molicel / LG", 10.00,
         AMZ + "18650+battery+button+top+Samsung+Molicel", "Avoid '9900 mAh' fakes."),
    ]),
    ("Circuit board parts", [
        ("Op-amp Microchip MCP6022-E/P, DIP-8", "U1, U2", 2, "4 (2 spare)", "DigiKey", "MCP6022-E/P", 7.44,
         "https://www.digikey.com/en/products/detail/microchip-technology/MCP6022-E-P/683219", "$1.86 each."),
        ("3.3 V regulator Microchip MCP1700-3302E/TO", "U3", 1, "2 (1 spare)", "DigiKey", "MCP1700-3302E/TO", 1.00,
         "https://www.digikey.com/en/products/detail/microchip-technology/MCP1700-3302E-TO/652680", ""),
        ("DIP-8 IC socket", "U1, U2", 2, "pack", "Amazon / AliExpress", "DIP 8 pin IC socket", 6.00,
         AMZ + "DIP+8+pin+IC+socket", ""),
        ("Female header strip, 2.54 mm", "Teensy 2 x 24, ESP32 2 x 8, J4 1 x 4, radar plug 1 x 5", 1, "pack", "Amazon / AliExpress", "female header pins 2.54mm", 6.00,
         AMZ + "female+header+pins+2.54mm", ""),
        ("Resistors, 1/4 W (assortment kit)", "R1-R25: 10, 100, 330, 470, 1k, 4.7k, 10k, 100k", 25, "kit", "Amazon / AliExpress", "resistor assortment kit 1/4W", 8.50,
         AMZ + "resistor+assortment+kit+1%2F4W", "R25 (10k) goes on the battery holder's + tab."),
        ("Ceramic capacitors, 5 mm spacing (assortment kit)", "1 nF x2, 10 nF x4, 100 nF x5, 1 uF x8", 19, "kit", "Amazon / AliExpress", "ceramic capacitor assortment kit", 9.00,
         AMZ + "ceramic+capacitor+assortment+kit", ""),
        ("Electrolytic capacitors, 10 V+ (assortment kit)", "C4, C7, C10 (10 uF); C3 (100 uF, 6.3 mm max)", 4, "kit", "Amazon / AliExpress", "electrolytic capacitor assortment kit", 12.50,
         AMZ + "electrolytic+capacitor+assortment+kit", ""),
        ("470 uF electrolytic, 10 V, 8 mm, 3.5 mm spacing", "C27, C29", 2, "2", "DigiKey", "Nichicon UKA1A471MPD1TD", 1.30,
         DK + "UKA1A471MPD1TD", "5 V noise filters."),
        ("22 uH inductor, 1 A, radial drum", "L1, L2", 2, "2", "DigiKey", "Wurth 744772220", 2.30,
         DK + "744772220", "5 V noise filters."),
        ("Schottky diode 1N5817", "D1", 1, "pack", "Amazon / AliExpress", "1N5817", 6.00,
         AMZ + "1N5817+schottky+diode", ""),
    ]),
    ("Case hardware", [
        ("M3 heat-set inserts, 4.6-5 mm OD", "4 lid corners, 4 board posts", 8, "pack", "Amazon / AliExpress", "M3 heat set inserts", 9.00,
         AMZ + "M3+heat+set+inserts+brass", ""),
        ("M3 screw assortment", "4 x M3x8 lid, 4 x M3x6 board, 4 x M3x6 self-tapping battery holder", 12, "kit", "Amazon / AliExpress", "M3 screw assortment kit", 10.00,
         AMZ + "M3+screw+assortment+kit", ""),
        ("M2 x 4 mm screws", "OLED to the lid", 4, "pack", "Amazon / AliExpress", "M2 screw assortment", 5.50,
         AMZ + "M2+screw+assortment+kit", ""),
        ("1/4-20 heat-set insert, 13 mm or shorter", "Tripod mount", 1, "pack", "Amazon / AliExpress", "1/4-20 heat set threaded insert", 8.00,
         AMZ + "1%2F4-20+heat+set+threaded+insert", ""),
    ]),
    ("Sensor pod (optional)", [
        ("Adafruit SHT45 temperature + humidity", "In the pod", 1, "1", "Adafruit", "Adafruit 5665", 12.50,
         "https://www.adafruit.com/product/5665", ""),
        ("DFRobot Gravity 10-DoF IMU (BMI323 + BMM350 + BMP581)", "In the pod", 1, "1", "DFRobot", "SEN0696", 19.90,
         "https://www.dfrobot.com/product-3126.html", "Level, compass, air pressure."),
        ("STEMMA QT cable to male pins, 150 mm", "J4 to SHT45, SHT45 to DFRobot", 2, "2", "Adafruit", "Adafruit 4209", 1.90,
         "https://www.adafruit.com/product/4209", ""),
        ("M2.5 x 6 mm brass screws", "SHT45 and pod roof", 8, "pack", "Amazon / AliExpress", "M2.5 x 6mm brass pan head", 6.50,
         AMZ + "M2.5+x+6mm+brass+pan+head+screws", "Brass: they sit by the compass."),
        ("M3 x 6 mm brass screws", "DFRobot board", 2, "pack", "Amazon / AliExpress", "M3 x 6mm brass screws", 5.50,
         AMZ + "M3+x+6mm+brass+screws", "Brass: they sit by the compass."),
    ]),
]

HEAD = ["Part", "Where it goes", "Qty in BLIPR", "You buy", "Supplier", "Part no. / search", "Cost", "Link", "Notes"]
WIDTHS = [44, 40, 11, 16, 20, 30, 11, 8, 40]
TEAL, YEL = "0E5A61", "FFC400"
thin = Side(style="thin", color="C8CFC9")
B = Border(top=thin, bottom=thin, left=thin, right=thin)

wb = openpyxl.Workbook(); ws = wb.active; ws.title = "BLIPR BOM"
ws["A1"] = "BLIPR radar chronograph: parts list (one build)"
ws["A1"].font = Font(bold=True, size=16, color=TEAL)
ws["A2"] = ("Parts that end up inside BLIPR, with what they cost to buy (Amazon prices for the Teensy, ESP32, OLED and battery holder as of Dec 5, 2026). Bench and workshop supplies (hot glue, filament, "
            "breadboard and jumpers, hookup wire, heat-shrink) are left out. Costs are estimates before tax; the circuit "
            "board is the real order. Blue cells can be edited.")
ws["A2"].alignment = Alignment(wrap_text=True, vertical="top"); ws.merge_cells("A2:I2"); ws.row_dimensions[2].height = 32
r = 4
for c, h in enumerate(HEAD, 1):
    cell = ws.cell(r, c, h); cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor=TEAL)
    cell.alignment = Alignment(vertical="center", wrap_text=True); cell.border = B
ws.freeze_panes = "A5"
r += 1
sec_rows = {}
for name, rows in SECTIONS:
    cell = ws.cell(r, 1, name); cell.font = Font(bold=True, size=12, color="121418")
    for c in range(1, 10): ws.cell(r, c).fill = PatternFill("solid", fgColor="FFF3CC"); ws.cell(r, c).border = B
    r += 1; first = r
    for part, where, qty, buy, sup, pn, cost, link, note in rows:
        vals = [part, where, qty, buy, sup, pn, cost, "Open" if link else "", note]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(r, c, v); cell.border = B
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(r, 3).font = Font(color="0000FF"); ws.cell(r, 3).alignment = Alignment(horizontal="center", vertical="top")
        ws.cell(r, 7).font = Font(color="0000FF"); ws.cell(r, 7).number_format = '"$"#,##0.00'
        if link:
            ws.cell(r, 8).hyperlink = link; ws.cell(r, 8).font = Font(color="0563C1", underline="single")
        r += 1
    sec_rows[name] = (first, r - 1)
    lab = ws.cell(r, 6, "Subtotal"); lab.font = Font(bold=True); lab.alignment = Alignment(horizontal="right")
    t = ws.cell(r, 7, "=SUM(G%d:G%d)" % (first, r - 1)); t.font = Font(bold=True); t.number_format = '"$"#,##0.00'
    sec_rows[name] = (first, r - 1, r)
    r += 2

subs = {k: "G%d" % v[2] for k, v in sec_rows.items()}
core = [subs[k] for k in subs if not k.startswith("Sensor")]
totals = [
    ("BLIPR without the sensor pod", "=" + "+".join(core)),
    ("Sensor pod (optional)", "=" + subs["Sensor pod (optional)"]),
    ("Total, first BLIPR with sensor pod", "=G%d+G%d" % (r, r + 1)),
    ("Each extra BLIPR from the same order (no PCB, kits or spares to buy again; approx.)", None),
]
for i, (lbl, f) in enumerate(totals):
    a = ws.cell(r + i, 1, lbl); a.font = Font(bold=True, size=12 if i == 2 else 11)
    ws.merge_cells(start_row=r + i, start_column=1, end_row=r + i, end_column=6)
    if f:
        c = ws.cell(r + i, 7, f); c.font = Font(bold=True, size=12 if i == 2 else 11); c.number_format = '"$"#,##0.00'
        if i == 2:
            for cc in range(1, 8): ws.cell(r + i, cc).fill = PatternFill("solid", fgColor=YEL)
extra_row = r + 3
# per-unit parts you'd buy again for another BLIPR: radar, Teensy, ESP32 pack share, OLED, microSD, holder, cell, 470 uF, inductors, op-amps (already have spares) ...
ws.cell(extra_row, 7, "=G%d+G%d+G%d/5+G%d/5+G%d+G%d/2+G%d+G%d+G%d" % (
    sec_rows["Main electronics"][0], sec_rows["Main electronics"][0] + 2, sec_rows["Main electronics"][0] + 3,
    sec_rows["Main electronics"][0] + 4, sec_rows["Main electronics"][0] + 5,
    sec_rows["Power"][0], sec_rows["Power"][0] + 1,
    sec_rows["Circuit board parts"][0] + 7, sec_rows["Circuit board parts"][0] + 8)).number_format = '"$"#,##0.00'
ws.cell(extra_row, 7).font = Font(bold=True)
ws.cell(extra_row + 1, 1, "Extra BLIPR = radar, Teensy, microSD, cell, the 470 uF caps and inductors, plus its share of the multi-packs (1/5 of the ESP32 "
        "and OLED packs, 1/2 of the battery holder pack). The spare board, op-amps, regulator and kits cover the rest. Sensor pod not included.").font = Font(italic=True, color="5B645D")
ws.merge_cells(start_row=extra_row + 1, start_column=1, end_row=extra_row + 1, end_column=9)

for i, w in enumerate(WIDTHS, 1): ws.column_dimensions[get_column_letter(i)].width = w
ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(OUT); print("wrote", OUT)
