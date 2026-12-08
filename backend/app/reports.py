from __future__ import annotations

from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def excel_report(data: dict) -> bytes:
    wb = Workbook(); ws = wb.active; ws.title = "Executive Summary"
    navy = "18324A"; teal = "168A8A"
    ws.append(["BUILDOPT — ENGINEERING SUMMARY"]); ws["A1"].font = Font(size=16, bold=True, color="FFFFFF"); ws["A1"].fill = PatternFill("solid", fgColor=navy)
    for key, value in [
        ("Project", data["project"]["name"]), ("Data", data["project"]["data_classification"]),
        ("Built-up area (m²)", data["project"]["built_up_area_m2"]), ("Estimated cost (INR)", data["boq"]["totals"]["grand_total"]),
        ("CPM duration (days)", data["schedule"]["project_duration_days"]), ("Resource-feasible duration (days)", data["optimization"]["duration_days"]),
        ("CPI", data["evm"]["cpi"]), ("SPI", data["evm"]["spi"]),
    ]: ws.append([key, value])
    q = wb.create_sheet("Quantity Takeoff"); q.append(["Code", "Component", "Unit", "Quantity", "Formula", "Assumption"])
    for row in data["quantities"]["items"]: q.append([row["code"], row["component"], row["unit"], row["quantity"], row["formula"], row["assumption"]])
    b = wb.create_sheet("BOQ"); b.append(["Code", "Description", "Unit", "Quantity", "Direct unit cost", "Total cost", "Rate source"])
    for row in data["boq"]["items"]: b.append([row["item_code"], row["description"], row["unit"], row["quantity"], row["direct_unit_cost"], row["total_cost"], row["rate_source"]])
    s = wb.create_sheet("CPM Schedule"); s.append(["ID", "WBS", "Activity", "Duration", "ES", "EF", "LS", "LF", "Float", "Critical"])
    for row in data["schedule"]["activities"]: s.append([row["id"], row["wbs"], row["description"], row["duration"], row["es"], row["ef"], row["ls"], row["lf"], row["total_float"], row["critical"]])
    for sheet in wb.worksheets:
        sheet.freeze_panes = "A2"; sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]: cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor=teal)
        for col in sheet.columns:
            letter = col[0].column_letter; sheet.column_dimensions[letter].width = min(48, max(12, max(len(str(c.value or "")) for c in col) + 2))
    output = BytesIO(); wb.save(output); return output.getvalue()


def pdf_report(data: dict) -> bytes:
    output = BytesIO(); doc = SimpleDocTemplate(output, pagesize=A4, rightMargin=16*mm, leftMargin=16*mm, topMargin=16*mm, bottomMargin=16*mm)
    styles = getSampleStyleSheet(); story = [Paragraph("BuildOpt Project Controls Report", styles["Title"]), Paragraph(data["project"]["name"], styles["Heading2"]), Paragraph("Synthetic, reproducible demonstration case — not a structural design certificate or commercial quotation.", styles["Italic"]), Spacer(1, 8)]
    metrics = [
        ["Metric", "Calculated result"], ["Built-up area", f"{data['project']['built_up_area_m2']:,.0f} m²"],
        ["Estimated cost", f"INR {data['boq']['totals']['grand_total']/1_000_000:,.2f} million"],
        ["CPM duration", f"{data['schedule']['project_duration_days']} days"], ["Resource-feasible duration", f"{data['optimization']['duration_days']} days"],
        ["Critical activities", str(data['schedule']['critical_count'])], ["CPI / SPI", f"{data['evm']['cpi']:.3f} / {data['evm']['spi']:.3f}"],
        ["P80 cost", f"INR {data['risk']['p80_cost']/1_000_000:,.2f} million"],
    ]
    table = Table(metrics, colWidths=[65*mm, 90*mm]); table.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#18324A")), ("TEXTCOLOR", (0,0), (-1,0), colors.white), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#CBD5E1")), ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"), ("PADDING", (0,0), (-1,-1), 6)])); story.append(table)
    story.extend([Spacer(1, 12), Paragraph("Management priorities", styles["Heading2"])])
    for rec in data["recommendations"]: story.append(Paragraph(f"<b>{rec['priority']} — {rec['problem']}.</b> {rec['evidence']} {rec['action']}", styles["BodyText"])); story.append(Spacer(1, 4))
    doc.build(story); return output.getvalue()

