from radar_results.FFTResults import FFTResults

from .PlotTab import PlotTab


class FFTPlot(PlotTab):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.results = FFTResults()

    def plot(self, ax, state, operation=None):
        frequencies, magnitude_db, (start, end) = self.results.get_results(state)
        peak = magnitude_db.argmax()
        speed = frequencies[peak] * 3e8 / (2 * 24e9)

        ax.plot(frequencies / 1000, magnitude_db, linewidth=0.8)
        ax.plot(frequencies[peak] / 1000, magnitude_db[peak], "ro",
                label=f"{frequencies[peak]:.0f} Hz = {speed:.1f} m/s")

        ax.set_title(f"FFT, {start:.1f} to {end:.1f} ms")
        ax.set_xlabel("Frequency (kHz)")
        ax.set_ylabel("Magnitude (dB)")
        ax.grid(True)
        ax.legend()
