from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Tester(Base):
    __tablename__ = "testers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    max_voltage = Column(Float)
    max_current = Column(Float)
    group_type = Column(String)
    free_from_time = Column(DateTime, nullable=False)
    status = Column(String, default="active")
    
    assignments = relationship("Assignment", back_populates="tester")

class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    customer = Column(String)
    model = Column(String)
    cell_type = Column(String)
    capacity_Ah = Column(Float)
    I_charge = Column(Float)
    I_discharge = Column(Float)
    k_CV = Column(Float, nullable=True)
    quantity = Column(Integer)
    priority = Column(Integer, default=100)
    order_number = Column(String, nullable=True, index=True)
    charge_voltage = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="queued")
    
    assignments = relationship("Assignment", back_populates="order")

class Assignment(Base):
    __tablename__ = "assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    tester_id = Column(Integer, ForeignKey("testers.id"), nullable=False, index=True)
    unit_index = Column(Integer)
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    actual_start = Column(DateTime, nullable=True)
    actual_end = Column(DateTime, nullable=True)
    state = Column(String, default="planned", index=True)
    note = Column(String, nullable=True)
    
    order = relationship("Order", back_populates="assignments")
    tester = relationship("Tester", back_populates="assignments")

Index('idx_assignment_order', Assignment.order_id)
Index('idx_assignment_tester', Assignment.tester_id)
Index('idx_assignment_state', Assignment.state)
