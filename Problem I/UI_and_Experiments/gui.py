
"""
Tkinter GUI for Problem I: Bank Multi-Channel Queue.

Run from the Problem I directory:
    python UI_and_Experiments/gui.py
or:
    python -m UI_and_Experiments.gui
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# Allow both direct execution and package execution.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pandas as pd

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from Simulation_Core.simulation import Simulator
from Simulation_Core.SimulationConfig import SimulationConfig
from Domain_and_Data.customer import Customer, CustomerType


STATIONS = ("Drive_in", "Inside", "CSE")


def theoretical_service_mean(customer_type):
    """Return theoretical mean service time for a customer type."""
    customer = Customer(
        id=0,
        type=customer_type,
        arrival=0
    )
    return customer.service_distribution.theoretical_mean()


def theoretical_interarrival_mean():
    """Calculate theoretical mean inter-arrival time."""
    values = [0, 1, 2, 3]
    probabilities = [0.15, 0.25, 0.25, 0.35]

    return sum(
        value * probability
        for value, probability in zip(values, probabilities)
    )


class BankSimulationGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Bank Queue Simulation")
        self.root.geometry("1250x850")
        self.root.minsize(1000, 700)

        self.result = None
        self.simulator = None
        self.q8_results = []

        self._build_ui()

    # ==================================================
    # UI CONSTRUCTION
    # ==================================================

    def _build_ui(self):

        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)

        # ---------------- Settings ----------------

        settings = ttk.LabelFrame(
            main,
            text="Simulation Settings",
            padding=10
        )
        settings.pack(fill="x", pady=5)

        self.customer_var = tk.IntVar(value=100)
        self.seed_var = tk.IntVar(value=20261216)

        self.drive_var = tk.IntVar(value=1)
        self.inside_var = tk.IntVar(value=1)
        self.cse_var = tk.IntVar(value=1)

        ttk.Label(settings, text="Customers:").grid(
            row=0, column=0, padx=5
        )

        ttk.Entry(
            settings,
            textvariable=self.customer_var,
            width=10
        ).grid(row=0, column=1)

        ttk.Label(settings, text="Seed:").grid(
            row=0, column=2, padx=5
        )

        ttk.Entry(
            settings,
            textvariable=self.seed_var,
            width=15
        ).grid(row=0, column=3)

        ttk.Label(settings, text="Drive-in Servers:").grid(
            row=1, column=0, padx=5, pady=8
        )

        ttk.Spinbox(
            settings,
            from_=1,
            to=20,
            textvariable=self.drive_var,
            width=8
        ).grid(row=1, column=1)

        ttk.Label(settings, text="Inside Servers:").grid(
            row=1, column=2, padx=5
        )

        ttk.Spinbox(
            settings,
            from_=1,
            to=20,
            textvariable=self.inside_var,
            width=8
        ).grid(row=1, column=3)

        ttk.Label(settings, text="CSE Servers:").grid(
            row=1, column=4, padx=5
        )

        ttk.Spinbox(
            settings,
            from_=1,
            to=20,
            textvariable=self.cse_var,
            width=8
        ).grid(row=1, column=5)

        ttk.Button(
            settings,
            text="Run Simulation",
            command=self._on_run
        ).grid(
            row=0,
            column=5,
            padx=15
        )

        # ---------------- Notebook ----------------

        self.notebook = ttk.Notebook(main)
        self.notebook.pack(
            fill="both",
            expand=True,
            pady=10
        )

        self.summary_tab = ttk.Frame(self.notebook)
        self.q8_tab = ttk.Frame(self.notebook)
        self.records_tab = ttk.Frame(self.notebook)
        self.visualization_tab = ttk.Frame(self.notebook)

        self.notebook.add(
            self.summary_tab,
            text="Summary"
        )

        self.notebook.add(
            self.q8_tab,
            text="Q8 Comparison"
        )

        self.notebook.add(
            self.records_tab,
            text="Records"
        )

        self.notebook.add(
            self.visualization_tab,
            text="Data Visualization"
        )

        self._build_summary_tab()
        self._build_q8_tab()
        self._build_records_tab()
        self._build_visualization_tab()

    # ==================================================
    # SUMMARY TAB
    # ==================================================

    def _build_summary_tab(self):

        self.summary_text = tk.Text(
            self.summary_tab,
            wrap="word",
            height=25,
            font=("Arial", 11)
        )

        self.summary_text.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

    # ==================================================
    # Q8 TAB
    # ==================================================

    def _build_q8_tab(self):

        self.q8_tree = ttk.Treeview(
            self.q8_tab,
            columns=("scenario", "servers", "avg_wait", "reduction"),
            show="headings"
        )

        headings = {
            "scenario": "Scenario",
            "servers": "Servers",
            "avg_wait": "Average Waiting Time",
            "reduction": "Reduction"
        }

        widths = {
            "scenario": 220,
            "servers": 220,
            "avg_wait": 220,
            "reduction": 220
        }

        for column, heading in headings.items():
            self.q8_tree.heading(column, text=heading)
            self.q8_tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        self.q8_tree.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        self.q8_note = ttk.Label(
            self.q8_tab,
            text="",
            font=("Arial", 11)
        )

        self.q8_note.pack(pady=10)

    # ==================================================
    # RECORDS TAB
    # ==================================================

    def _build_records_tab(self):

        records_columns = (
            "customer_id",
            "station",
            "type",
            "arrival",
            "start",
            "end",
            "wait",
            "service"
        )

        self.records_tree = ttk.Treeview(
            self.records_tab,
            columns=records_columns,
            show="headings"
        )

        for column in records_columns:

            self.records_tree.heading(
                column,
                text=column.replace("_", " ").title()
            )

            self.records_tree.column(
                column,
                width=110,
                anchor="center"
            )

        self.records_tree.pack(
            fill="both",
            expand=True
        )

        ttk.Button(
            self.records_tab,
            text="Export CSV",
            command=self._export_csv
        ).pack(pady=10)

    # ==================================================
    # VISUALIZATION TAB
    # ==================================================

    def _build_visualization_tab(self):

        container = ttk.Frame(self.visualization_tab)
        container.pack(fill="both", expand=True)

        self.figure = Figure(
            figsize=(13, 8),
            dpi=100
        )

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=container
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        ttk.Button(
            container,
            text="Refresh Charts",
            command=self._show_visualizations
        ).pack(pady=5)

    def _show_visualizations(self):

        if self.result is None:
            return

        records = self.result.records

        if records is None or records.empty:
            return

        self.figure.clear()

        axes = self.figure.subplots(2, 3)

        # ------------------------------------------
        # 1. Average Waiting Time
        # ------------------------------------------

        ax = axes[0, 0]

        stations = list(
            self.result.avg_wait_by_station.keys()
        )

        waiting_times = list(
            self.result.avg_wait_by_station.values()
        )

        ax.bar(stations, waiting_times)

        ax.axhline(
            self.result.avg_wait_all,
            linestyle="--",
            label=f"Overall: {self.result.avg_wait_all:.3f}"
        )

        ax.set_title("Average Waiting Time")
        ax.set_ylabel("Time")
        ax.legend(fontsize=8)

        # ------------------------------------------
        # 2. Service Time Comparison
        # ------------------------------------------

        ax = axes[0, 1]

        service_stations = ["Drive_in", "Inside", "CSE"]

        theoretical_service = [
            theoretical_service_mean(CustomerType.CASH),
            theoretical_service_mean(CustomerType.CASH),
            theoretical_service_mean(CustomerType.ACCOUNT)
        ]

        experimental_service = [
            records.loc[
                records["station"] == station,
                "service"
            ].mean()
            for station in service_stations
        ]

        x = list(range(len(service_stations)))
        width = 0.35

        ax.bar(
            [i - width / 2 for i in x],
            theoretical_service,
            width,
            label="Theoretical"
        )

        ax.bar(
            [i + width / 2 for i in x],
            experimental_service,
            width,
            label="Experimental"
        )

        ax.set_xticks(x)
        ax.set_xticklabels(service_stations)
        ax.set_title("Service Time Comparison")
        ax.set_ylabel("Time")
        ax.legend(fontsize=8)

        # ------------------------------------------
        # 3. Inter-arrival Time
        # ------------------------------------------

        ax = axes[0, 2]

        theoretical_interarrival = theoretical_interarrival_mean()

        experimental_interarrival = records[
            "interarrival"
        ].mean()

        ax.bar(
            ["Theoretical", "Experimental"],
            [
                theoretical_interarrival,
                experimental_interarrival
            ]
        )

        ax.set_title("Inter-arrival Time")
        ax.set_ylabel("Time")

        # ------------------------------------------
        # 4. Maximum Queue Length
        # ------------------------------------------

        ax = axes[1, 0]

        stations = list(
            self.result.max_queue.keys()
        )

        max_lengths = list(
            self.result.max_queue.values()
        )

        ax.bar(stations, max_lengths)

        ax.set_title("Maximum Queue Length")
        ax.set_ylabel("Customers")

        # ------------------------------------------
        # 5. Probability of Waiting
        # ------------------------------------------

        ax = axes[1, 1]

        stations = list(
            self.result.p_wait.keys()
        )

        probabilities = list(
            self.result.p_wait.values()
        )

        ax.bar(stations, probabilities)

        ax.set_ylim(0, 1)
        ax.set_title("Probability of Waiting")
        ax.set_ylabel("Probability")

        # ------------------------------------------
        # 6. Idle Time
        # ------------------------------------------

        ax = axes[1, 2]

        stations = list(
            self.result.idle_fraction.keys()
        )

        idle_fractions = list(
            self.result.idle_fraction.values()
        )

        ax.bar(stations, idle_fractions)

        ax.set_ylim(0, 1)
        ax.set_title("Average Server Idle Fraction")
        ax.set_ylabel("Fraction")

        # ------------------------------------------
        # Formatting
        # ------------------------------------------

        for ax in axes.flat:
            ax.tick_params(
                axis="x",
                rotation=15
            )

            ax.grid(
                axis="y",
                alpha=0.25
            )

        self.figure.tight_layout()
        self.canvas.draw()

    # ==================================================
    # CONFIGURATION
    # ==================================================

    def _create_config(self, drive, inside, cse):

        return SimulationConfig(
            customer_number=self.customer_var.get(),
            seed=self.seed_var.get(),
            drive_in_servers=drive,
            inside_servers=inside,
            cse_servers=cse
        )

    # ==================================================
    # RUN SIMULATION
    # ==================================================

    def _on_run(self):

        try:

            customers = self.customer_var.get()

            if customers <= 0:
                raise ValueError(
                    "Customers must be greater than zero."
                )

            staffing = (
                self.drive_var.get(),
                self.inside_var.get(),
                self.cse_var.get()
            )

            if any(count < 1 for count in staffing):
                raise ValueError(
                    "Each station must have at least one server."
                )

            if self.seed_var.get() < 0:
                raise ValueError("Seed cannot be negative.")

            config = self._create_config(*staffing)

            self.simulator = Simulator(config)

            self.result = self.simulator.run()

            self._show_summary()
            self._show_records()
            self._show_visualizations()

            self._run_q8()

        except Exception as error:

            messagebox.showerror(
                "Simulation Error",
                str(error)
            )

    # ==================================================
    # Q8 EXPERIMENT
    # ==================================================

    def _run_q8(self):

        base = (
            self.drive_var.get(),
            self.inside_var.get(),
            self.cse_var.get()
        )

        scenarios = [
            ("Baseline", base),

            (
                "Add Drive-in Server",
                (base[0] + 1, base[1], base[2])
            ),

            (
                "Add Inside Server",
                (base[0], base[1] + 1, base[2])
            ),

            (
                "Add CSE Server",
                (base[0], base[1], base[2] + 1)
            )
        ]

        self.q8_results = []

        for name, staffing in scenarios:

            if staffing == base:
                result = self.result

            else:
                config = self._create_config(*staffing)
                result = Simulator(config).run()

            self.q8_results.append(
                (name, staffing, result)
            )

        self._show_q8_comparison()

    def _show_q8_comparison(self):

        for item in self.q8_tree.get_children():
            self.q8_tree.delete(item)

        baseline_wait = self.result.avg_wait_all

        best_name = None
        best_reduction = float("-inf")

        for name, staffing, result in self.q8_results:

            avg_wait = result.avg_wait_all
            reduction = baseline_wait - avg_wait

            self.q8_tree.insert(
                "",
                tk.END,
                values=(
                    name,
                    str(staffing),
                    f"{avg_wait:.4f}",
                    f"{reduction:.4f}"
                )
            )

            if name != "Baseline" and reduction > best_reduction:
                best_reduction = reduction
                best_name = name

        if best_name is not None and best_reduction > 0:

            self.q8_note.config(
                text=(
                    f"Best option: {best_name} | "
                    f"Waiting time reduction: {best_reduction:.4f}"
                )
            )

        else:

            self.q8_note.config(
                text=(
                    "No additional employee improved "
                    "the average waiting time."
                )
            )

    # ==================================================
    # SUMMARY DISPLAY
    # ==================================================

    def _show_summary(self):

        self.summary_text.delete("1.0", tk.END)

        self.summary_text.insert(
            tk.END,
            f"Customers: {self.customer_var.get()}\n"
            f"Drive-in Servers: {self.drive_var.get()}\n"
            f"Inside Servers: {self.inside_var.get()}\n"
            f"CSE Servers: {self.cse_var.get()}\n\n"
        )

        # Q1
        self.summary_text.insert(
            tk.END,
            "1. Average Service Time by Customer Type:\n"
        )

        for customer_type, avg_service in (
            self.result.avg_service_by_type.items()
        ):

            self.summary_text.insert(
                tk.END,
                f"   {customer_type}: {avg_service:.3f}\n"
            )

        # Q2
        self.summary_text.insert(
            tk.END,
            "\n2. Average Waiting Time:\n"
        )

        for station, avg_wait in (
            self.result.avg_wait_by_station.items()
        ):

            self.summary_text.insert(
                tk.END,
                f"   {station}: {avg_wait:.3f}\n"
            )

        self.summary_text.insert(
            tk.END,
            f"   All Customers: {self.result.avg_wait_all:.3f}\n"
        )

        # Q3
        self.summary_text.insert(
            tk.END,
            "\n3. Maximum Queue Length:\n"
        )

        for station, max_queue in self.result.max_queue.items():

            self.summary_text.insert(
                tk.END,
                f"   {station}: {max_queue}\n"
            )

        # Q4
        self.summary_text.insert(
            tk.END,
            "\n4. Probability of Waiting:\n"
        )

        for station, probability in self.result.p_wait.items():

            self.summary_text.insert(
                tk.END,
                f"   {station}: {probability:.3f}\n"
            )

        # Q5
        self.summary_text.insert(
            tk.END,
            "\n5. Average Server Idle Fraction:\n"
        )

        for station, idle in self.result.idle_fraction.items():

            self.summary_text.insert(
                tk.END,
                f"   {station}: {idle:.3f} ({idle * 100:.2f}%)\n"
            )

        # Q6
        self.summary_text.insert(
            tk.END,
            "\n6. Theoretical vs Experimental Service Time:\n"
        )

        station_types = {
            "Drive_in": CustomerType.CASH,
            "Inside": CustomerType.CASH,
            "CSE": CustomerType.ACCOUNT
        }

        records = self.result.records

        for station, customer_type in station_types.items():

            theoretical = theoretical_service_mean(customer_type)

            experimental = records.loc[
                records["station"] == station,
                "service"
            ].mean()

            self.summary_text.insert(
                tk.END,
                f"   {station}: Theoretical={theoretical:.3f}, "
                f"Experimental={experimental:.3f}\n"
            )

        # Q7
        self.summary_text.insert(
            tk.END,
            "\n7. Theoretical vs Experimental Inter-arrival Time:\n"
        )

        theoretical_interarrival = theoretical_interarrival_mean()

        experimental_interarrival = records[
            "interarrival"
        ].mean()

        self.summary_text.insert(
            tk.END,
            f"   Theoretical: {theoretical_interarrival:.3f}\n"
            f"   Experimental: {experimental_interarrival:.3f}\n"
        )

    # ==================================================
    # RECORDS DISPLAY
    # ==================================================

    def _show_records(self):

        for item in self.records_tree.get_children():
            self.records_tree.delete(item)

        if self.result.records is None:
            return

        for _, row in self.result.records.iterrows():

            values = (
                row["customer_id"],
                row["station"],
                row["type"],
                row["arrival"],
                row["start"],
                row["end"],
                row["wait"],
                row["service"]
            )

            self.records_tree.insert(
                "",
                tk.END,
                values=values
            )

    # ==================================================
    # CSV EXPORT
    # ==================================================

    def _export_csv(self):

        if self.result is None:

            messagebox.showwarning(
                "Warning",
                "Run the simulation first."
            )

            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )

        if path:

            self.result.records.to_csv(
                path,
                index=False
            )

            messagebox.showinfo(
                "Export",
                "Records exported successfully."
            )


# ======================================================
# APPLICATION ENTRY POINT
# ======================================================

if __name__ == "__main__":

    root = tk.Tk()

    app = BankSimulationGUI(root)

    root.mainloop()
