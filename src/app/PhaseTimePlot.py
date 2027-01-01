from .PlotTab import PlotTab

from radar_results.PhaseTimeResults import PhaseTimeResults

class PhaseTimePlot(PlotTab):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.results = PhaseTimeResults()

    def plot(self, ax, state):
        time, phase_degress = self.results.get_results(state)

        ax.plot(time, phase_degress, linewidth=0.8)

        ax.set_title("Phase vs Time")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Phase (degrees)")
        ax.grid(True)