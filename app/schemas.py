from pydantic import BaseModel
from datetime import datetime


# Response for upload status
class UploadResponse(BaseModel):
    id: int
    file_name: str
    status: str
    total_records: int
    processed_records: int
    uploaded_at: datetime

    class Config:
        from_attributes = True


# Response for employee details
class EmployeeResponse(BaseModel):
    id: int
    employee_id: str
    name: str
    email: str
    department: str
    salary: float

    class Config:
        from_attributes = True