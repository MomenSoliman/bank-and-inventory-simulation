import tkinter as tk
from tkinter import ttk, messagebox
from dataclasses import asdict

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from Simulation_Core.simulation import Simulator, run_simulation
from Simulation_Core.SimulationConfig import SimulationConfig
from Simulation_Core.SimulationResult import SimulationResult
from UI_and_Experiments.experiments import run_replications, compare_n_values

COLUMNS = ["day", "arrived_qty", "beg_showroom", "beg_inventory", "demand_rn", "demand", "sold",
           "shortage", "end_showroom", "end_inventory", "order_qty", "lead_rn", "lead_time",
           "arrival_day", "daily_profit"]
HEADERS = ["Day", "Arrived", "Beg S", "Beg I", "Demand RN", "Demand", "Sold", "Short.",
           "End S", "End I", "Order", "Lead RN", "Lead", "Arrival", "Profit"]


def fmt_cell(key, value):
    if value is None:
        return "-"
    if key in ("demand_rn", "lead_rn"):
        return f"{value:.4f}"
    if key == "daily_profit":
        return f"{value:,.0f}"
    if key == "order_qty" and value == 0:
        return "-"
    return str(value)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Problem II - Car Dealer Inventory Simulation")
        self.geometry("1150x700")

        # inputs
        top = ttk.Frame(self, padding=8)
        top.pack(fill="x")
        self.n_var = tk.IntVar(value=3)
        self.days_var = tk.IntVar(value=100)
        self.reps_var = tk.IntVar(value=30)
        for label, var in (("Review period N", self.n_var), ("Days", self.days_var), ("Replications", self.reps_var)):
            ttk.Label(top, text=label).pack(side="left", padx=(10, 3))
            ttk.Spinbox(top, from_=1, to=1000, textvariable=var, width=6).pack(side="left")
        ttk.Button(top, text="Run simulation", command=self.run_one).pack(side="left", padx=10)
        ttk.Button(top, text="Run experiments", command=self.run_experiments).pack(side="left")

        # tabs
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, padx=8, pady=8)
        self.tab_table = ttk.Frame(tabs)
        self.tab_results = ttk.Frame(tabs)
        self.tab_units = ttk.Frame(tabs)
        self.tab_best = ttk.Frame(tabs)
        tabs.add(self.tab_table, text="Calendar table")
        tabs.add(self.tab_results, text="Results")
        tabs.add(self.tab_units, text="Ending units chart")
        tabs.add(self.tab_best, text="Best N chart")

        # calendar table
        self.tree = ttk.Treeview(self.tab_table, columns=COLUMNS, show="headings")
        for c, h in zip(COLUMNS, HEADERS):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=70, anchor="center")
        scroll = ttk.Scrollbar(self.tab_table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # results text
        self.text = tk.Text(self.tab_results, font=("Consolas", 11))
        self.text.pack(fill="both", expand=True)

        # charts
        self.fig_units, self.canvas_units = self.make_chart(self.tab_units)
        self.fig_best, self.canvas_best = self.make_chart(self.tab_best)

    def make_chart(self, parent):
        fig = Figure(figsize=(8, 5), dpi=100)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        return fig, canvas

    def run_one(self):
        n, days = self.n_var.get(), self.days_var.get()
        records = Simulator(SimulationConfig(review_period=n, num_days=days)).run()
        res = SimulationResult.from_records(records)

        self.tree.delete(*self.tree.get_children())
        for r in records:
            d = asdict(r)
            self.tree.insert("", "end", values=[fmt_cell(c, d[c]) for c in COLUMNS])

        self.text.delete("1.0", "end")
        self.text.insert("end",
            f"One run: N = {n}, {days} days\n\n"
            f"Q1  Avg ending units: showroom {res.avg_end_showroom:.3f} | inventory {res.avg_end_inventory:.3f}\n"
            f"Q2  Shortage days: {res.shortage_days}\n"
            f"Q3  Avg net profit per day: {res.avg_daily_profit:,.2f} LE\n"
            f"Q4  Demand: theoretical 1.36 | experimental {res.avg_demand:.3f}\n"
            f"Q5  Lead time: theoretical 1.85 | experimental {res.avg_lead_time:.3f}\n")

        self.fig_units.clear()
        ax = self.fig_units.add_subplot(111)
        x = [r.day for r in records]
        ax.step(x, [r.end_showroom for r in records], where="mid", label="Showroom (max 5)")
        ax.step(x, [r.end_inventory for r in records], where="mid", label="Inventory (max 10)")
        ax.set_title(f"Ending units per day (N = {n})")
        ax.set_xlabel("Day")
        ax.set_ylabel("Cars")
        ax.legend()
        ax.grid(alpha=0.3)
        self.canvas_units.draw()

    def run_experiments(self):
        n, reps = self.n_var.get(), self.reps_var.get()
        if not 2 <= reps <= 30:
            messagebox.showerror("Replications", "Replications must be between 2 and 30 (t-table limit).")
            return
        self.config(cursor="watch")
        self.update()
        res = run_replications(run_simulation, n_val=n, reps=reps)
        results = compare_n_values(run_simulation, reps=reps)
        best = max(results, key=lambda r: r["avg_profit"])
        self.config(cursor="")

        self.text.delete("1.0", "end")
        self.text.insert("end",
            f"{reps} replications, N = {n}  (mean +/- 95% CI)\n\n"
            f"Q1  Showroom {res['avg_showroom']:.3f} +/- {res['showroom_ci']:.3f} | "
            f"Inventory {res['avg_inventory']:.3f} +/- {res['inventory_ci']:.3f}\n"
            f"Q2  Shortage days {res['avg_shortage_days']:.2f} +/- {res['shortage_ci']:.2f}\n"
            f"Q3  Avg profit per day {res['avg_profit']:,.2f} +/- {res['profit_ci']:,.2f} LE\n"
            f"Q4  Demand mean {res['avg_demand']:.3f}, t0 = {res['t_demand']:.3f}, "
            f"t crit = {res['t_demand_crit']}, match = {res['demand_match']}\n"
            f"Q5  Lead time mean {res['avg_lead_time']:.3f}, t0 = {res['t_lead']:.3f}, "
            f"t crit = {res['t_lead_crit']}, match = {res['lead_match']}\n\n"
            f"Q6  Profit for each N:\n")
        for r in results:
            self.text.insert("end", f"    N = {r['N']:>2}: {r['avg_profit']:>10,.2f} +/- {r['profit_ci']:,.2f}"
                                    f"   shortage days {r['avg_shortage_days']:.2f}\n")
        self.text.insert("end", f"\n    Best N = {best['N']}\n")

        self.fig_best.clear()
        ax = self.fig_best.add_subplot(111)
        ax.errorbar([r["N"] for r in results], [r["avg_profit"] for r in results],
                    yerr=[r["profit_ci"] for r in results], marker="o", capsize=4)
        ax.axhline(0, color="gray", linewidth=0.8)
        ax.set_title(f"Average daily net profit vs N ({reps} replications, 95% CI)")
        ax.set_xlabel("Review period N (days)")
        ax.set_ylabel("Avg daily net profit (LE)")
        ax.set_xticks(range(1, 11))
        ax.grid(alpha=0.3)
        self.canvas_best.draw()


if __name__ == "__main__":
    App().mainloop()
