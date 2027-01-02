from detection.PhaseTimeOperator import PhaseTimeOperator
from radar_results.PhaseTimeResults import PhaseTimeResults

from .PlotTab import PlotTab


class PhaseTimePlot(PlotTab):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.results = PhaseTimeResults()
        self.operator = PhaseTimeOperator()  # regions, dots, labels

    def plot(self, ax, state, operation=None):
        time, phase_degrees = self.results.get_results(state)

        if operation:
            results = self.operator.apply_operator(
                operator=operation["operator"],
                args={"time": time, "phase_degrees": phase_degrees,
                      "iq": state["iq_segment"], "fs": state["fs"],
                      **operation.get("args", {})})
        else:
            results = {"time": time, "phase_degrees": phase_degrees,
                       "points": [], "point_labels": [],
                       "intervals": [], "interval_labels": []}

        x, y = results["time"], results["phase_degrees"]
        ax.plot(x, y, linewidth=0.8)

        if len(results["points"]):
            # one scatter call, on the plotted (possibly filtered) values
            ax.scatter(results["points"], [y[abs(x - p).argmin()] for p in results["points"]],
                       color="red", zorder=3)

        for (start, end), label in zip(results["intervals"], results["interval_labels"]):
            ax.axvspan(start, end, alpha=0.2, label=label)

        ax.set_title("Phase vs Time")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel(results.get("ylabel", "Phase (degrees)"))
        ax.grid(True)

        if results["intervals"]:
            ax.legend()
