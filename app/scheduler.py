from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app import models, crud
from app.config import WORK_START, WORK_END, WORK_DAYS, T_SETUP_MINUTES, DEFAULT_K_CV
from typing import List, Optional

def is_workday(dt: datetime) -> bool:
    return dt.weekday() in WORK_DAYS

def next_work_start(dt: datetime) -> datetime:
    if is_workday(dt) and WORK_START <= dt.time() < WORK_END:
        return dt
    if is_workday(dt) and dt.time() < WORK_START:
        return dt.replace(hour=WORK_START.hour, minute=WORK_START.minute, second=0, microsecond=0)
    
    next_day = dt + timedelta(days=1)
    while not is_workday(next_day):
        next_day += timedelta(days=1)
    return next_day.replace(hour=WORK_START.hour, minute=WORK_START.minute, second=0, microsecond=0)

def advance_working_time(start_dt: datetime, minutes: float) -> datetime:
    remaining = int(minutes)
    cur = next_work_start(start_dt)
    
    while remaining > 0:
        end_of_shift = cur.replace(hour=WORK_END.hour, minute=WORK_END.minute, second=0, microsecond=0)
        available = int((end_of_shift - cur).total_seconds() // 60)
        
        if available <= 0:
            cur = next_work_start(cur + timedelta(days=1))
            continue
        
        take = min(available, remaining)
        cur = cur + timedelta(minutes=take)
        remaining -= take
        
        if remaining > 0:
            cur = next_work_start(cur + timedelta(seconds=1))
    
    return cur

def calculate_test_time(order: models.Order, I_charge_override: Optional[float] = None, I_discharge_override: Optional[float] = None) -> float:
    """
    Calculate effective test time per unit. Optionally override charge/discharge currents
    (used when tester max current is lower than order currents).
    """
    I_charge = I_charge_override if I_charge_override is not None else order.I_charge
    I_discharge = I_discharge_override if I_discharge_override is not None else order.I_discharge

    if I_charge <= 0 or I_discharge <= 0:
        raise ValueError("I_charge and I_discharge must be greater than 0")

    if order.capacity_Ah <= 0:
        raise ValueError("capacity_Ah must be greater than 0")

    k_cv = order.k_CV if order.k_CV else DEFAULT_K_CV.get(order.cell_type, 1.2)

    T_charge = (order.capacity_Ah / I_charge) * 60 * k_cv
    T_discharge = (order.capacity_Ah / I_discharge) * 60
    T_storage = (0.5 * order.capacity_Ah / I_charge) * 60

    T_single = T_charge + 20 + T_discharge + 20 + T_storage
    T_effective = T_single + T_SETUP_MINUTES

    return T_effective

def schedule_order(db: Session, order: models.Order, max_parallel: Optional[int] = None) -> dict:
    # Note: we will compute tester-specific effective time inside the loop,
    # because tester.max_current can limit achievable currents.
    
    testers = crud.get_compatible_testers(db, order)
    
    if not testers:
        raise ValueError("No compatible testers available for this order")
    
    remaining = order.quantity
    assignments = []
    unit_index = 1
    
    # Для каждой единицы заказа распределяем на самый свободный тестер
    while remaining > 0:
        # Находим тестер с наиболее ранним временем освобождения
        available_testers = [t for t in testers if t.status == "active"]
        
        if not available_testers:
            # Нет активных тестеров
            crud.clear_order_assignments(db, order.id)
            raise ValueError(f"Could not schedule all units. {remaining} units remaining. No active testers available.")
        
        # Выбираем тестер с минимальным free_from_time
        best_tester = min(available_testers, key=lambda t: t.free_from_time)

        # Determine effective currents limited by tester capabilities
        eff_I_charge = min(order.I_charge, best_tester.max_current) if order.I_charge else best_tester.max_current
        eff_I_discharge = min(order.I_discharge, best_tester.max_current) if order.I_discharge else best_tester.max_current

        try:
            T_effective_tester = calculate_test_time(order, I_charge_override=eff_I_charge, I_discharge_override=eff_I_discharge)
        except ValueError as e:
            crud.clear_order_assignments(db, order.id)
            raise ValueError(f"Invalid order parameters for tester {best_tester.id}: {str(e)}")

        start = next_work_start(best_tester.free_from_time)
        end = advance_working_time(start, T_effective_tester)
        
        assignment_data = {
            "order_id": order.id,
            "tester_id": best_tester.id,
            "unit_index": unit_index,
            "start_time": start,
            "end_time": end,
            "state": "planned"
        }
        
        assignment = crud.create_assignment(db, assignment_data)
        assignments.append(assignment)
        
        # Обновляем время освобождения выбранного тестера
        best_tester.free_from_time = end
        db.commit()
        
        remaining -= 1
        unit_index += 1
    
    order.status = "planned"
    db.commit()
    
    if assignments:
        start_times = [a.start_time for a in assignments]
        end_times = [a.end_time for a in assignments]
        min_start = min(start_times)
        max_end = max(end_times)
        total_hours = (max_end - min_start).total_seconds() / 3600
        
        summary = {
            "total_units": order.quantity,
            "scheduled_units": len(assignments),
            "earliest_start": min_start.isoformat(),
            "latest_end": max_end.isoformat(),
            "total_hours": round(total_hours, 2),
            "test_time_per_unit_minutes": round(T_effective, 2)
        }
    else:
        summary = {}
    
    return {
        "order": order,
        "assignments": assignments,
        "summary": summary
    }

def replan_all(db: Session):
    orders = db.query(models.Order).filter(
        models.Order.status.in_(["queued", "planned"])
    ).order_by(models.Order.priority.asc(), models.Order.created_at.asc()).all()
    
    now = datetime.now()
    testers = db.query(models.Tester).all()
    for tester in testers:
        tester.free_from_time = now.replace(hour=8, minute=0, second=0, microsecond=0)
    
    db.query(models.Assignment).filter(
        models.Assignment.state == "planned"
    ).delete()
    db.commit()
    
    results = []
    for order in orders:
        try:
            result = schedule_order(db, order)
            results.append({"order_id": order.id, "status": "success", "result": result})
        except Exception as e:
            results.append({"order_id": order.id, "status": "failed", "error": str(e)})
    
    return results
