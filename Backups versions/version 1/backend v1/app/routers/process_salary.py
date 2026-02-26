# SALARY CALCULATION PROCESS
import json
from fastapi import APIRouter, UploadFile, Form, HTTPException
from fastapi.responses import StreamingResponse
from io import BytesIO
import pandas as pd
import openpyxl
from app.models.schemas import ColumnMapping
from app.utils.validation import validate_df
from app.services.salary_engine import calculate_salary
from app.utils.file_reader import read_master_file
from app.utils.excel_writer import create_output_excel

router = APIRouter(prefix="/api/v1", tags=["salary"])

@router.post("/process-salary")
async def process_salary(
    raw_details: UploadFile,
    promoter_master: UploadFile | None = None,
    column_mapping: str = Form(...)
):
    try:
        mapping_dict = json.loads(column_mapping)
        mapping = ColumnMapping(**mapping_dict)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid column mapping: {str(e)}")

    raw_bytes = await raw_details.read()

    try:
        # Load Excel file metadata
        excel_file = pd.ExcelFile(BytesIO(raw_bytes))

        # Debug: show available sheets
        print("Available sheets in uploaded file:", excel_file.sheet_names)

        # Try to find "Raw Details" sheet (case-insensitive)
        target_sheet = None
        for sheet in excel_file.sheet_names:
            if sheet.strip().lower() == "raw details":
                target_sheet = sheet
                break

        if target_sheet:
            df = pd.read_excel(excel_file, sheet_name=target_sheet)
            print(f"Successfully loaded sheet: '{target_sheet}'")
        else:
            # Fallback: use the first sheet
            df = pd.read_excel(excel_file, sheet_name=0)
            print("Warning: Sheet named 'Raw Details' not found → using first sheet:", excel_file.sheet_names[0])

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read Excel file: {str(e)}")

    rename_map = {
        mapping.customer: 'customer',
        mapping.promoter: 'promoter',
        mapping.work_hours: 'work_hours',
        mapping.delivered_amt: 'delivered_amt',
        mapping.route_coverage: 'route_coverage',
        mapping.date: 'date'
    }
    df = df.rename(columns=rename_map)

    # Normalize route_coverage
    df['route_coverage'] = df['route_coverage'].apply(
        lambda x: x / 100 if isinstance(x, (int, float)) and x > 1.5 else x
    )
    df['delivered_amt'] = df['delivered_amt'].fillna(0)
    df['work_hours'] = df['work_hours'].fillna(0)

    # Parse date
    try:
        if df['date'].dtype in ['int64', 'float64']:
            df['date'] = pd.to_datetime(df['date'].astype(str), format='%Y%m%d', errors='coerce')
        else:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid date format")

    validate_df(df)

    master_df = None
    if promoter_master:
        master_bytes = await promoter_master.read()
        try:
            master_df = read_master_file(promoter_master.filename, master_bytes)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid promoter_master file: {str(e)}")

    calculated_df = calculate_salary(df, master_df)

    # Load original workbook for preservation
    wb = openpyxl.load_workbook(BytesIO(raw_bytes), data_only=False)

    # Find the correct "Raw Details" sheet in the original file
    raw_sheet_name = None
    for sheet_name in wb.sheetnames:
        if sheet_name.strip().lower() == "raw details":
            raw_sheet_name = sheet_name
            break

    # Fallback if not found: use active/first sheet
    if raw_sheet_name is None:
        raw_sheet_name = wb.active.title if wb.active else wb.sheetnames[0]
        print(f"Warning: No 'Raw Details' sheet found in original file → using {raw_sheet_name}")

    print(f"Copying original sheet to output: '{raw_sheet_name}'")

    output_io = create_output_excel(calculated_df, wb, raw_sheet_name)

    return StreamingResponse(
        output_io,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=salary_calculation.xlsx"}
    )