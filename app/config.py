import os
from datetime import time

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app/db.sqlite3")
DEV_MODE = os.getenv("DEV_MODE", "True") == "True"

WORK_DAY_START = "08:00"
WORK_DAY_END = "17:00"
WORK_DAYS = [0, 1, 2, 3, 4]

T_SETUP_MINUTES = 4

DEFAULT_K_CV = {
    "Li-ion": 1.3,
    "LFP": 1.2,
    "LiPo": 1.35,
    "LTO": 1.1,
}

def str_to_time(s):
    h, m = map(int, s.split(":"))
    return time(hour=h, minute=m)

WORK_START = str_to_time(WORK_DAY_START)
WORK_END = str_to_time(WORK_DAY_END)
