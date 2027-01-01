import json
from pathlib import Path

from PlotTab import PlotTab

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]

with open(PROJECT_ROOT /"config.json", "r", encoding="utf-8") as file:
    config = json.load(file)

class PhaseTimePlot(PlotTab):
    # def __init__(self, results, parent=None):
    #     super().__init__(parent)

    def plot(self, ax, iq_segment, start_idx):
        phase = np.angle(iq_segment)

        # if self.unwrap_checkbox.isChecked():
        phase = np.unwrap(phase)

        time = (
            np.arange(len(phase)) + start_idx
        ) / config["fs"] * 1000

        ax.plot(time, np.degrees(phase), linewidth=0.8)

        ax.set_title("Phase vs Time")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Phase (degrees)")
        ax.grid(True)