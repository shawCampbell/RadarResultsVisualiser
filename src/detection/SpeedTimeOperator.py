import numpy as np


class SpeedTimeOperator:

    def apply_operator(self, operator: str, args: dict):
        return getattr(self, operator)(**args)

    def fit_curve(self, time, speed, degree=3, max_error=2.0):
        """Polynomial fit, refitted once without points over max_error m/s off."""
        if len(time) <= degree:
            return None                              # not enough points

        fit = np.polynomial.Polynomial.fit(time, speed, degree)
        good = np.abs(speed - fit(time)) < max_error
        if good.sum() > degree:
            fit = np.polynomial.Polynomial.fit(time[good], speed[good], degree)
            time = time[good]

        t = np.linspace(time[0], time[-1], 200)
        v = fit(t)
        return {"time": t, "speed": v,
                "label": f"start {v[0]:.1f}, max {v.max():.1f}, end {v[-1]:.1f} m/s"}
