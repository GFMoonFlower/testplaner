from sqlalchemy.orm import Session
from app import models, schemas
from datetime import datetime
from typing import List, Optional

def create_tester(db: Session, tester: schemas.TesterCreate, free_from_time: datetime = None):
    if free_from_time is None:
        free_from_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
    
    db_tester = models.Tester(
        **tester.model_dump(),
        free_from_time=free_from_time
    )
    db.add(db_tester)
    db.commit()
    db.refresh(db_tester)
    return db_tester

def get_testers(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Tester).offset(skip).limit(limit).all()

def get_tester(db: Session, tester_id: int):
    return db.query(models.Tester).filter(models.Tester.id == tester_id).first()

def update_tester_status(db: Session, tester_id: int, status: str):
    tester = get_tester(db, tester_id)
    if tester:
        tester.status = status
        db.commit()
        db.refresh(tester)
    return tester

def create_order(db: Session, order: schemas.OrderCreate):
    db_order = models.Order(**order.model_dump())
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order

def update_order(db: Session, order_id: int, order_update: schemas.OrderUpdate):
    """Обновить заказ (только для заказов со статусом 'queued')"""
    order = get_order(db, order_id)
    if not order:
        return None
    
    # Обновляем только переданные поля
    update_data = order_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(order, field, value)
    
    db.commit()
    db.refresh(order)
    return order

def get_orders(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Order).offset(skip).limit(limit).all()

def get_order(db: Session, order_id: int):
    return db.query(models.Order).filter(models.Order.id == order_id).first()

def update_order_status(db: Session, order_id: int, status: str):
    order = get_order(db, order_id)
    if order:
        order.status = status
        db.commit()
        db.refresh(order)
    return order

def create_assignment(db: Session, assignment_data: dict):
    db_assignment = models.Assignment(**assignment_data)
    db.add(db_assignment)
    db.commit()
    db.refresh(db_assignment)
    return db_assignment

def get_assignments(db: Session, order_id: Optional[int] = None, tester_id: Optional[int] = None, 
                    state: Optional[str] = None):
    query = db.query(models.Assignment)
    if order_id:
        query = query.filter(models.Assignment.order_id == order_id)
    if tester_id:
        query = query.filter(models.Assignment.tester_id == tester_id)
    if state:
        query = query.filter(models.Assignment.state == state)
    return query.all()

def get_assignment(db: Session, assignment_id: int):
    return db.query(models.Assignment).filter(models.Assignment.id == assignment_id).first()

def update_assignment_state(db: Session, assignment_id: int, state: str, 
                           actual_start: datetime = None, actual_end: datetime = None):
    assignment = get_assignment(db, assignment_id)
    if assignment:
        assignment.state = state
        if actual_start:
            assignment.actual_start = actual_start
        if actual_end:
            assignment.actual_end = actual_end
        db.commit()
        db.refresh(assignment)
    return assignment

def get_compatible_testers(db: Session, order: models.Order):
    # Determine required voltage: prefer explicit charge_voltage if provided
    if getattr(order, 'charge_voltage', None):
        voltage_required = order.charge_voltage
    else:
        voltage_required = 60 if order.cell_type in ["Li-ion", "LFP", "LiPo"] else 120

    # Do NOT filter out testers by current here. If tester.max_current is lower than
    # order current, we'll allow the tester and adjust the effective current at scheduling time.
    testers = db.query(models.Tester).filter(
        models.Tester.status == "active",
        models.Tester.max_voltage >= voltage_required
    ).order_by(models.Tester.free_from_time).all()

    return testers

def clear_order_assignments(db: Session, order_id: int):
    db.query(models.Assignment).filter(models.Assignment.order_id == order_id).delete()
    db.commit()
