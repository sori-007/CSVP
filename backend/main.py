from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import shutil
from io import BytesIO
import pandas as pd

from csv_processor import (
    process_upload,
    get_mappings_for_supplier,
    save_mapping,
    list_rules,
    upsert_rule,
    export_standardized
)
from db import init_db


app = FastAPI(title="Commission CSV Processor")

# Serve frontend later from backend/static
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize DB
init_db()


@app.post("/upload/")
async def upload_csv(
    file: UploadFile = File(...),
    supplier_name: str = Form(None)
):
    contents = await file.read()
    df = pd.read_csv(BytesIO(contents))
    result = process_upload(df, supplier_name=supplier_name)
    return result


@app.get("/mappings/{supplier_name}")
async def get_mappings(supplier_name: str):
    return get_mappings_for_supplier(supplier_name)


@app.post("/mappings/{supplier_name}")
async def post_mapping(supplier_name: str, mapping: dict):
    save_mapping(supplier_name, mapping)
    return {"ok": True}


@app.get("/rules")
async def get_rules():
    return list_rules()


@app.post("/rules")
async def post_rule(rule: dict):
    upsert_rule(rule)
    return {"ok": True}


@app.post("/export/")
async def export(data: dict):
    """
    Data is expected to include normalized rows
    or references to import ID.
    """
    path = export_standardized(data)
    return FileResponse(path, filename="standardized_commissions.csv")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
