from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app import schemas, crud, scheduler
from app.database import get_db
import io
import pandas as pd
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/assignments", tags=["assignments"])

@router.get("/", response_model=List[schemas.AssignmentOut])
def list_assignments(
    order_id: Optional[int] = Query(None),
    tester_id: Optional[int] = Query(None),
    state: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    return crud.get_assignments(db, order_id, tester_id, state)

@router.get("/{assignment_id}", response_model=schemas.AssignmentOut)
def get_assignment(assignment_id: int, db: Session = Depends(get_db)):
    assignment = crud.get_assignment(db, assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return assignment

@router.post("/{assignment_id}/complete")
def complete_assignment(assignment_id: int, db: Session = Depends(get_db)):
    assignment = crud.get_assignment(db, assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    actual_end = datetime.now()
    assignment = crud.update_assignment_state(
        db, assignment_id, "completed", 
        actual_start=assignment.actual_start or assignment.start_time,
        actual_end=actual_end
    )
    
    return {
        "status": "success",
        "assignment_id": assignment_id,
        "actual_end": actual_end.isoformat()
    }

@router.post("/replan")
def replan_schedule(db: Session = Depends(get_db)):
    try:
        results = scheduler.replan_all(db)
        return {
            "status": "success",
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
