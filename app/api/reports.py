from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from app import crud
from app.database import get_db
import io
import pandas as pd
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("/order/{order_id}/csv")
def export_order_csv(order_id: int, db: Session = Depends(get_db)):
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    assignments = crud.get_assignments(db, order_id=order_id)
    
    data = []
    for a in assignments:
        data.append({
            "assignment_id": a.id,
            "order_id": a.order_id,
            "tester_id": a.tester_id,
            "tester_name": a.tester.name,
            "unit_index": a.unit_index,
            "start_time": a.start_time,
            "end_time": a.end_time,
            "actual_start": a.actual_start,
            "actual_end": a.actual_end,
            "state": a.state,
            "note": a.note
        })
    
    df = pd.DataFrame(data)
    
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    
    response = StreamingResponse(
        iter([stream.getvalue()]),
        media_type="text/csv"
    )
    response.headers["Content-Disposition"] = f"attachment; filename=order_{order_id}_report.csv"
    
    return response

@router.get("/schedule/csv")
def export_schedule_csv(
    from_date: Optional[str] = Query(None),
    to_date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    assignments = crud.get_assignments(db)
    
    data = []
    for a in assignments:
        include = True
        if from_date:
            from_dt = datetime.fromisoformat(from_date)
            if a.start_time < from_dt:
                include = False
        if to_date:
            to_dt = datetime.fromisoformat(to_date)
            if a.end_time > to_dt:
                include = False
        
        if include:
            data.append({
                "assignment_id": a.id,
                "order_id": a.order_id,
                "customer": a.order.customer,
                "model": a.order.model,
                "tester_id": a.tester_id,
                "tester_name": a.tester.name,
                "unit_index": a.unit_index,
                "start_time": a.start_time,
                "end_time": a.end_time,
                "actual_start": a.actual_start,
                "actual_end": a.actual_end,
                "state": a.state,
                "note": a.note
            })
    
    df = pd.DataFrame(data)
    
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    
    response = StreamingResponse(
        iter([stream.getvalue()]),
        media_type="text/csv"
    )
    response.headers["Content-Disposition"] = "attachment; filename=schedule_report.csv"
    
    return response
