import pandas as pd
import openpyxl
from io import BytesIO
from copy import copy
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows

def create_output_excel(calculated_df: pd.DataFrame, raw_wb: openpyxl.Workbook, raw_sheet_name: str) -> BytesIO:
    new_wb = openpyxl.Workbook()
    new_wb.remove(new_wb.active)
    ws = new_wb.create_sheet("Calculated Salary")

    for r_idx, row in enumerate(dataframe_to_rows(calculated_df, index=False, header=True), 1):
        for c_idx, value in enumerate(row, 1):
            ws.cell(row=r_idx + 1, column=c_idx, value=value)

    max_col = ws.max_column
    max_row = ws.max_row

    base_font = Font(name="Times New Roman", size=10)
    header_font = Font(name="Times New Roman", size=10, bold=True)

    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)
    thin_border = Border(left=Side(style="thin"), right=Side(style="thin"),
                         top=Side(style="thin"), bottom=Side(style="thin"))

    fill_basic  = PatternFill("solid", fgColor="C00000")   
    fill_bonus  = PatternFill("solid", fgColor="FFC000")   
    fill_others = PatternFill("solid", fgColor="FFFF00")  

    amount_format = "#,##0.00"

    def style_merged_range(ws, cell_range, fill_color):
        for row in ws[cell_range]:
            for cell in row:
                cell.fill = fill_color
                cell.font = header_font
                cell.alignment = center
                cell.border = thin_border

    ws.merge_cells("C1:E1")
    ws["C1"] = "BASIC SALARY"
    style_merged_range(ws, "C1:E1", fill_basic)

    ws.merge_cells("F1:J1")
    ws["F1"] = "MONTHLY SALES TARGET BONUS"
    style_merged_range(ws, "F1:J1", fill_bonus)

    ws.merge_cells("K1:M1")
    ws["K1"] = "OTHERS"
    style_merged_range(ws, "K1:M1", fill_others)

    ws["N1"] = "TOTAL"
    style_merged_range(ws, "N1:N1", fill_others)

    for col in range(1, max_col + 1):
        cell = ws.cell(row=2, column=col)
        cell.font = header_font
        cell.alignment = center
        cell.border = thin_border
        if cell.value == "Achievement Rate":
            cell.value = "Achieving Rate (%)"

    promoter_col = None
    customer_col = None
    rate_col = None

    for col in range(1, max_col + 1):
        header = ws.cell(row=2, column=col).value
        if header == "Promoter":
            promoter_col = col
        if header == "Customer":
            customer_col = col
        if header == "Achieving Rate (%)":
            rate_col = col

    for row in ws.iter_rows(min_row=3, max_row=max_row, max_col=max_col):
        for cell in row:
            col_idx = cell.column
            cell.font = base_font
            cell.border = thin_border
            if col_idx in (promoter_col, customer_col):
                cell.alignment = left_align
            else:
                cell.alignment = center

    if rate_col:
        for row in range(3, max_row + 1):
            cell = ws.cell(row=row, column=rate_col)
            if cell.value is not None and isinstance(cell.value, (int, float)):
                cell.value = cell.value / 100
                cell.number_format = "0%"

    amount_columns = {
        "Rate/day", "Basic Amount", "Target", "Achievement",
        "Base", "Bonus Amount", "Route Compliance",
        "New Product Penetration", "Transport", "Total"
    }

    for col in range(1, max_col + 1):
        header = ws.cell(row=2, column=col).value
        if header in amount_columns or "Amount" in str(header or ""):
            for row in range(3, max_row + 1):
                cell = ws.cell(row=row, column=col)
                if cell.value is not None:
                    cell.number_format = amount_format

    COLUMN_WIDTHS = {
        "Customer": 28,
        "Promoter": 20,
        "Rate/day": 12,
        "Work Days": 9,
        "Basic Amount": 12,
        "Target": 16,
        "Achievement": 17,
        "Achieving Rate (%)": 12,
        "Base": 12,
        "Bonus Amount": 12,
        "Route Compliance": 14,
        "New Product Penetration": 16,
        "Transport": 12,
        "Total": 13,
    }

    for col in range(1, max_col + 1):
        header = ws.cell(row=2, column=col).value
        if header in COLUMN_WIDTHS:
            ws.column_dimensions[get_column_letter(col)].width = COLUMN_WIDTHS[header]
        else:
            ws.column_dimensions[get_column_letter(col)].width = 14

    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 32
    for r in range(3, max_row + 1):
        ws.row_dimensions[r].height = 22

    note_row = max_row + 2
    note_text = "Salary = basic salary + monthly sales target bonus + route compliance bonus + new product penetration bonus + transport."
    note_cell = ws.cell(row=note_row, column=1, value=note_text)
    note_cell.font = Font(name="Times New Roman", size=11)
    note_cell.alignment = center
    ws.merge_cells(start_row=note_row, start_column=1, end_row=note_row, end_column=max_col)

    raw_sheet = raw_wb[raw_sheet_name]
    new_sheet = new_wb.create_sheet("Raw Details")
    for row in raw_sheet.iter_rows():
        for cell in row:
            new_cell = new_sheet.cell(row=cell.row, column=cell.column, value=cell.value)
            if cell.has_style:
                new_cell.font = copy(cell.font)
                new_cell.border = copy(cell.border)
                new_cell.fill = copy(cell.fill)
                new_cell.number_format = copy(cell.number_format)
                new_cell.protection = copy(cell.protection)
                new_cell.alignment = copy(cell.alignment)

    for col in range(1, raw_sheet.max_column + 1):
        new_sheet.column_dimensions[get_column_letter(col)].width = \
            raw_sheet.column_dimensions[get_column_letter(col)].width or 12

    for row_num in range(1, raw_sheet.max_row + 1):
        new_sheet.row_dimensions[row_num].height = raw_sheet.row_dimensions[row_num].height or 15

    output_io = BytesIO()
    new_wb.save(output_io)
    output_io.seek(0)
    return output_io