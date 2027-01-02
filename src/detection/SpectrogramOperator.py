import numpy as np


class SpectrogramOperator:

    def apply_operator(self, operator: str, args: dict):
        return getattr(self, operator)(**args)

    def peak_trace(self, times_ms, power_db, frequencies, threshold_db=25, min_freq=500):
        """Strongest frequency in each time slice, if it stands out from the noise."""
        keep = np.abs(frequencies) >= min_freq      # ignore DC and slow clutter
        f, power = frequencies[keep], power_db[keep]
        best = power.argmax(axis=0)
        strong = power.max(axis=0) > np.median(power) + threshold_db
        return {"trace_times": times_ms[strong], "trace_frequencies": f[best[strong]]}
