from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app import schemas, crud, models
from app.database import get_db

router = APIRouter(prefix="/testers", tags=["testers"])

@router.post("/", response_model=schemas.TesterOut)
def create_tester(tester: schemas.TesterCreate, db: Session = Depends(get_db)):
    return crud.create_tester(db, tester)

@router.get("/", response_model=List[schemas.TesterOut])
def list_testers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_testers(db, skip, limit)

@router.get("/{tester_id}", response_model=schemas.TesterOut)
def get_tester(tester_id: int, db: Session = Depends(get_db)):
    tester = crud.get_tester(db, tester_id)
    if not tester:
        raise HTTPException(status_code=404, detail="Tester not found")
    return tester

@router.post("/{tester_id}/set_maintenance")
def set_maintenance(tester_id: int, maintenance: bool, db: Session = Depends(get_db)):
    status = "maintenance" if maintenance else "active"
    tester = crud.update_tester_status(db, tester_id, status)
    if not tester:
        raise HTTPException(status_code=404, detail="Tester not found")
    return {"status": "success", "tester_id": tester_id, "new_status": status}
