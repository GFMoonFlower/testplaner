from sqlalchemy.orm import Session
from app import models, schemas, crud
from datetime import datetime, timedelta
from app.database import SessionLocal, Base, engine

def init_db():
    Base.metadata.create_all(bind=engine)

def seed_data(db: Session):
    existing_testers = db.query(models.Tester).count()
    if existing_testers > 0:
        return {"status": "already_seeded", "message": "Database already contains data"}
    
    now = datetime.now()
    start_of_day = now.replace(hour=8, minute=0, second=0, microsecond=0)
    
    for i in range(1, 53):
        tester = schemas.TesterCreate(
            name=f"T-60V-{i:03d}",
            max_voltage=60.0,
            max_current=100.0,
            group_type="60V100A"
        )
        crud.create_tester(db, tester, free_from_time=start_of_day)
    
    for i in range(1, 9):
        tester = schemas.TesterCreate(
            name=f"T-120V-{i:03d}",
            max_voltage=120.0,
            max_current=50.0,
            group_type="120V50A"
        )
        crud.create_tester(db, tester, free_from_time=start_of_day)
    
    demo_orders = [
        {
            "customer": "ACME Corp",
            "model": "Pack-A1",
            "cell_type": "Li-ion",
            "capacity_Ah": 3.0,
            "I_charge": 1.0,
            "I_discharge": 1.0,
            "k_CV": 1.3,
            "quantity": 10,
            "priority": 50
        },
        {
            "customer": "TechCo",
            "model": "LFP-B2",
            "cell_type": "LFP",
            "capacity_Ah": 5.0,
            "I_charge": 2.0,
            "I_discharge": 2.5,
            "k_CV": None,
            "quantity": 25,
            "priority": 100
        },
        {
            "customer": "PowerMax",
            "model": "LiPo-C3",
            "cell_type": "LiPo",
            "capacity_Ah": 2.5,
            "I_charge": 1.5,
            "I_discharge": 2.0,
            "k_CV": 1.35,
            "quantity": 15,
            "priority": 75
        },
        {
            "customer": "EnergyPlus",
            "model": "LTO-D4",
            "cell_type": "LTO",
            "capacity_Ah": 10.0,
            "I_charge": 5.0,
            "I_discharge": 10.0,
            "k_CV": None,
            "quantity": 5,
            "priority": 25
        },
        {
            "customer": "BatteryWorks",
            "model": "Li-E5",
            "cell_type": "Li-ion",
            "capacity_Ah": 4.0,
            "I_charge": 2.0,
            "I_discharge": 3.0,
            "k_CV": 1.3,
            "quantity": 30,
            "priority": 150
        }
    ]
    
    for order_data in demo_orders:
        order = schemas.OrderCreate(**order_data)
        crud.create_order(db, order)
    
    return {
        "status": "success",
        "testers_created": 60,
        "orders_created": 5,
        "message": "Database seeded successfully with 52x 60V100A and 8x 120V50A testers, plus 5 demo orders"
    }
