from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date
from pydantic import BaseModel
from database import DatabaseConfig, DatabaseOperations

app = FastAPI(title="Attendance System API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database dependency
db_config = DatabaseConfig()

def get_db():
    db = db_config.get_session()
    try:
        yield db
    finally:
        db.close()

# Pydantic models for request/response
class EmployeeBase(BaseModel):
    name: str
    face_encoding: str

class EmployeeResponse(EmployeeBase):
    id: int
    created_at: datetime
    is_active: bool

    class Config:
        orm_mode = True

class AttendanceResponse(BaseModel):
    id: int
    employee_id: int
    date: date
    time_in: datetime
    time_out: Optional[datetime]
    created_at: datetime

    class Config:
        orm_mode = True

# API endpoints
@app.get("/")
async def root():
    return {"message": "Attendance System API"}

@app.get("/employees/", response_model=List[EmployeeResponse])
async def get_employees(db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    employees = db_ops.get_all_employees()
    return employees

@app.post("/employees/", response_model=EmployeeResponse)
async def create_employee(employee: EmployeeBase, db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    return db_ops.add_employee(employee.name, employee.face_encoding)

@app.get("/employees/{employee_id}", response_model=EmployeeResponse)
async def get_employee(employee_id: int, db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    employee = db_ops.get_employee(employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee

@app.post("/attendance/{employee_id}")
async def mark_attendance(employee_id: int, db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    employee = db_ops.get_employee(employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    result = db_ops.mark_attendance(employee_id)
    return {"status": "success", "action": result}

@app.get("/attendance/", response_model=List[AttendanceResponse])
async def get_attendance(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    employee_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    db_ops = DatabaseOperations(db)
    records = db_ops.get_attendance_records(start_date, end_date, employee_id)
    return records

@app.get("/attendance/today/", response_model=List[AttendanceResponse])
async def get_today_attendance(db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    records = db_ops.get_today_attendance()
    return records

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)