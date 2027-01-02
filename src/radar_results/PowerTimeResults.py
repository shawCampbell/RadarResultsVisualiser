import numpy as np


class PowerTimeResults:

    def get_results(self, state):
        iq = state["iq_segment"]
        fs = state["fs"]
        iq = iq - iq.mean()                       # remove DC offset

        n = max(1, int(fs * 0.005))               # 5 ms blocks
        blocks = iq[:len(iq) // n * n].reshape(-1, n)
        power_db = 10 * np.log10(np.mean(np.abs(blocks) ** 2, axis=1) + 1e-12)

        centres = state["start_idx"] + np.arange(len(blocks)) * n + n / 2
        return centres / fs * 1000, power_db
