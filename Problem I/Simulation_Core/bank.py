
from Domain_and_Data.station import Station, StationType
from Domain_and_Data.customer import CustomerType


class Bank:
    def __init__(
        self,
        drive_in_capacity: int = 3,
        drive_in_servers: int = 1,
        inside_servers: int = 1,
        cse_servers: int = 1
    ):
        self._stations = {
            "Drive_in": Station(
                StationType.DRIVE_IN,
                drive_in_capacity,
                server_count=drive_in_servers
            ),
            "Inside": Station(
                StationType.INSIDE,
                None,
                server_count=inside_servers
            ),
            "CSE": Station(
                StationType.CSE,
                None,
                server_count=cse_servers
            )
        }

    def route_customer(self, customer):
        if customer.type == CustomerType.ACCOUNT:
            return self._stations["CSE"]

        elif customer.type == CustomerType.CASH:
            if self._stations["Drive_in"].can_accept_customer():
                return self._stations["Drive_in"]
            else:
                return self._stations["Inside"]

        raise ValueError(f"Unknown customer type: {customer.type}")

    def get_all_stations(self):
        return list(self._stations.values())