from dataclasses import dataclass


@dataclass
class SimulationConfig:
    """Fixed inputs of the car dealer problem (from the project statement)."""
    review_period: int = 3                 # N: review every N days
    showroom_capacity: int = 5             # max cars in the showroom
    inventory_capacity: int = 10           # max cars in the inventory
    initial_showroom: int = 4              # showroom cars on day 1
    initial_inventory: int = 3             # inventory cars on day 1
    initial_order_qty: int = 5             # outstanding order at the start
    initial_order_arrival_day: int = 3     # it arrives at the start of day 3
    profit_per_car: float = 10000.0        # net profit per car sold (LE)
    holding_cost: float = 1000.0           # holding cost per car per day (LE)
    order_cost: float = 20000.0            # cost of placing and shipping an order (LE)
    num_days: int = 100                    # days simulated in one run
    seed: int = 20261216                   # base seed for the random generators