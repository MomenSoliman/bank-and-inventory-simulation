
from .server import Server
from collections import deque
from .StationStats import StationStats
from enum import Enum


class StationType(Enum):
    DRIVE_IN = 1
    INSIDE = 2
    CSE = 3


class Station:
    def __init__(
        self,
        station_type: StationType,
        queue_capacity: int | None,
        server_count: int = 1
    ):
        if server_count < 1:
            raise ValueError("A station must have at least one server.")

        self.station_type = station_type
        self.queue_capacity = queue_capacity
        self.servers = [Server() for _ in range(server_count)]
        self.queue: deque = deque()
        self.stats = StationStats()

    def can_accept_customer(self):
        if self.queue_capacity is None:
            return True
        return len(self.queue) < self.queue_capacity

    def enqueue_customer(self, customer):
        if not self.can_accept_customer():
            raise Exception(
                f"Station {self.station_type} cannot accept more customers."
            )

        self.queue.append(customer)
        self.stats.max_queue_len = max(
            self.stats.max_queue_len,
            len(self.queue)
        )

    def dequeue_customer(self):
        if not self.queue:
            raise Exception(
                f"Station {self.station_type} has no customers to dequeue."
            )

        return self.queue.popleft()

    def is_busy(self):
        return all(server.is_busy() for server in self.servers)

    def has_waiting(self):
        return len(self.queue) > 0

    def get_available_server(self):
        for server in self.servers:
            if not server.is_busy():
                return server
        return None

    def start_service(self, server):
        if server not in self.servers:
            raise ValueError("Server does not belong to this station.")

        if server.is_busy():
            raise Exception(
                f"Server at {self.station_type} is already busy."
            )

        customer = self.dequeue_customer()
        server.start_service(customer)
        return customer

    def finish_service(self, server):
        if server not in self.servers:
            raise ValueError("Server does not belong to this station.")

        customer = server.finish_service()
        self.stats.record(customer)
        return customer
