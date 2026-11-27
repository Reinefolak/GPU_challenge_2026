import pandas as pd
import numpy as np
from typing import Tuple, List
from sklearn.preprocessing import StandardScaler

class FeatureProcessor:
    """
    Normalizes tabular node features for anomaly detection models.
    """
    FEATURE_COLS = [
        "in_degree",
        "out_degree",
        "total_degree",
        "unique_neighbors",
        "total_in_amount",
        "total_out_amount",
        "total_volume",
        "net_flow",
        "drain_ratio",
        "avg_in_amount",
        "avg_out_amount",
        "pagerank",
        "avg_interval_sec",
        "min_interval_sec"
    ]

    def __init__(self):
        self.scaler = StandardScaler()
        self.is_fitted = False

    def fit_transform(self, df_features: pd.DataFrame) -> Tuple[np.ndarray, List[str]]:
        features_matrix = df_features[self.FEATURE_COLS].fillna(0.0).values
        # Log-transform heavy-tailed monetary and interval variables
        log_cols = [4, 5, 6, 9, 10, 12, 13]
        for col in log_cols:
            features_matrix[:, col] = np.log1p(np.maximum(features_matrix[:, col], 0.0))

        scaled = self.scaler.fit_transform(features_matrix)
        self.is_fitted = True
        return scaled, self.FEATURE_COLS

    def transform(self, df_features: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise ValueError("FeatureProcessor must be fitted before transforming.")
        features_matrix = df_features[self.FEATURE_COLS].fillna(0.0).values
        log_cols = [4, 5, 6, 9, 10, 12, 13]
        for col in log_cols:
            features_matrix[:, col] = np.log1p(np.maximum(features_matrix[:, col], 0.0))
        return self.scaler.transform(features_matrix)
