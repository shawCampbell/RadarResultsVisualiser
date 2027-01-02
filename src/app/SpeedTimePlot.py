from detection.SpeedTimeOperator import SpeedTimeOperator
from radar_results.SpeedTimeResults import SpeedTimeResults

from .PlotTab import PlotTab


class SpeedTimePlot(PlotTab):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.results = SpeedTimeResults()
        self.operator = SpeedTimeOperator()

    def plot(self, ax, state, operation=None):
        time, speed = self.results.get_results(state)
        ax.plot(time, speed, ".", markersize=4)

        if operation:
            fit = self.operator.apply_operator(
                operation["operator"],
                {"time": time, "speed": speed, **operation.get("args", {})})
            if fit:
                ax.plot(fit["time"], fit["speed"], "r", label=fit["label"])
                ax.legend()

        ax.set_title("Speed vs Time")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Radial speed (m/s)")
        ax.grid(True)
