import numpy as np
from sklearn.ensemble import RandomForestRegressor

FEATURES = ["water_level_pct", "seepage_lps", "vibration_mm_s", "tilt_deg", "rainfall_mm_h", "inflow_pct"]
WATCH, DANGER = 0.35, 0.65


def _score(X):
    c = lambda v: np.clip(v, 0, 1.5)
    return (0.30*c((X[:, 0]-60)/40) + 0.22*c(X[:, 1]/50) + 0.15*c(X[:, 2]/10)
            + 0.15*c(X[:, 3]/1.5) + 0.10*c(X[:, 4]/80) + 0.08*c((X[:, 5]-50)/50))


class RiskModel:
    """Trained on synthetic data. Replace with real sensor history + failure records."""

    def __init__(self, n=6000, seed=7):
        rng = np.random.default_rng(seed)
        X = np.column_stack([rng.uniform(40, 100, n), rng.uniform(0, 60, n), rng.uniform(0, 12, n),
                             rng.uniform(0, 2, n), rng.uniform(0, 100, n), rng.uniform(30, 100, n)])
        y = np.clip(_score(X) + rng.normal(0, 0.04, n), 0, 1)
        self.reg = RandomForestRegressor(n_estimators=120, max_depth=10, random_state=seed).fit(X, y)

    def predict(self, reading):
        x = np.array([[reading[f] for f in FEATURES]])
        risk = float(np.clip(self.reg.predict(x)[0], 0, 1))
        level = "danger" if risk >= DANGER else "watch" if risk >= WATCH else "safe"
        return {"risk": round(risk, 3), "level": level}
