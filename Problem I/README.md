# Problem I - Bank Multi-Channel Queue Simulation

This package contains the implementation for the bank queue simulation in the
`Simulation Term Project` repository.

## Model

The bank has three service stations:

- **Drive-in:** configured with a queue capacity of 3.
- **Inside:** unlimited queue capacity and used for overflow cash customers.
- **CSE:** unlimited queue capacity for account customers.

`CustomerType.ACCOUNT` customers are sent to CSE. `CustomerType.CASH` customers
are sent to Drive-in while its queue can accept them and to Inside after the
drive-in capacity rule is exceeded.

## Packages

### `Domain_and_Data`

- `customer.py`: `CustomerType` enum and `Customer` dataclass.
- `server.py`: state for the single server at a station.
- `station.py`: FIFO queue, capacity, server, and station-statistics integration.
- `StationStats.py`: waiting, queue, and service statistics.
- `distributions.py`: planned discrete distribution implementation.
- `Rand_Generator.py`: planned random-number generator implementation.

### `Simulation_Core`

- `bank.py`: station definitions and customer routing.
- `event.py`: arrival/departure event and station association.
- `simulation.py`: planned event-list simulation control.
- `SimulationConfig.py`: simulation parameters.
- `SimulationResult.py`: calculation of required summary metrics.

### `UI_and_Experiments`

- `gui.py`: planned graphical interface.
- `experiments.py`: planned baseline, replication, and comparison experiments.

## Implemented classes

### `Customer`

Stores:

- unique integer `id`;
- `CustomerType` (`ACCOUNT` or `CASH`);
- `arrival`, `start`, and `end` times.

It exposes `wait_time()` and `service_time()` for completed or partially
completed service records.

### `Server`

Stores `curr_customer` and `busy_time`, and provides:

- `is_busy()`;
- `start_service(customer)`;
- `finish_service()`.

### `Station`

Stores a station type, queue capacity, FIFO deque, server, and `StationStats`.
The queue methods are `can_accept_customer()`, `enqueue_customer()`,
`dequeue_customer()`, `has_waiting()`, `start_service()`, and
`finish_service(customer)`.

The station implementation tracks a maximum queue length and records customer
statistics on service completion.

### `StationStats`

Tracks total wait, number that waited, maximum queue length, number served, and
total service time. `record(customer)` updates the statistics after completion.

### `SimulationResult`

`from_stations(stations, clock)` calculates:

| Metric | Field |
|---|---|
| Average service time by customer type | `avg_service_by_type` |
| Average waiting time per station | `avg_wait_by_station` |
| Average waiting time overall | `avg_wait_all` |
| Maximum queue length | `max_queue` |
| Probability a customer waits | `p_wait` |
| Server idle fraction | `idle_fraction` |

The result uses safe division and reports 0.0 for unavailable or empty values.

### `SimulationConfig`

Defaults:

- account probability: `0.3`;
- drive-in capacity: `3`;
- customers: `100`;
- random seed: `897`.

## Current limitations

- `main.py` does not start a simulation.
- `Simulator.run()`, `_onArrival()`, and `_onDeparture()` are placeholders.
- `distributions.py`, `Rand_Generator.py`, `gui.py`, and `experiments.py` have
  no implementation yet.
- Some bank routing code still references older station names/API methods
  (`add_customer`, `queue`, `name`, and `stats`) instead of the current
  `enqueue_customer`, `_queue`, `station_type`, and `_stats` interface.
  These surfaces need to be aligned before the application can run end-to-end.

## Usage status

The project currently provides reusable Python domain classes, but it does not
yet provide a complete runnable simulation. When development is complete,
`main.py` is intended to configure and run `Simulator`.

## Requirements

- Python 3.10 or newer
- No third-party dependency is currently required