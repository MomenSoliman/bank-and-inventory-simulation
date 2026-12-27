# Problem I - Bank Multi-Channel Queue Simulation

A discrete-event simulation of a bank with three service stations, written in Python.
It estimates waiting times, queue lengths, waiting probabilities and server idle time,
and checks the random generators against their theoretical distributions.

## Highlights

- **Event-driven engine:** a heap-based event list, with a single simulation clock owned by `Simulator`.
- **Reproducible runs:** simultaneous events are ordered by a fixed rule (departures before arrivals, then lower customer id), so the same seed always gives the same result.
- **Custom random-number generator:** an LCG with a mid-square output step, with independent streams for arrivals, customer type and service times.
- **Empirical distributions:** cumulative tables with inverse-transform sampling, and theoretical means available for validation.
- **Validated results:** experimental service and inter-arrival means are compared with the theoretical values, and a run was cross-checked against an independent reference simulation.
- **Full data trail:** every customer is recorded in a pandas DataFrame (arrival, inter-arrival, start, end, wait, service), with CSV export.
- **Desktop GUI:** a Tkinter window with a summary, a records table and charts (average wait, waiting probability, maximum queue, idle fraction, and waiting time over time).
- **Object-oriented design:** small classes with a single responsibility (customer, server, station, bank, event, statistics, result).

## Model

| Station | Serves | Queue |
|---|---|---|
| Drive-in teller | Cash customers | Up to 2 waiting cars, plus the car being served |
| Inside teller | Cash customers (overflow from the drive-in) | Unlimited |
| Customer service employee (CSE) | Account customers | Unlimited |

- 30% of customers need an account service (CSE) and 70% need a cash service (teller).
- A cash customer goes to the drive-in teller while its waiting line has room, otherwise inside.
- Inter-arrival times, teller service times and CSE service times follow the discrete distributions from the problem statement.

## Performance measures

`SimulationResult` reports:

| Measure | Field |
|---|---|
| Average service time by customer type | `avg_service_by_type` |
| Average waiting time per station | `avg_wait_by_station` |
| Average waiting time, all customers | `avg_wait_all` |
| Maximum queue length per station | `max_queue` |
| Probability that a customer waits | `p_wait` |
| Idle fraction of each server | `idle_fraction` |
| Per-customer records | `records` (DataFrame) |

## Project structure

```
Problem I/
├── main.py                  # runs one simulation and prints the results
├── Domain_and_Data/
│   ├── customer.py          # CustomerType enum and Customer dataclass
│   ├── server.py            # a single server (busy state and busy time)
│   ├── station.py           # server + waiting queue + statistics
│   ├── StationStats.py      # waiting, queue and service statistics
│   ├── distributions.py     # discrete distribution (CDF table, sampling, mean)
│   └── Rand_Generator.py    # LCG + mid-square random generator
├── Simulation_Core/
│   ├── bank.py              # stations and customer routing
│   ├── event.py             # arrival/departure events and their ordering
│   ├── simulation.py        # event loop (Simulator)
│   ├── SimulationConfig.py  # simulation parameters
│   └── SimulationResult.py  # summary measures and records table
└── UI_and_Experiments/
    ├── gui.py               # Tkinter interface
    └── experiments.py       # experiment runner
```

## Running

Install the requirements once:

```bash
pip install pandas matplotlib
```

Tkinter ships with Python on Windows and macOS. On Linux, install it with `sudo apt install python3-tk`.

From the `Problem I` folder:

```bash
python main.py                          # one run, results printed in the terminal
python UI_and_Experiments/gui.py        # the graphical interface
```

In the GUI, enter the number of customers and a seed, click **Run simulation**,
then browse the Summary, Records and Charts tabs. Use **Export records to CSV** to save every row.

## Example run

Seed 20261216, 100 customers:

| Station | Avg wait (min) | P(wait) | Max queue | Idle fraction |
|---|---|---|---|---|
| Drive-in | 3.76 | 0.88 | 2 | 0.281 |
| Inside | 1.73 | 0.47 | 2 | 0.796 |
| CSE | 31.74 | 0.97 | 11 | 0.013 |

Overall average wait: 13.25 min. Average service time: 3.34 min (cash) and 6.63 min (account).

The customer service desk is the bottleneck: account customers arrive about every 6 minutes
and each needs about 6.2 minutes of service, so its queue keeps growing while the tellers stay lightly loaded.

## Modelling assumptions

- At the same time, departures are processed before arrivals, then the lower customer id first.
- The drive-in limit counts waiting cars only, not the car at the teller.
- The first arrival happens after the first drawn inter-arrival time.
- Waiting time is `start - arrival`, averaged over every customer served at that station, including zero waits.
- Idle fraction is `1 - busy time / total simulation time`, where the total simulation time is the time of the last departure in the system.

## Roadmap

- Replicated runs with 95% confidence intervals.
- Comparison of adding one extra employee (drive-in teller, inside teller or customer service) to find which reduces the average wait the most.

## Requirements

- Python 3.10 or newer
- pandas
- matplotlib
- Tkinter (for the GUI)
