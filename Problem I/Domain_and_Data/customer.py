from dataclasses import dataclass
from enum import Enum
from Domain_and_Data.distributions import DiscreteDistribution
class CustomerType(Enum):
    """Enum for customer types."""
    ACCOUNT = 1 #CSE
    CASH = 2 #cash deposit or withdrawal

class Customer:
    def __init__(self, id: int, type: CustomerType, arrival: float):
        self.id = id
        self.type = type
        self.arrival = arrival
        self.start = None
        self.end = None
        self.service_distribution = DiscreteDistribution([2,3,4], [0.20,0.30,0.50])  if self.type == CustomerType.CASH else DiscreteDistribution([4,6,8], [0.20,0.50,0.30]) # set later with a setter or an add method
        self.service_duration = None  # This will be set when the service starts

    def wait_time(self) -> float:
        """Return the time spent waiting before service (start - arrival)."""
        if self.start is None:
            raise ValueError(f"Customer {self.id} has no service start time yet.")
        return self.start - self.arrival

    def service_time(self) -> float:
        """Return the time spent in service (end - start)."""
        return self.service_duration
    
    # def end_time(self) -> float:
    #     if self.start is None or self.end is None:
    #         raise ValueError(f"Customer {self.id} has not finished service yet.")
    #     self.end = self.start + self.service_time()
    #     return self.end
