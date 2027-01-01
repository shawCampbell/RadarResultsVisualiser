import json
from pathlib import Path

from PlotTab import PlotTab

from scipy.signal import spectrogram
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]

with open(PROJECT_ROOT /"config.json", "r", encoding="utf-8") as file:
    config = json.load(file)

class SpectrogramPlot(PlotTab):
    # def __init__(self, results, parent=None):
    #     super().__init__(parent)

    def plot(self, ax, iq_segment, start_idx):
        nperseg = min(4096, len(iq_segment))

        if nperseg < 2:
            return

        noverlap = int(nperseg * 0.9)

        frequencies, times, power = spectrogram(
            iq_segment,
            fs=config["fs"],
            nperseg=nperseg,
            noverlap=noverlap,
            return_onesided=False,
            mode="psd",
        )

        # Centre zero frequency
        frequencies = np.fft.fftshift(frequencies)
        power = np.fft.fftshift(power, axes=0)

        # Convert time to absolute milliseconds
        times_ms = (times + start_idx / config["fs"]) * 1000

        # Convert power to dB
        power_db = 10 * np.log10(power + 1e-12)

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

        # ax.set_ylim(2, 5)