import pytest
from datetime import datetime, timedelta
from app.scheduler import advance_working_time, next_work_start, is_workday, calculate_test_time
from app.models import Order

def test_is_workday():
    monday = datetime(2024, 11, 18)
    friday = datetime(2024, 11, 22)
    saturday = datetime(2024, 11, 23)
    
    assert is_workday(monday) == True
    assert is_workday(friday) == True
    assert is_workday(saturday) == False

def test_next_work_start_within_hours():
    dt = datetime(2024, 11, 18, 10, 0)
    result = next_work_start(dt)
    assert result == dt

def test_next_work_start_before_hours():
    dt = datetime(2024, 11, 18, 7, 0)
    result = next_work_start(dt)
    assert result.hour == 8
    assert result.minute == 0

def test_next_work_start_after_hours():
    dt = datetime(2024, 11, 18, 18, 0)
    result = next_work_start(dt)
    assert result.day == 19
    assert result.hour == 8
    assert result.minute == 0

def test_next_work_start_weekend():
    saturday = datetime(2024, 11, 23, 10, 0)
    result = next_work_start(saturday)
    assert result.weekday() == 0
    assert result.hour == 8

def test_advance_working_time_within_day():
    start = datetime(2024, 11, 18, 9, 0)
    result = advance_working_time(start, 60)
    assert result == datetime(2024, 11, 18, 10, 0)

def test_advance_working_time_across_shift():
    start = datetime(2024, 11, 18, 16, 0)
    result = advance_working_time(start, 120)
    expected = datetime(2024, 11, 19, 9, 0)
    assert result == expected

def test_advance_working_time_across_weekend():
    friday = datetime(2024, 11, 22, 16, 0)
    result = advance_working_time(friday, 120)
    monday = datetime(2024, 11, 25, 9, 0)
    assert result == monday

def test_advance_working_time_multiple_days():
    start = datetime(2024, 11, 18, 16, 0)
    result = advance_working_time(start, 9 * 60 + 30)
    
    expected = datetime(2024, 11, 19, 16, 30)
    assert result == expected

def test_calculate_test_time():
    class MockOrder:
        capacity_Ah = 3.0
        I_charge = 1.0
        I_discharge = 1.0
        k_CV = 1.3
        cell_type = "Li-ion"
    
    order = MockOrder()
    result = calculate_test_time(order)
    
    T_charge = (3.0 / 1.0) * 60 * 1.3
    T_discharge = (3.0 / 1.0) * 60
    T_storage = (0.5 * 3.0 / 1.0) * 60
    T_single = T_charge + 20 + T_discharge + 20 + T_storage
    T_effective = T_single + 4
    
    assert result == T_effective

def test_calculate_test_time_zero_current():
    class MockOrder:
        capacity_Ah = 3.0
        I_charge = 0.0
        I_discharge = 1.0
        k_CV = 1.3
        cell_type = "Li-ion"
    
    order = MockOrder()
    
    with pytest.raises(ValueError):
        calculate_test_time(order)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
