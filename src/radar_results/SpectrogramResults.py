import numpy as np
from scipy.signal import spectrogram

class SpectrogramResults:

    def get_results(self, state):
        nperseg = min(state["nperseg"], len(state["iq_segment"]))

        if state["nperseg"] < 2:
            return

        noverlap = state["noverlap"]

        frequencies, times, power = spectrogram(
            state["iq_segment"],
            fs=state["fs"],
            nperseg=nperseg,
            noverlap=noverlap,
            return_onesided=False,
            mode="psd",
        )

        # Centre zero frequency
        frequencies = np.fft.fftshift(frequencies)
        power = np.fft.fftshift(power, axes=0)

        # Convert time to absolute milliseconds
        times_ms = (times + state["start_idx"] / state["fs"]) * 1000

        # Convert power to dB
        power_db = 10 * np.log10(power + 1e-12)

        return times_ms, power_db, frequencies