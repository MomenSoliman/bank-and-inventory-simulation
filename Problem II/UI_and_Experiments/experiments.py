import math
from Simulation_Core.SimulationResult import SimulationResult

T_TABLE = {
    1: 12.706,
    2: 4.303,
    3: 3.182,
    4: 2.776,
    5: 2.571,
    6: 2.447,
    7: 2.365,
    8: 2.306,
    9: 2.262,
    10: 2.228,
    11: 2.201,
    12: 2.179,
    13: 2.160,
    14: 2.145,
    15: 2.131,
    16: 2.120,
    17: 2.110,
    18: 2.101,
    19: 2.093,
    20: 2.086,
    21: 2.080,
    22: 2.074,
    23: 2.069,
    24: 2.064,
    25: 2.060,
    26: 2.056,
    27: 2.052,
    28: 2.048,
    29: 2.045,
}

def get_t_crit(df):
    if df in T_TABLE:
        return T_TABLE[df]

    return None

def calc_stats(vals):
    r = len(vals)
    if r == 0:
        return 0.0, 0.0, 0.0
    mean = sum(vals) / r
    if r == 1:
        return mean, 0.0, 0.0

    sq_sum = 0.0
    for y in vals:
        sq_sum += (y - mean) ** 2
    std = math.sqrt(sq_sum / (r - 1))

    t_crit = get_t_crit(r - 1)
    half_width = t_crit * (std / math.sqrt(r))
    return mean, std, half_width


def run_t_test(vals, mu_0):
    r = len(vals)
    if r < 2:
      return 0.0, 0.0, None
    
    mean, std, _ = calc_stats(vals)
    t_crit = get_t_crit(r - 1)
    if std == 0:
     if mean == mu_0:
        return 0.0, t_crit, True

     t_0 = float("inf") if mean > mu_0 else float("-inf")
     return t_0, t_crit, False
  
    t_0 = (mean - mu_0) / (std / math.sqrt(r))
    is_match = abs(t_0) < t_crit
    return t_0, t_crit, is_match


def chi_square_demand(records):
    probs = [0.20, 0.34, 0.36, 0.10]
    counts = [0, 0, 0, 0]
    for rec in records:
        if 0 <= rec.demand <= 3:
            counts[rec.demand] += 1

    total_days = len(records)
    chi_sq = 0.0
    for i in range(4):
        expected = total_days * probs[i]
        if expected > 0:
            chi_sq += ((counts[i] - expected) ** 2) / expected

    # Critical value for df = 3, alpha = 0.05 is 7.815
    return chi_sq, 7.815, chi_sq < 7.815


def run_replications(run_fn, n_val=3, reps=30, base_seed=1):
    profits = []
    showrooms = []
    inventories = []
    shortages = []
    demands = []
    leads = []

    for i in range(reps):
        records = run_fn(n_val, base_seed + i)
        res = SimulationResult.from_records(records)

        profits.append(res.avg_daily_profit)
        showrooms.append(res.avg_end_showroom)
        inventories.append(res.avg_end_inventory)
        shortages.append(res.shortage_days)
        demands.append(res.avg_demand)
        if res.avg_lead_time > 0:
            leads.append(res.avg_lead_time)

    p_mean, _, p_ci = calc_stats(profits)
    s_mean, _, s_ci = calc_stats(showrooms)
    i_mean, _, i_ci = calc_stats(inventories)
    sh_mean, _, sh_ci = calc_stats(shortages)

    t_dem, crit_dem, ok_dem = run_t_test(demands, 1.36)
    t_lead, crit_lead, ok_lead = run_t_test(leads, 1.85)

    return {
        "N": n_val,
        "avg_profit": p_mean,
        "profit_ci": p_ci,
        "avg_showroom": s_mean,
        "showroom_ci": s_ci,
        "avg_inventory": i_mean,
        "inventory_ci": i_ci,
        "avg_shortage_days": sh_mean,
        "shortage_ci": sh_ci,
        "t_demand": t_dem,
        "t_demand_crit": crit_dem,
        "demand_match": ok_dem,
        "t_lead": t_lead,
        "t_lead_crit": crit_lead,
        "lead_match": ok_lead,
        "avg_demand": calc_stats(demands)[0],
        "avg_lead_time": calc_stats(leads)[0],
    }


def compare_n_values(run_fn, n_list=None, reps=30, base_seed=1):
    if n_list is None:
        n_list = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

    results = []
    for n_val in n_list:
        results.append(run_replications(run_fn, n_val, reps, base_seed))
    return results