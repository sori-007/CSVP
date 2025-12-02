from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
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

app.mount("/static", StaticFiles(directory="static"), name="static")

init_db()


# --------------------------
# Pydantic MODELS
# --------------------------

class MappingModel(BaseModel):
    """
    Represents one field mapping for a supplier:
    example: {"source_column": "Amount", "target_field": "commission_amount"}
    """
    source_column: str
    target_field: str


class SupplierMappingModel(BaseModel):
    """
    Represents full mapping for a supplier:
    example: {"columns": [{"source_column": "...", "target_field": "..."}]}
    """
    columns: List[MappingModel]


class RuleModel(BaseModel):
    """
    Represents a business rule that modifies standardized data.
    """
    id: Optional[int] = None
    field: str
    condition: str
    value: Any


class ExportRequest(BaseModel):
    """
    Data sent to /export/ endpoint.
    Contains either:
      - normalized_rows
      - or import_id
    """
    normalized_rows: Optional[List[Dict[str, Any]]] = None
    import_id: Optional[int] = None


# --------------------------
# ROUTES
# --------------------------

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
async def post_mapping(supplier_name: str, mapping: SupplierMappingModel):
    save_mapping(supplier_name, mapping.dict())
    return {"ok": True}


@app.get("/rules")
async def get_rules():
    return list_rules()


@app.post("/rules")
async def post_rule(rule: RuleModel):
    upsert_rule(rule.dict())
    return {"ok": True}


@app.post("/export/")
async def export(data: ExportRequest):
    path = export_standardized(data.dict())
    return FileResponse(path, filename="standardized_commissions.csv")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
