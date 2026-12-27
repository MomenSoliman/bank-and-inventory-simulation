from dataclasses import asdict
import pandas as pd

from Simulation_Core.simulation import Simulator, run_simulation
from Simulation_Core.SimulationConfig import SimulationConfig
from Simulation_Core.SimulationResult import SimulationResult
from UI_and_Experiments.experiments import run_replications, compare_n_values


def print_calendar_table(days: int = 10):
    """Print the simulation (calendar) table for the first few days."""
    records = Simulator(SimulationConfig(num_days=days)).run()
    table = pd.DataFrame([asdict(r) for r in records])
    print(table.to_string(index=False))


def print_answers(result: SimulationResult):
    """Print questions 1-5 for one run."""
    print(f"1. Avg ending units: showroom {result.avg_end_showroom:.3f} | inventory {result.avg_end_inventory:.3f}")
    print(f"2. Shortage days: {result.shortage_days}")
    print(f"3. Avg net profit per day: {result.avg_daily_profit:,.2f} LE")
    print(f"4. Demand: theoretical 1.36 | experimental {result.avg_demand:.3f}")
    print(f"5. Lead time: theoretical 1.85 | experimental {result.avg_lead_time:.3f}")


def print_experiments():
    """Replications for N = 3 (t-test for Q4, Q5) and comparison of N values (Q6)."""
    res = run_replications(run_simulation, n_val=3, reps=30)
    print(f"Avg profit per day: {res['avg_profit']:,.2f} +/- {res['profit_ci']:,.2f}")
    print(f"Q4 demand: mean {res['avg_demand']:.3f}, t0 = {res['t_demand']:.3f}, "
          f"t crit = {res['t_demand_crit']}, match = {res['demand_match']}")
    print(f"Q5 lead time: mean {res['avg_lead_time']:.3f}, t0 = {res['t_lead']:.3f}, "
          f"t crit = {res['t_lead_crit']}, match = {res['lead_match']}")

    print("\nQ6: average profit per day for each N (30 replications each)")
    results = compare_n_values(run_simulation)
    for r in results:
        print(f"   N = {r['N']:>2}: {r['avg_profit']:>10,.2f} +/- {r['profit_ci']:,.2f}"
              f"   shortage days {r['avg_shortage_days']:.2f}")
    best = max(results, key=lambda r: r["avg_profit"])
    print(f"   Best N = {best['N']}")


def main():
    print("=" * 60)
    print("Calendar table (first 10 days, N = 3)")
    print("=" * 60)
    print_calendar_table()

    print("\n" + "=" * 60)
    print("One run of 100 days (N = 3)")
    print("=" * 60)
    print_answers(SimulationResult.from_records(Simulator().run()))

    print("\n" + "=" * 60)
    print("Experiments")
    print("=" * 60)
    print_experiments()


if __name__ == "__main__":
    main()