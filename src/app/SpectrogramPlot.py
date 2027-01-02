from .PlotTab import PlotTab
from radar_results.SpectrogramResults import SpectrogramResults

class SpectrogramPlot(PlotTab):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.results = SpectrogramResults()

    def plot(self, ax, state, operation=None):
        times_ms, power_db, frequencies = self.results.get_results(state)

        mesh = ax.pcolormesh(
            times_ms,
            frequencies / 1000,
            power_db,
            shading="auto",
        )

        ax.set_title("IQ Spectrogram")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Frequency (kHz)")

        
        ax._colorbar = ax.figure.colorbar(
            mesh,
            ax=ax,
            label="Power (dB)",
        )

        