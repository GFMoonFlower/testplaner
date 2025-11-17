from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List

class TesterCreate(BaseModel):
    name: str
    max_voltage: float
    max_current: float
    group_type: str

class TesterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    name: str
    max_voltage: float
    max_current: float
    group_type: str
    free_from_time: datetime
    status: str

class OrderCreate(BaseModel):
    customer: str
    model: str
    cell_type: str
    capacity_Ah: float
    I_charge: float
    I_discharge: float
    k_CV: Optional[float] = None
    quantity: int
    priority: int = 100
    order_number: Optional[str] = None
    charge_voltage: Optional[float] = None

class OrderUpdate(BaseModel):
    customer: Optional[str] = None
    model: Optional[str] = None
    cell_type: Optional[str] = None
    capacity_Ah: Optional[float] = None
    I_charge: Optional[float] = None
    I_discharge: Optional[float] = None
    k_CV: Optional[float] = None
    quantity: Optional[int] = None
    priority: Optional[int] = None
    order_number: Optional[str] = None
    charge_voltage: Optional[float] = None

class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    customer: str
    model: str
    cell_type: str
    capacity_Ah: float
    I_charge: float
    I_discharge: float
    k_CV: Optional[float]
    quantity: int
    priority: int
    order_number: Optional[str]
    charge_voltage: Optional[float]
    created_at: datetime
    status: str

class AssignmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    order_id: int
    tester_id: int
    unit_index: int
    start_time: datetime
    end_time: datetime
    actual_start: Optional[datetime]
    actual_end: Optional[datetime]
    state: str
    note: Optional[str]

class OrderDetailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    customer: str
    model: str
    cell_type: str
    capacity_Ah: float
    I_charge: float
    I_discharge: float
    k_CV: Optional[float]
    quantity: int
    priority: int
    order_number: Optional[str]
    charge_voltage: Optional[float]
    created_at: datetime
    status: str
    assignments: List[AssignmentOut]

class ScheduleResponse(BaseModel):
    order: OrderOut
    assignments: List[AssignmentOut]
    summary: dict
