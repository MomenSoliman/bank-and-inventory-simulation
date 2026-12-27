from dataclasses import dataclass, field

@dataclass
class SimulationConfig:
    p_account: float = 0.3 #probability of accout services 
    drive_in_capacity: int = 2 #capacity of drive in station
    drive_in_servers: int = 1
    inside_servers: int = 1
    cse_servers: int = 1
    customer_number: int = 100 #number of customers to be simulated
    seed: int = 33435232 #seed for random number generator