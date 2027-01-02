import numpy as np
from scipy.signal import find_peaks
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import median_filter
from scipy.signal import butter, sosfiltfilt


class PhaseTimeOperator:

    def apply_operator(self, operator: str, args: dict):
        method = getattr(self, operator)
        return method(**args)      

    def detect_extrema(self, **kwargs):

        time = np.asarray(kwargs["time"])
        phase = np.asarray(kwargs["phase_degrees"])

        # Limit processing to 5,000 samples
        step = max(1, len(time) // 5000)
        t = time[::step]
        p = phase[::step]

        # Detect local maxima and minima
        peaks = np.where((p[1:-1] > p[:-2]) & (p[1:-1] > p[2:]))[0] + 1
        troughs = np.where((p[1:-1] < p[:-2]) & (p[1:-1] < p[2:]))[0] + 1

        indices = np.sort(np.concatenate([peaks, troughs]))

        return {
            "time": time,
            "phase_degrees": phase,
            "points": t[indices],
            "point_labels": [
                "Peak" if i in peaks else "Trough"
                for i in indices
            ],
            "intervals": [],
            "interval_labels": []
        }

    def low_pass_filter(self, **kwargs):

        time = np.asarray(kwargs["time"])
        phase = np.asarray(kwargs["phase_degrees"])

        fs = kwargs["fs"]  # 50 kHz
        cutoff = kwargs.get("cutoff", 100)  # Hz

        sos = butter(
            N=4,
            Wn=cutoff,
            btype="lowpass",
            fs=fs,
            output="sos"
        )

        filtered = sosfiltfilt(sos, phase)

        return {
            "time": time,
            "phase_degrees": filtered,
            "points": [],
            "point_labels": [],
            "intervals": [],
            "interval_labels": []
        }

    def band_pass(self, time, iq, fs, low, high, **_):
        """Filter the IQ data (not the phase), then recompute the phase."""
        sos = butter(4, [low, high], btype="bandpass", fs=fs, output="sos")
        filtered = sosfiltfilt(sos, iq)
        return {"time": time,
                "phase_degrees": np.degrees(np.unwrap(np.angle(filtered))),
                "points": [], "point_labels": [],
                "intervals": [], "interval_labels": []}


    def instantaneous_frequency(self, time, iq, fs, low, high, **_):
        """Frequency from the phase step between neighbouring samples."""
        sos = butter(4, [low, high], btype="bandpass", fs=fs, output="sos")
        x = sosfiltfilt(sos, iq)
        freq = np.angle(x[1:] * np.conj(x[:-1])) * fs / (2 * np.pi)
        freq = median_filter(freq, size=101)          # about 2 ms at 50 kHz
        return {"time": time[1:], "phase_degrees": freq,
                "ylabel": "Frequency (Hz)",
                "points": [], "point_labels": [],
                "intervals": [], "interval_labels": []}