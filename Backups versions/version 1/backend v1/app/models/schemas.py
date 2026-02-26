# app/models/schemas.py
from pydantic import BaseModel, Field

class ColumnMapping(BaseModel):
    customer: str = Field(..., description="Column name for customer")
    promoter: str = Field(..., description="Column name for promoter")
    work_hours: str = Field(..., description="Column name for work hours")
    delivered_amt: str = Field(..., description="Column name for delivered amount")
    route_coverage: str = Field(..., description="Column name for route coverage")
    date: str = Field(..., description="Column name for date")