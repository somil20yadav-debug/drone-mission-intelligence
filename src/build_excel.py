"""Excel workbook (openpyxl), formatted, Power-BI-import ready.
Run: python3 src/build_excel.py  ->  drone_analytics.xlsx"""
import pathlib

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAVY_FILL = PatternFill("solid", fgColor="12355B")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=10)
TITLE_FONT = Font(color="12355B", bold=True, size=14)


def add_sheet(wb, title, df, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title
    ws.append(list(df.columns))
    for cell in ws[1]:
        cell.fill, cell.font = NAVY_FILL, HEADER_FONT
    for row in df.itertuples(index=False):
        ws.append(list(row))
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for i, col in enumerate(df.columns, 1):
        width = min(26, max(11, len(str(col)) + 2))
        ws.column_dimensions[get_column_letter(i)].width = width
    return ws


def main():
    summary = pd.read_csv(ROOT / "data" / "mission_summary.csv")
    risk = pd.read_csv(ROOT / "data" / "derived" / "risk_assessment.csv")
    batt = pd.read_csv(ROOT / "data" / "derived" / "battery_health.csv")
    per_min = pd.read_csv(ROOT / "data" / "derived" / "telemetry_per_minute.csv")

    wb = Workbook()
    ws = wb.active
    ws.title = "README"
    notes = [
        ("Drone Mission Intelligence — workbook", TITLE_FONT),
        ("SYNTHETIC sample telemetry (seeded generator, seed 42). "
         "Not real flight logs — see project README.", None),
        ("Sheets: Mission_Summary (1 row/mission), Risk_Assessment, "
         "Battery_Health, Telemetry_Per_Minute (Power BI fact table), "
         "Data_Dictionary.", None),
        ("Power BI: Get Data > Excel > select Mission_Summary, "
         "Risk_Assessment, Battery_Health, Telemetry_Per_Minute. "
         "Model + DAX in dashboard/.", None),
    ]
    for i, (text, font) in enumerate(notes, 1):
        ws.cell(row=i, column=1, value=text)
        if font:
            ws.cell(row=i, column=1).font = font
    ws.column_dimensions["A"].width = 110

    ws_sum = add_sheet(wb, "Mission_Summary", summary)
    add_sheet(wb, "Risk_Assessment", risk)
    add_sheet(wb, "Battery_Health", batt)
    add_sheet(wb, "Telemetry_Per_Minute", per_min)

    dictionary = pd.DataFrame([
        ("mission_id", "Mission identifier M001-M030"),
        ("drain_pct_per_min", "Battery % used per flight minute"),
        ("efficiency_m_per_battery_pct", "Metres flown per 1% battery"),
        ("max_altitude_m", "Peak altitude AGL; check limit 120 m"),
        ("max_distance_home_m", "Peak distance from home; VLOS warn 500 m"),
        ("battery_end_pct", "Landing battery; reserve target >=30%"),
        ("risk_score", "Pre-flight risk 0-100 (src/risk.py)"),
        ("health_pct", "Usable / nameplate capacity %"),
        ("avg_sag_v", "Mean loaded-voltage sag below open-circuit"),
    ], columns=["column", "meaning"])
    add_sheet(wb, "Data_Dictionary", dictionary)

    # Conditional formatting: highlight reserve breaches + altitude breaches
    cols = {c: get_column_letter(i + 1) for i, c in enumerate(summary.columns)}
    red = PatternFill("solid", fgColor="F8CBCC")
    n = len(summary) + 1
    ws_sum.conditional_formatting.add(
        f"{cols['battery_end_pct']}2:{cols['battery_end_pct']}{n}",
        CellIsRule(operator="lessThan", formula=["30"], fill=red))
    ws_sum.conditional_formatting.add(
        f"{cols['max_altitude_m']}2:{cols['max_altitude_m']}{n}",
        CellIsRule(operator="greaterThan", formula=["120"], fill=red))
    ws_sum.conditional_formatting.add(
        f"{cols['drain_pct_per_min']}2:{cols['drain_pct_per_min']}{n}",
        ColorScaleRule(start_type="min", start_color="D9EAD3",
                       end_type="max", end_color="F4CCCC"))

    out = ROOT / "drone_analytics.xlsx"
    wb.save(out)
    print(f"Written {out.name}: {wb.sheetnames}")


if __name__ == "__main__":
    main()
