from Domain_and_Data.distributions import DiscreteDistribution
from Domain_and_Data.Rand_Generator import RandomGenerator
from Domain_and_Data.DayRecord import DayRecord
from .SimulationConfig import SimulationConfig
from .dealer import CarDealer


class Simulator:
    """Runs the car dealer day by day and records every day in a DayRecord."""

    def __init__(self, config: SimulationConfig | None = None):
        self.config = config if config is not None else SimulationConfig()
        # Table 1 and Table 2 from the project statement
        self.demand_distribution = DiscreteDistribution([0, 1, 2, 3], [0.2, 0.34, 0.36, 0.1])
        self.lead_time_distribution = DiscreteDistribution([1, 2, 3], [0.4, 0.35, 0.25])
        # one random stream per input, like Problem I
        self._demand_rng = RandomGenerator(self.config.seed + 1)
        self._lead_rng = RandomGenerator(self.config.seed + 2)
        self.dealer = CarDealer(self.config)

    def run(self) -> list[DayRecord]:
        """Simulate all days and return the calendar table (one DayRecord per day)."""
        records = []
        for day in range(1, self.config.num_days + 1):
            records.append(self._simulate_day(day))
        return records

    def _simulate_day(self, day) -> DayRecord:
        """One day, in the agreed order: receive -> sell -> record -> review."""
        # 1. start of day: receive any order due today
        arrived_qty = self.dealer.receive_orders(day)
        beg_showroom = self.dealer.showroom
        beg_inventory = self.dealer.inventory

        # 2. during the day: random demand, then sell
        demand_rn = self._demand_rng.random()
        demand = self.demand_distribution.draw(demand_rn)
        sold, shortage = self.dealer.sell(demand)

        # 3. end of day: count the cars left
        end_showroom = self.dealer.showroom
        end_inventory = self.dealer.inventory

        # 4. review day: order to fill both places to the max
        is_review_day = day % self.config.review_period == 0
        order_qty = 0
        lead_rn = None
        lead_time = None
        arrival_day = None
        if is_review_day:
            order_qty = self.dealer.order_quantity()
            if order_qty > 0:
                lead_rn = self._lead_rng.random()
                lead_time = self.lead_time_distribution.draw(lead_rn)
                arrival_day = self.dealer.place_order(day, order_qty, lead_time)

        # daily net profit = sales - holding (end of day cars) - order cost (if ordered today)
        daily_profit = (self.config.profit_per_car * sold
                        - self.config.holding_cost * (end_showroom + end_inventory)
                        - (self.config.order_cost if order_qty > 0 else 0))

        return DayRecord(day, arrived_qty, beg_showroom, beg_inventory,
                         demand_rn, demand, sold, shortage,
                         end_showroom, end_inventory, is_review_day,
                         order_qty, lead_rn, lead_time, arrival_day, daily_profit)


def run_simulation(review_period: int, seed: int) -> list[DayRecord]:
    """The run_fn used by experiments.py: one run with a given N and seed."""
    # seed * 100 keeps the demand / lead streams of different replications apart
    config = SimulationConfig(review_period=review_period, seed=seed * 100)
    return Simulator(config).run()