import pandas as pd
import openpyxl
from io import BytesIO
from copy import copy
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows


def create_output_excel(
    calculated_df: pd.DataFrame,
    raw_wb: openpyxl.Workbook,
    raw_sheet_name: str
) -> BytesIO:

    new_wb = openpyxl.Workbook()
    new_wb.remove(new_wb.active)

    # -------------------------------
    # Calculated Salary Sheet
    # -------------------------------
    ws = new_wb.create_sheet("Calculated Salary")

    # Leave first row for grouped headers
    ws.append([""] * len(calculated_df.columns))

    # Write dataframe headers + data
    for row in dataframe_to_rows(calculated_df, index=False, header=True):
        ws.append(row)

    max_col = ws.max_column

    # Styles
    header_font = Font(bold=True)
    center = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    fill_basic = PatternFill("solid", fgColor="C00000")     # Red
    fill_bonus = PatternFill("solid", fgColor="FFC000")     # Orange
    fill_others = PatternFill("solid", fgColor="FFFF00")    # Yellow

    # -------------------------------
    # Grouped Headers (Row 1)
    # -------------------------------
    ws.merge_cells("C1:E1")
    ws["C1"] = "BASIC SALARY"
    ws["C1"].fill = fill_basic

    ws.merge_cells("F1:J1")
    ws["F1"] = "MONTHLY SALES TARGET BONUS"
    ws["F1"].fill = fill_bonus

    ws.merge_cells("K1:M1")
    ws["K1"] = "OTHERS"
    ws["K1"].fill = fill_others

    ws["N1"] = "TOTAL"
    ws["N1"].fill = fill_others

    for cell in ws[1]:
        cell.font = header_font
        cell.alignment = center
        cell.border = thin_border

    # -------------------------------
    # Column Header Row (Row 2)
    # -------------------------------
    for col in range(1, max_col + 1):
        cell = ws.cell(row=2, column=col)
        cell.font = header_font
        cell.alignment = center
        cell.border = thin_border

    # -------------------------------
    # Data Cell Borders
    # -------------------------------
    for row in ws.iter_rows(min_row=3, max_row=ws.max_row, max_col=max_col):
        for cell in row:
            cell.border = thin_border

    # Auto column widths
    for col in range(1, max_col + 1):
        ws.column_dimensions[get_column_letter(col)].width = 18

    ws.row_dimensions[1].height = 28
    ws.row_dimensions[2].height = 22

    # -------------------------------
    # Copy Raw Details Sheet (unchanged)
    # -------------------------------
    raw_sheet = raw_wb[raw_sheet_name]
    new_sheet = new_wb.create_sheet("Raw Details")

    for row in raw_sheet.iter_rows():
        for cell in row:
            new_cell = new_sheet.cell(
                row=cell.row,
                column=cell.column,
                value=cell.value
            )
            if cell.has_style:
                new_cell.font = copy(cell.font)
                new_cell.border = copy(cell.border)
                new_cell.fill = copy(cell.fill)
                new_cell.number_format = copy(cell.number_format)
                new_cell.protection = copy(cell.protection)
                new_cell.alignment = copy(cell.alignment)

    for col in range(1, raw_sheet.max_column + 1):
        new_sheet.column_dimensions[
            get_column_letter(col)
        ].width = raw_sheet.column_dimensions[
            get_column_letter(col)
        ].width

    for row_num in range(1, raw_sheet.max_row + 1):
        new_sheet.row_dimensions[row_num].height = raw_sheet.row_dimensions[row_num].height

    # -------------------------------
# Number Formatting
# -------------------------------
CURRENCY_FORMAT = '#,##0.00'
PERCENT_FORMAT = '0%'

currency_columns = ["E", "F", "G", "I", "J", "K", "L", "M", "N"]
percentage_columns = ["H"]

for row in ws.iter_rows(min_row=3, max_row=ws.max_row):
    for col_letter in currency_columns:
        cell = ws[f"{col_letter}{row[0].row}"]
        if isinstance(cell.value, (int, float)):
            cell.number_format = CURRENCY_FORMAT

    for col_letter in percentage_columns:
        cell = ws[f"{col_letter}{row[0].row}"]
        if isinstance(cell.value, (int, float)):
            cell.number_format = PERCENT_FORMAT

    # -------------------------------
    # Save
    # -------------------------------
    output_io = BytesIO()
    new_wb.save(output_io)
    output_io.seek(0)
    return output_io
