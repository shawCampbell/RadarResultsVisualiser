import numpy as np


class PowerTimeOperator:

    def apply_operator(self, operator: str, args: dict):
        return getattr(self, operator)(**args)

    def detect_event(self, time, power_db, threshold_db=6):
        """Shade stretches that are threshold_db above the median power."""
        above = power_db > np.median(power_db) + threshold_db
        edges = np.diff(np.concatenate(([0], above.astype(int), [0])))
        starts = np.flatnonzero(edges == 1)
        ends = np.flatnonzero(edges == -1) - 1

        half = (time[1] - time[0]) / 2 if len(time) > 1 else 0
        intervals = [(time[s] - half, time[e] + half) for s, e in zip(starts, ends)]
        labels = [f"{a:.0f}-{b:.0f} ms" for a, b in intervals]

        return {"time": time, "power_db": power_db,
                "intervals": intervals, "interval_labels": labels}
