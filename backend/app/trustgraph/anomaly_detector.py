import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from typing import Dict, Any, List

class AnomalyDetector:
    """
    Baseline Anomaly Detection using Isolation Forest and
    topological rule scoring.
    """
    def __init__(self, contamination: float = 0.15, random_state: int = 42):
        self.contamination = contamination
        self.random_state = random_state
        self.model = IsolationForest(
            contamination=contamination,
            random_state=random_state,
            n_estimators=150
        )
        self.is_fitted = False

    def fit_predict(self, X: np.ndarray, account_ids: List[str]) -> pd.DataFrame:
        """
        Fits Isolation Forest on standardized feature matrix.
        Calculates normalized anomaly scores between 0 and 100.
        """
        self.model.fit(X)
        self.is_fitted = True

        # raw score: lower means more anomalous (negative for anomalies)
        raw_scores = self.model.decision_function(X)
        preds = self.model.predict(X)  # -1 for anomaly, 1 for normal

        # Normalize score into [0, 100] where 100 is most anomalous
        # decision_function typically ranges between -0.3 and +0.3
        min_s = float(np.min(raw_scores))
        max_s = float(np.max(raw_scores))
        if max_s > min_s:
            norm_scores = 100.0 * (1.0 - (raw_scores - min_s) / (max_s - min_s))
        else:
            norm_scores = np.zeros_like(raw_scores)

        results = []
        for i, acc in enumerate(account_ids):
            is_anomaly = bool(preds[i] == -1)
            score = float(round(norm_scores[i], 2))
            results.append({
                "account_id": acc,
                "iforest_score": score,
                "iforest_anomaly": is_anomaly,
                "raw_decision_score": float(raw_scores[i])
            })

        return pd.DataFrame(results)
