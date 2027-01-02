import numpy as np


class FFTResults:

    def get_results(self, state):
        iq, fs = state["iq_segment"], state["fs"]
        size = min(state.get("fft_size", 2048), len(iq))

        # window centred on the chosen time, kept inside the selected data
        centre = int(state.get("fft_time_ms", 0) * fs / 1000) - state["start_idx"]
        start = int(np.clip(centre - size // 2, 0, len(iq) - size))
        x = iq[start:start + size]

        spectrum = np.fft.fftshift(np.fft.fft((x - x.mean()) * np.hanning(size)))
        frequencies = np.fft.fftshift(np.fft.fftfreq(size, 1 / fs))
        window_ms = (state["start_idx"] + np.array([start, start + size])) / fs * 1000
        return frequencies, 20 * np.log10(np.abs(spectrum) + 1e-12), window_ms
