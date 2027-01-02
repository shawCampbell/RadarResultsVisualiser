from detection.PhaseTimeOperator import PhaseTimeOperator

from .PlotTab import PlotTab
import numpy as np
from radar_results.PhaseTimeResults import PhaseTimeResults

class PhaseTimePlot(PlotTab):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.results = PhaseTimeResults()
        self.operator = PhaseTimeOperator() # regions, dots, labels

    def plot(self, ax, state, operation=None):
        time, phase_degrees = self.results.get_results(state)

        if operation:
            results = self.operator.apply_operator(
                operator=operation["operator"],
                args={
                    "time": time,
                    "phase_degrees": phase_degrees,
                    **operation.get("args", {})
                }
            )
        else:
            results = {
                "time": time,
                "phase_degrees": phase_degrees,
                "points": [],
                "point_labels": [],
                "intervals": [],
                "interval_labels": []
            }

        ax.plot(results["time"], results["phase_degrees"], linewidth=0.8)

        for point, label in zip(results["points"], results["point_labels"]):
            idx = np.argmin(np.abs(time - point))
            ax.scatter(point, phase_degrees[idx], label=label, color="red", zorder=3)

        for (start, end), label in zip(results["intervals"], results["interval_labels"]):
            ax.axvspan(start, end, alpha=0.2, label=label)

        ax.set_title("Phase vs Time")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Phase (degrees)")
        ax.grid(True)

        if operation:
            ax.legend()

    