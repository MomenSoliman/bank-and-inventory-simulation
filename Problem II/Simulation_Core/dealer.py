from .SimulationConfig import SimulationConfig


class CarDealer:
    """The car dealer: cars in the showroom, cars in the inventory, and orders on the way."""

    def __init__(self, config: SimulationConfig):
        self.config = config
        self.showroom = config.initial_showroom      # cars in the showroom now
        self.inventory = config.initial_inventory    # cars in the inventory now
        # orders on the way: {arrival day: quantity}
        self.pending_orders = {config.initial_order_arrival_day: config.initial_order_qty}
        self.on_order = config.initial_order_qty     # total cars on the way

    def receive_orders(self, day) -> int:
        """Start of day: receive today's order, fill the showroom first, the rest to the inventory."""
        qty = self.pending_orders.pop(day, 0)        # 0 if nothing arrives today
        to_showroom = min(qty, self.config.showroom_capacity - self.showroom)
        self.showroom += to_showroom
        self.inventory += qty - to_showroom
        self.on_order -= qty
        return qty

    def sell(self, demand) -> tuple[int, int]:
        """Sell from the inventory first, then the showroom. Unmet demand is lost."""
        from_inventory = min(demand, self.inventory)
        self.inventory -= from_inventory
        from_showroom = min(demand - from_inventory, self.showroom)
        self.showroom -= from_showroom
        sold = from_inventory + from_showroom
        shortage = demand - sold                     # lost opportunity
        return sold, shortage

    def order_quantity(self) -> int:
        """Cars needed to fill both places to the max, counting cars already on the way."""
        max_cars = self.config.showroom_capacity + self.config.inventory_capacity
        return max_cars - (self.showroom + self.inventory) - self.on_order

    def place_order(self, day, qty, lead_time) -> int:
        """Place an order at the end of the day; it arrives at the start of day + lead_time + 1."""
        arrival_day = day + lead_time + 1
        # add (not overwrite) in case two orders arrive on the same day
        self.pending_orders[arrival_day] = self.pending_orders.get(arrival_day, 0) + qty
        self.on_order += qty
        return arrival_day