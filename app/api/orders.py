from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app import schemas, crud, scheduler
from app.database import get_db

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/", response_model=schemas.ScheduleResponse)
def create_order(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    try:
        db_order = crud.create_order(db, order)
        result = scheduler.schedule_order(db, db_order)
        
        return schemas.ScheduleResponse(
            order=result["order"],
            assignments=result["assignments"],
            summary=result["summary"]
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[schemas.OrderOut])
def list_orders(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_orders(db, skip, limit)

@router.get("/{order_id}", response_model=schemas.OrderDetailOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.put("/{order_id}", response_model=schemas.OrderOut)
def update_order(order_id: int, order_update: schemas.OrderUpdate, db: Session = Depends(get_db)):
    """Редактировать заказ. Недоступно для отменённых заказов."""
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.status == "cancelled":
        raise HTTPException(
            status_code=400, 
            detail="Cannot edit cancelled orders"
        )
    
    updated_order = crud.update_order(db, order_id, order_update)
    # Если критические параметры изменились, очистим старые назначения и перепланируем этот заказ
    try:
        crud.clear_order_assignments(db, order_id)
        # Попытка перепланировать только этот заказ
        scheduler.schedule_order(db, updated_order)
    except Exception:
        # Если перепланирование по какой-то причине не удалось — оставляем заказ обновлённым,
        # глобальное перепланирование можно вызвать отдельно.
        pass

    return updated_order

@router.post("/{order_id}/cancel")
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    crud.clear_order_assignments(db, order_id)
    order = crud.update_order_status(db, order_id, "cancelled")
    
    return {"status": "success", "order_id": order_id, "message": "Order cancelled"}
