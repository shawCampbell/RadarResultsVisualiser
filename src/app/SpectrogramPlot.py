from .PlotTab import PlotTab
from radar_results.SpectrogramResults import SpectrogramResults

from detection.SpectrogramOperator import SpectrogramOperator
from radar_results.SpectrogramResults import SpectrogramResults

from .PlotTab import PlotTab

SPEED_PER_KHZ = 3e8 / (2 * 24e9) * 1000     # m/s per kHz at 24 GHz


class SpectrogramPlot(PlotTab):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.results = SpectrogramResults()
        self.operator = SpectrogramOperator()

    def plot(self, ax, state, operation=None):
        times_ms, power_db, frequencies = self.results.get_results(state)

        mesh = ax.pcolormesh(times_ms, frequencies / 1000, power_db, shading="auto")

        if operation:
            trace = self.operator.apply_operator(
                operator=operation["operator"],
                args={"times_ms": times_ms, "power_db": power_db,
                      "frequencies": frequencies, **operation.get("args", {})})
            ax.plot(trace["trace_times"], trace["trace_frequencies"] / 1000,
                    "r.", markersize=3, label="Peak trace")
            ax.legend()

        ax.set_title("IQ Spectrogram")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Frequency (kHz)")

        show_speed = state.get("show_speed", False)
        if show_speed:
            speed_axis = ax.secondary_yaxis(
                "right", functions=(lambda khz: khz * SPEED_PER_KHZ,
                                    lambda speed: speed / SPEED_PER_KHZ))
            speed_axis.set_ylabel("Speed (m/s)")

        ax._colorbar = ax.figure.colorbar(
            mesh, ax=ax, label="Power (dB)", pad=0.12 if show_speed else 0.05)



        