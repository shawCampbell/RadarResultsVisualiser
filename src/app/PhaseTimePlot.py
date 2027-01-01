import json
from pathlib import Path

from PlotTab import PlotTab

import numpy as np

class PhaseTimePlot(PlotTab):
    # def __init__(self, results, parent=None):
    #     super().__init__(parent)

    def plot(self, ax, state):
        phase = np.angle(state["iq_segment"])

        # if self.unwrap_checkbox.isChecked():
        phase = np.unwrap(phase)

        time = (
            np.arange(len(phase)) + state["start_idx"]
        ) / state["fs"] * 1000


        ax.plot(time, np.degrees(phase), linewidth=0.8)

        ax.set_title("Phase vs Time")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Phase (degrees)")
        ax.grid(True)