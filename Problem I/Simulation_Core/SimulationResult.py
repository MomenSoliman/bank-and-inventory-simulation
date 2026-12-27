from dataclasses import dataclass, field
import pandas as pd
from Domain_and_Data.station import StationType  # FIX 1: needed for the dictionary below

@dataclass
class SimulationResult:
    avg_service_by_type: dict[str, float] = field(default_factory=dict) #Q1: average service time per customer type
    avg_wait_by_station: dict[str, float] = field(default_factory=dict) #Q2: average waiting time per station
    avg_wait_all: float = 0.0 #Q2: average waiting time across all customers
    max_queue: dict[str, int] = field(default_factory=dict) #Q3: maximum queue length per station
    p_wait: dict[str, float] = field(default_factory=dict) #Q4: probability that a customer waits per station
    idle_fraction: dict[str, float] = field(default_factory=dict) #Q5: idle fraction of each station's server

    STATION_NAMES = {
        StationType.DRIVE_IN: "Drive_in",
        StationType.INSIDE: "Inside",
        StationType.CSE: "CSE"
    }

    # ACCOUNT customers are served only by the CSE; CASH customers by Drive_in or Inside.
    STATIONS_BY_TYPE = {
        "ACCOUNT": ["CSE"],
        "CASH": ["Drive_in", "Inside"]
    }
    @classmethod
    def from_stations(cls, stations: list, clock: float) -> "SimulationResult":
        stats_by_name = {cls.STATION_NAMES[station.station_type]: station.stats for station in stations}

        result = cls()
        # FIX: restored block, per-station measures (requirements 2 to 5)
        for name, stats in stats_by_name.items():
            result.avg_wait_by_station[name] = cls._safe_divide(stats.total_wait, stats.n_served)
            result.max_queue[name] = stats.max_queue_len
            result.p_wait[name] = cls._safe_divide(stats.n_waited, stats.n_served)
            if clock > 0:
                result.idle_fraction[name] = 1 - stats.total_service / clock
            else:
                result.idle_fraction[name] = 0.0

        # FIX: restored block, overall average wait (requirement 2)
        total_wait = sum(stats.total_wait for stats in stats_by_name.values())
        total_served = sum(stats.n_served for stats in stats_by_name.values())
        result.avg_wait_all = cls._safe_divide(total_wait, total_served)

        # FIX: restored block, average service time by customer type (requirement 1)
        for customer_type, station_names in cls.STATIONS_BY_TYPE.items():
            type_stats = [stats_by_name[name] for name in station_names if name in stats_by_name]
            type_service = sum(stats.total_service for stats in type_stats)
            type_served = sum(stats.n_served for stats in type_stats)
            result.avg_service_by_type[customer_type] = cls._safe_divide(type_service, type_served)

        # records table with the interarrival column
        rows = []
        for station in stations:
            name = cls.STATION_NAMES[station.station_type]
            for row in station.stats.get_records():
                rows.append({"station": name, **row})
        columns = ["station", "customer_id", "type", "arrival", "start", "end", "wait", "service"]
        records = pd.DataFrame(rows, columns=columns).sort_values("customer_id").reset_index(drop=True)
        if not records.empty:
            gaps = records["arrival"].diff()
            gaps.iloc[0] = records["arrival"].iloc[0]
            records.insert(records.columns.get_loc("arrival") + 1, "interarrival", gaps)
        result.records = records

        return result

    @staticmethod
    def _safe_divide(numerator: float, denominator: float) -> float:
        # Returns 0.0 instead of raising when nothing was recorded (e.g. no customers served).
        return numerator / denominator if denominator > 0 else 0.0
