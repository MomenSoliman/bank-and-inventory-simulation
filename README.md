# Systems Modeling & Simulation – Term Project 2026

Two discrete-event simulation models built from scratch in Python, for the **DS331 Systems Modeling and Simulation** course at the Faculty of Computers and Artificial Intelligence, Cairo University.

| | Problem I – Bank | Problem II – Car Dealer |
|---|---|---|
| **System** | Multi-channel bank queue | Inventory with periodic review |
| **Model type** | Event-driven (event list / heap) | Time-stepped (day by day) |
| **Question** | Where do customers wait, and does one extra employee help? | How often should the dealer reorder to maximize profit? |

---

## Problem I – Bank Multi-Channel Queue

**Story:** Customers arrive at random. Cash customers go to the drive-in teller (queue limit: 2 cars), or to the inside teller if the drive-in queue is full. Account customers go to the customer service employee (CSE).

**Model**
- Event list (min-heap) with arrival and departure events; departures are processed before arrivals at the same time
- `Bank` routes each customer, `Station` holds a FIFO queue and its servers, `StationStats` records waits
- Separate random streams for inter-arrival time, customer type and service time

**Outputs:** average service time by customer type, average waiting time per station, maximum queue length, probability of waiting, server idle fraction, theoretical vs experimental means, and a comparison of adding one server to each station.

---

## Problem II – Car Dealer Inventory, (M, N) Policy

**Story:** A dealer keeps cars in a showroom (5) and a main inventory (10). Daily demand is random (0–3 cars). Every **N** days the dealer orders enough cars to refill both places. The order arrives after a random lead time (1–3 days). Unmet demand is lost.

**Model**
- Daily order of events: receive order → sell (inventory first) → record → review on days where `day mod N = 0`
- Order quantity: `Q = 15 − (showroom + inventory) − cars on order`
- An order placed at the end of day `d` with lead time `L` arrives at the start of day `d + L + 1`
- Daily profit: `10,000 × sold − 1,000 × cars held − 20,000 × order placed`

**Experiments**
- 30 independent replications of 100 days for each setting, with 95% confidence intervals
- t-test: simulated mean demand and lead time vs their theoretical values (1.36 and 1.85), both accepted
- Separate random streams for demand and lead time (common random numbers), so every N is tested on the same demand

**Results**

| Review period N | Avg daily net profit (LE) | Shortage days / 100 |
|---|---|---|
| 3 (current) | −2,850 ± 440 | 0.0 |
| 6 | 2,402 ± 459 | 0.9 |
| **9 (best)** | **3,791 ± 357** | 6.4 |
| 10 | 3,743 ± 358 | 8.9 |

Reviewing every 3 days never runs out of cars but loses money because of frequent orders and high holding cost. Reviewing about every 9 days turns the loss into a profit. N = 8–10 are statistically close.

---

## Shared Components

- **Random number generator:** linear congruential generator (`a = 1664525`, `c = 1013904223`, `m = 2^32`) with a mid-square output step, giving 4-decimal values in [0, 1)
- **Discrete distribution:** builds the CDF and maps a random number `u` to the first value with `u < F(x)`
- **Reproducible:** fixed seeds, so every run gives the same tables and results

## Project Structure

```
Problem I/  and  Problem II/
├── Domain_and_Data/        # entities, distributions, random generator
├── Simulation_Core/        # configuration, simulation engine, results
├── UI_and_Experiments/     # experiments (and GUI for Problem I)
└── main.py
```

## How to Run

Requires Python 3.10+.

```bash
pip install pandas matplotlib
```

**Problem I** (from the `Problem I` folder):
```bash
python -m UI_and_Experiments.gui
```

**Problem II** (from the `Problem II` folder):
```bash
python main.py   # calendar table, answers, experiments in the terminal
python gui.py    # desktop interface
```

## Team

| Name | ID |
|---|---|
| Moamen Soliman | 20220349 |
| Sara Ibrahim Mohamed | 20230166 |
| Rawan Ashraf Mohamed | 20240196 |
| Zeyad Mustafa Ramadan Amin | 20230162 |
| Gehad Shaban Ragab | 20220535 |
