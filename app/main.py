from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.database import engine, Base, get_db
from app.api import testers, orders, assignments, reports
from app import seed as seed_module
from app.utils import ws_manager
from sqlalchemy import inspect, text

Base.metadata.create_all(bind=engine)

# Простая миграция: добавить новые колонки, если их нет (для sqlite)
inspector = inspect(engine)
cols = [c['name'] for c in inspector.get_columns('orders')] if 'orders' in inspector.get_table_names() else []
if 'order_number' not in cols or 'charge_voltage' not in cols:
    with engine.begin() as conn:
        if 'order_number' not in cols:
            conn.execute(text("ALTER TABLE orders ADD COLUMN order_number TEXT"))
        if 'charge_voltage' not in cols:
            conn.execute(text("ALTER TABLE orders ADD COLUMN charge_voltage FLOAT"))

app = FastAPI(
    title="Test Stand Scheduler API",
    description="Battery test stand scheduling and load management system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(testers.router)
app.include_router(orders.router)
app.include_router(assignments.router)
app.include_router(reports.router)

@app.get("/")
def read_root():
    return {
        "message": "Test Stand Scheduler API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.post("/init")
def initialize_database():
    seed_module.init_db()
    return {"status": "success", "message": "Database initialized"}

@app.post("/seed")
def seed_database(db: Session = Depends(get_db)):
    result = seed_module.seed_data(db)
    return result

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await ws_manager.broadcast({"type": "message", "data": data})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)

@app.get("/health")
def health_check():
    return {"status": "healthy"}
