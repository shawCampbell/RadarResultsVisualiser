import numpy as np


class PhaseTimeResults:

    def get_results(self, state):
        
        phase = np.angle(state["iq_segment"])
        
        # if self.unwrap_checkbox.isChecked():
        phase = np.unwrap(phase)

        time = (
            np.arange(len(phase)) + state["start_idx"]
        ) / state["fs"] * 1000

        return time, np.degrees(phase)