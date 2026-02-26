# SALARY CALCULATION PROCESS
import json
import os
import shutil
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from io import BytesIO
import pandas as pd
import openpyxl
from app.models.schemas import ColumnMapping
from app.utils.validation import validate_df
from app.services.salary_engine import calculate_salary
from app.utils.file_reader import read_master_file
from app.utils.excel_writer import create_output_excel
from app.utils.contact_matcher import match_contacts
from app.utils.whatsapp.whatsapp_sender import WhatsAppSender
from app.utils.whatsapp.message_builder import build_whatsapp_message
import random
import time
import logging

router = APIRouter(prefix="/api/v1", tags=["salary"])

matched_contacts_global = []

UPLOAD_DIR = "../../uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

LATEST_SALARY_FILE = os.path.join(UPLOAD_DIR, "salary_calculation.xlsx")

def clear_uploads():
    for filename in os.listdir(UPLOAD_DIR):
        file_path = os.path.join(UPLOAD_DIR, filename)
        try:
            if os.path.isfile(file_path):
                os.unlink(file_path)
        except Exception as e:
            print(f"Could not delete {filename}: {e}")

@router.post("/process-salary")
async def process_salary(
    raw_details: UploadFile = File(...),
    promoter_master: UploadFile | None = File(None),
    contact_file: UploadFile | None = File(None),
    column_mapping: str = Form(...)
):
    global matched_contacts_global
    matched_contacts_global = []

    clear_uploads()

    try:
        mapping_dict = json.loads(column_mapping)
        mapping = ColumnMapping(**mapping_dict)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid column mapping: {str(e)}")

    raw_path = os.path.join(UPLOAD_DIR, raw_details.filename)
    with open(raw_path, "wb") as f:
        shutil.copyfileobj(raw_details.file, f)

    master_path = None
    if promoter_master:
        master_path = os.path.join(UPLOAD_DIR, promoter_master.filename)
        with open(master_path, "wb") as f:
            shutil.copyfileobj(promoter_master.file, f)

    contact_path = None
    if contact_file:
        contact_path = os.path.join(UPLOAD_DIR, contact_file.filename)
        with open(contact_path, "wb") as f:
            shutil.copyfileobj(contact_file.file, f)

    raw_bytes = open(raw_path, "rb").read()
    excel_file = pd.ExcelFile(BytesIO(raw_bytes))
    target_sheet = next((s for s in excel_file.sheet_names if s.strip().lower() == "raw details"), None)
    df = pd.read_excel(excel_file, sheet_name=target_sheet or 0)

    rename_map = {
        mapping.customer: 'customer',
        mapping.promoter: 'promoter',
        mapping.work_hours: 'work_hours',
        mapping.delivered_amt: 'delivered_amt',
        mapping.route_coverage: 'route_coverage',
        mapping.date: 'date'
    }
    df = df.rename(columns=rename_map)
    df['route_coverage'] = df['route_coverage'].apply(lambda x: x / 100 if isinstance(x, (int, float)) and x > 1.5 else x)
    df['delivered_amt'] = df['delivered_amt'].fillna(0)
    df['work_hours'] = df['work_hours'].fillna(0)

    try:
        if df['date'].dtype in ['int64', 'float64']:
            df['date'] = pd.to_datetime(df['date'].astype(str), format='%Y%m%d', errors='coerce')
        else:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid date format")

    validate_df(df)

    master_df = None
    if master_path:
        master_df = read_master_file(promoter_master.filename, open(master_path, "rb").read())

    calculated_df = calculate_salary(df, master_df)

    wb = openpyxl.load_workbook(BytesIO(raw_bytes), data_only=False)
    raw_sheet_name = next((s for s in wb.sheetnames if s.strip().lower() == "raw details"), wb.sheetnames[0])
    output_io = create_output_excel(calculated_df, wb, raw_sheet_name)

    with open(LATEST_SALARY_FILE, "wb") as f:
        f.write(output_io.getvalue())

    contacts_available = False
    if contact_path:
        contacts_df = read_master_file(contact_file.filename, open(contact_path, "rb").read())
        matched_df = match_contacts(calculated_df, contacts_df)
        matched_contacts_global = matched_df.to_dict('records')
        contacts_available = len(matched_contacts_global) > 0

    return {
        "message": "Processing complete",
        "contacts_available": contacts_available,
        "download_url": "/api/v1/download-salary"
    }


@router.get("/download-salary")
async def download_salary():
    if not os.path.exists(LATEST_SALARY_FILE):
        raise HTTPException(status_code=404, detail="No salary file generated yet. Run process first.")

    return FileResponse(
        LATEST_SALARY_FILE,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename="salary_calculation.xlsx"
    )


@router.post("/send-whatsapp")
async def send_whatsapp():
    global matched_contacts_global
    if not matched_contacts_global:
        raise HTTPException(status_code=400, detail="No contacts available. Upload contact file and process again.")

    DRIVER_PATH = r"C:\\Users\Admin\\OneDrive\Desktop\\Promoter_Salary_Calculations\\chromedriver.exe"

    sender = WhatsAppSender(DRIVER_PATH)
    failed = []

    try:
        sender.start()

        for contact in matched_contacts_global:
            try:
                message = build_whatsapp_message(contact)
                sender.send_message(contact["phone"], message)
                time.sleep(random.uniform(8, 20))
            except Exception as e:
                failed.append(contact["phone"])
                logging.error(f"Failed to send to {contact['phone']}: {str(e)}")

        return {"message": "Sending complete", "failed": failed}

    finally:
        sender.close()