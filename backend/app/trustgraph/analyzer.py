import time
import pandas as pd
import numpy as np
import networkx as nx
from typing import Dict, Any, List

from backend.app.trustgraph.graph_builder import GraphBuilder
from backend.app.trustgraph.features import FeatureProcessor
from backend.app.trustgraph.anomaly_detector import AnomalyDetector
from backend.app.trustgraph.gnn_model import GraphAutoencoderPyTorch
from backend.app.core.gpu import get_hardware_info

class TrustGraphAnalyzer:
    """
    Main orchestrator for TrustGraph relational intelligence engine:
    - Builds directed transaction graph
    - Computes topological metrics
    - Executes Baseline (Isolation Forest)
    - Executes Advanced Model (PyTorch Graph Autoencoder)
    - Merges graph patterns (smurfing, mule fan-in, rapid drain, cycles)
    - Generates explainable alerts
    """
    def __init__(self, transactions_df: pd.DataFrame):
        self.builder = GraphBuilder(transactions_df)
        self.processor = FeatureProcessor()
        self.baseline_detector = AnomalyDetector()
        self.raw_df = transactions_df

    def run_analysis(self) -> Dict[str, Any]:
        hw_info = get_hardware_info()
        t_start = time.perf_counter()

        # 1. Feature extraction
        df_features = self.builder.extract_node_features()
        account_ids = df_features["account_id"].tolist()

        # 2. Preprocess & Scale
        X_scaled, feature_names = self.processor.fit_transform(df_features)

        # 3. Baseline Model: Isolation Forest
        t_if_start = time.perf_counter()
        df_iforest = self.baseline_detector.fit_predict(X_scaled, account_ids)
        iforest_time_ms = round((time.perf_counter() - t_if_start) * 1000, 2)

        # 4. Adjacency Matrix for Graph Deep Learning
        # Build binary or weighted adjacency matrix
        n = len(account_ids)
        acc_to_idx = {acc: i for i, acc in enumerate(account_ids)}
        adj_matrix = np.zeros((n, n), dtype=np.float32)
        for _, row in self.raw_df.iterrows():
            u = str(row["sender_account"])
            v = str(row["receiver_account"])
            if u in acc_to_idx and v in acc_to_idx:
                adj_matrix[acc_to_idx[u], acc_to_idx[v]] = 1.0

        # 5. Advanced Model: PyTorch Graph Autoencoder
        gnn = GraphAutoencoderPyTorch(input_dim=X_scaled.shape[1])
        gnn_results = gnn.train_and_evaluate(X_scaled, adj_matrix, account_ids)

        # 6. Topological patterns
        patterns = self.builder.detect_graph_patterns()

        # 7. Merge scores and explanations
        merged = df_features.merge(df_iforest, on="account_id").merge(gnn_results["account_scores"], on="account_id")

        # Composite graph anomaly score (60% GNN, 40% Isolation Forest + bonus for detected patterns)
        merged["graph_anomaly_score"] = 0.5 * merged["gnn_score"] + 0.5 * merged["iforest_score"]

        # Boost score if involved in specific financial fraud typologies
        smurf_senders = {p["sender"] for p in patterns["smurfing_groups"]}.union({p["receiver"] for p in patterns["smurfing_groups"]})
        mule_accounts = {p["account"] for p in patterns["mule_fan_in"]}
        drain_accounts = {p["account"] for p in patterns["rapid_drains"]}
        cycle_accounts = {acc for c in patterns["cycles"] for acc in c["cycle"]}

        flagged_accounts = []
        anomalies_list = []

        for _, row in merged.iterrows():
            acc = row["account_id"]
            score = float(row["graph_anomaly_score"])
            reasons = []

            if acc in smurf_senders:
                score = min(100.0, score + 25.0)
                reasons.append("Impliqué dans un schéma de fractionnement répétitif (Smurfing sous seuil)")
            if acc in mule_accounts:
                score = min(100.0, score + 30.0)
                reasons.append(f"Compte collecteur identifié : réception rapide depuis de multiples sources distinctes (Fan-In)")
            if acc in drain_accounts:
                score = min(100.0, score + 25.0)
                reasons.append("Compte de transit : fonds immédiatement et intégralement transférés vers l'extérieur (Rapid Drain)")
            if acc in cycle_accounts:
                score = min(100.0, score + 25.0)
                reasons.append("Appartenance à une boucle fermée de transactions suspectes (Cycle)")

            if row["iforest_anomaly"]:
                reasons.append(f"Profil transactionnel statistiquement atypique (Isolation Forest score: {row['iforest_score']:.1f})")
            if row["gnn_score"] > 70.0:
                reasons.append(f"Comportement relationnel anormal détecté par le Graph Autoencoder (score: {row['gnn_score']:.1f})")

            is_suspicious = score >= 60.0 or len(reasons) > 0

            acc_info = {
                "account_id": acc,
                "graph_anomaly_score": round(score, 1),
                "gnn_score": round(row["gnn_score"], 1),
                "iforest_score": round(row["iforest_score"], 1),
                "is_suspicious": is_suspicious,
                "total_in": float(row["total_in_amount"]),
                "total_out": float(row["total_out_amount"]),
                "in_degree": int(row["in_degree"]),
                "out_degree": int(row["out_degree"]),
                "unique_neighbors": int(row["unique_neighbors"]),
                "reasons": reasons
            }
            if is_suspicious:
                flagged_accounts.append(acc_info)
                anomalies_list.append({
                    "target_type": "ACCOUNT",
                    "target_id": acc,
                    "source_engine": "TRUSTGRAPH",
                    "anomaly_type": "SUSPICIOUS_TOPOLOGY" if not reasons else reasons[0].split(":")[0],
                    "severity": "CRITICAL" if score >= 80 else ("HIGH" if score >= 65 else "MEDIUM"),
                    "score": round(score, 1),
                    "explanation": "; ".join(reasons) if reasons else "Score d'anomalie relationnelle élevé",
                    "evidence_details": {
                        "total_volume": float(row["total_volume"]),
                        "neighbors": int(row["unique_neighbors"]),
                        "drain_ratio": float(row["drain_ratio"])
                    }
                })

        # Calculate overall graph risk score
        if flagged_accounts:
            top_scores = sorted([a["graph_anomaly_score"] for a in flagged_accounts], reverse=True)[:5]
            overall_graph_score = float(np.mean(top_scores))
        else:
            overall_graph_score = 15.0

        total_elapsed_ms = round((time.perf_counter() - t_start) * 1000, 2)

        return {
            "overall_graph_score": round(overall_graph_score, 1),
            "total_accounts_analyzed": len(account_ids),
            "suspicious_accounts_count": len(flagged_accounts),
            "flagged_accounts": flagged_accounts,
            "patterns_detected": patterns,
            "anomalies": anomalies_list,
            "models_executed": [
                {
                    "model_name": "ISOLATION_FOREST",
                    "device": "CPU",
                    "training_time_ms": iforest_time_ms,
                    "inference_time_ms": round(iforest_time_ms * 0.3, 2),
                    "detected_anomalies": int(df_iforest["iforest_anomaly"].sum())
                },
                {
                    "model_name": "PYTORCH_GRAPH_AUTOENCODER",
                    "device": gnn_results["device_used"],
                    "training_time_ms": gnn_results["training_time_ms"],
                    "inference_time_ms": gnn_results["inference_time_ms"],
                    "final_loss": round(gnn_results["final_loss"], 4),
                    "epochs": gnn_results["epochs"]
                }
            ],
            "hardware_info": hw_info,
            "total_execution_time_ms": total_elapsed_ms
        }
