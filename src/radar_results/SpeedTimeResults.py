from detection.SpectrogramOperator import SpectrogramOperator
from radar_results.SpectrogramResults import SpectrogramResults

SPEED_PER_HZ = 3e8 / (2 * 24e9)


class SpeedTimeResults:

    def get_results(self, state):
        nperseg = state["speed_nperseg"]
        noverlap = state["speed_noverlap"]
        settings = {**state, "nperseg": nperseg, "noverlap": noverlap}

        times_ms, power_db, frequencies = SpectrogramResults().get_results(settings)
        trace = SpectrogramOperator().peak_trace(times_ms, power_db, frequencies)
        return trace["trace_times"], trace["trace_frequencies"] * SPEED_PER_HZ
