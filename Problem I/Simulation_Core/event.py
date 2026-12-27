from enum import Enum
from Domain_and_Data.customer import Customer
from Domain_and_Data.station import Station
class EventType(Enum):
    """Enum for event types."""
    ARRIVAL = 1
    DEPARTURE = 2

class Event:
    """Class representing an event in the simulation."""

    def __init__(
        self,
        event_type: EventType,
        time: float,
        customer: Customer,
        station: Station = None,
        server=None
    ):
        self.event_type = event_type
        self.time = time
        self.customer = customer
        self.station = station
        self.server = server

    def _sort_key(self):
        # FIX 2: time first, then DEPARTURE before ARRIVAL, then the lower customer id.
        # The enum values (ARRIVAL=1, DEPARTURE=2) are the wrong way round for this,
        # so the priority is written explicitly.
        priority = 0 if self.event_type == EventType.DEPARTURE else 1
        return (self.time, priority, self.customer.id)

    def __lt__(self, other):
        """Less than comparison: time, then departures first, then customer id."""
        return self._sort_key() < other._sort_key()  # FIX 3: was "self.time < other.time"

    def __repr__(self):
        return f"Event(type={self.event_type}, time={self.time}, customer={self.customer}, station={self.station})"