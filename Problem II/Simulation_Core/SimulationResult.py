from dataclasses import dataclass
from Domain_and_Data.DayRecord import DayRecord


@dataclass
class SimulationResult:

    avg_end_showroom: float 
    avg_end_inventory: float  
    shortage_days: int 
    avg_daily_profit: float  
    avg_demand: float  
    avg_lead_time: float  
       # EXTRAS
    total_lost_cars: int
    total_orders: int
    showroom_occupancy: float
    inventory_occupancy: float

    @staticmethod
    def _safe_divide(a: float, b: float) -> float:
        if b == 0:
            return 0.0
        return a / b

    @classmethod
    def from_records(cls, records: list[DayRecord]) -> "SimulationResult":
        days = len(records)
        if days == 0:
            return cls(
                0.0, 0.0, 0, 0.0, 0.0, 0.0,
                0, 0, 0.0, 0.0
            )

        sum_showroom = 0
        sum_inventory = 0
        shortage_days = 0
        sum_profit = 0.0
        sum_demand = 0
        sum_lead_time = 0
        orders_count = 0
        total_lost_cars = 0
        total_orders = 0

        for r in records:
            sum_showroom += r.end_showroom
            sum_inventory += r.end_inventory
            if r.shortage > 0:
                shortage_days += 1
            sum_profit += r.daily_profit
            sum_demand += r.demand
            total_lost_cars += r.shortage

            if r.lead_time is not None:
                sum_lead_time += r.lead_time
                orders_count += 1

            if r.order_qty > 0:
                total_orders += 1

        return cls(
            avg_end_showroom=cls._safe_divide(sum_showroom, days),
            avg_end_inventory=cls._safe_divide(sum_inventory, days),
            shortage_days=shortage_days,
            avg_daily_profit=cls._safe_divide(sum_profit, days),
            avg_demand=cls._safe_divide(sum_demand, days),
            avg_lead_time=cls._safe_divide(sum_lead_time, orders_count),
            # EXTRAS
            total_lost_cars=total_lost_cars,
            total_orders=total_orders,
            showroom_occupancy=cls._safe_divide(
                sum_showroom, days * 5
            ) * 100,
            inventory_occupancy=cls._safe_divide(
                sum_inventory, days * 10
            ) * 100,
        )