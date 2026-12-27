from Simulation_Core.simulation import Simulator
from Domain_and_Data.distributions import DiscreteDistribution
from UI_and_Experiments.gui import launch_gui

# Theoretical service tables (same values as the problem statement), used only for validation.
TELLER_DIST = DiscreteDistribution([2, 3, 4], [0.20, 0.30, 0.50])
CSE_DIST = DiscreteDistribution([4, 6, 8], [0.20, 0.50, 0.30])


def print_measures(result):
    """Print the five performance measures (requirements 1 to 5)."""
    print("\n1. Average service time by customer type (min)")
    for customer_type, value in result.avg_service_by_type.items():
        print(f"   {customer_type:<10} {value:.3f}")

    print("\n2. Average waiting time (min)")
    for station, value in result.avg_wait_by_station.items():
        print(f"   {station:<10} {value:.3f}")
    print(f"   {'All':<10} {result.avg_wait_all:.3f}")

    print("\n3. Maximum queue length")
    for station, value in result.max_queue.items():
        print(f"   {station:<10} {value}")

    print("\n4. Probability that a customer waits")
    for station, value in result.p_wait.items():
        print(f"   {station:<10} {value:.3f}")

    print("\n5. Idle fraction of the server")
    for station, value in result.idle_fraction.items():
        print(f"   {station:<10} {value:.3f}")


def print_validation(result, simulator):
    """Compare experimental and theoretical means (questions 6 and 7), using the records table."""
    records = result.records

    print("\n6. Service time: theoretical vs experimental (min)")
    service_means = records.groupby("type")["service"].mean()
    print(f"   {'CASH':<10} theoretical {TELLER_DIST.theoretical_mean():.3f} | experimental {service_means['CASH']:.3f}")
    print(f"   {'ACCOUNT':<10} theoretical {CSE_DIST.theoretical_mean():.3f} | experimental {service_means['ACCOUNT']:.3f}")

    print("\n7. Inter-arrival time: theoretical vs experimental (min)")
    arrivals = records.sort_values("customer_id")["arrival"]
    gaps = arrivals.diff()
    gaps.iloc[0] = arrivals.iloc[0]  # the first gap is measured from time 0
    theoretical = simulator.interarrival_distribution.theoretical_mean()
    print(f"   theoretical {theoretical:.3f} | experimental {gaps.mean():.3f}")


def main():
    """Launch the graphical application."""
    launch_gui()



if __name__ == "__main__":
    main()