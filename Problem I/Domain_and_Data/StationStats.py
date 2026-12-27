from dataclasses import dataclass, field
# FIX 1: removed "import pandas as pd", this class no longer needs it

@dataclass
class StationStats:
    total_wait: float = 0.0 #total waiting time of the customers served at the station
    n_waited: int = 0 #number of customers who had to wait before service
    max_queue_len: int = 0 #longest queue observed at the station
    n_served: int = 0 #number of customers served at the station
    total_service: float = 0.0 #total service time of the customers served at the station
    # one plain dict per served customer, shown nowhere in the printout
    _rows: list = field(default_factory=list, repr=False)

    def record(self, customer):
        # Called once per customer when they finish service at this station.
        wait = customer.wait_time()
        self.total_wait += wait
        if wait > 0:
            self.n_waited += 1
        self.n_served += 1
        self.total_service += customer.service_time()
        self._rows.append({
            "customer_id": customer.id,
            "type": customer.type.name,
            "arrival": customer.arrival,
            "start": customer.start,
            "end": customer.end,
            "wait": wait,
            "service": customer.service_time(),
        })

    # FIX 2: public accessor, so SimulationResult doesn't read the private _rows list
    def get_records(self):
        return list(self._rows)

    # FIX 3: removed to_dataframe(), the table is built in SimulationResult