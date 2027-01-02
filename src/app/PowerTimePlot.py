from .PlotTab import PlotTab
from detection.PowerTimeOperator import PowerTimeOperator
from radar_results.PowerTimeResults import PowerTimeResults


class PowerTimePlot(PlotTab):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.results = PowerTimeResults()
        self.operator = PowerTimeOperator()

    def plot(self, ax, state: dict, operation: dict = None):
        time, power_db = self.results.get_results(state)
        results = {"time": time, "power_db": power_db,
                   "intervals": [], "interval_labels": []}

        if operation:
            results = self.operator.apply_operator(
                operation["operator"],
                {"time": time, "power_db": power_db, **operation.get("args", {})})

        ax.plot(results["time"], results["power_db"], linewidth=0.8)
        for (start, end), label in zip(results["intervals"], results["interval_labels"]):
            ax.axvspan(start, end, alpha=0.2, label=label)

        ax.set_title("Power vs Time")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Power (dB)")
        ax.grid(True)
        if results["intervals"]:
            ax.legend()
