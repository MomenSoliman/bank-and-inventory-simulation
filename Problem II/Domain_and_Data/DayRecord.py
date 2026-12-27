
from dataclasses import dataclass

@dataclass
class DayRecord:

    day: int
    arrived_qty: int
    beg_showroom: int
    beg_inventory: int
    demand_rn: float
    demand: int
    sold: int
    shortage: int
    end_showroom: int
    end_inventory: int
    is_review_day: bool
    order_qty: int
    lead_rn: float | None
    lead_time: int | None
    arrival_day: int | None
    daily_profit: float