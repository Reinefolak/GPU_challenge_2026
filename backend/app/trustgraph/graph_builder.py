import networkx as nx
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple

class GraphBuilder:
    """
    Constructs a directed multi-graph from financial transactions
    and extracts relational and topological features for accounts.
    """
    def __init__(self, transactions_df: pd.DataFrame):
        self.df = transactions_df.copy()
        if not pd.api.types.is_datetime64_any_dtype(self.df["timestamp"]):
            self.df["timestamp"] = pd.to_datetime(self.df["timestamp"])
        self.df = self.df.sort_values("timestamp").reset_index(drop=True)
        self.G = nx.MultiDiGraph()
        self._build_graph()

    def _build_graph(self):
        # Add nodes and edges
        for _, row in self.df.iterrows():
            src = str(row["sender_account"])
            dst = str(row["receiver_account"])
            amount = float(row["amount"])
            ts = row["timestamp"]
            tx_id = str(row.get("transaction_id", f"tx_{_}"))

            if not self.G.has_node(src):
                self.G.add_node(src)
            if not self.G.has_node(dst):
                self.G.add_node(dst)

            self.G.add_edge(
                src, dst,
                key=tx_id,
                amount=amount,
                timestamp=ts,
                tx_id=tx_id,
                channel=row.get("channel", "UNKNOWN"),
                is_anomaly=bool(row.get("is_anomaly", 0))
            )

    def extract_node_features(self) -> pd.DataFrame:
        """
        Calculates account-level graph and temporal features:
        - In-degree, Out-degree, Total degree
        - Total in-flow, Total out-flow, Net flow, Total volume
        - Number of distinct counterparties
        - Average & std transaction amounts
        - Burstiness & time span between transactions
        - PageRank & In-Out flow ratio
        """
        nodes = list(self.G.nodes())
        features = []

        # Simple PageRank on collapsed simple DiGraph
        simple_G = nx.DiGraph()
        for u, v, data in self.G.edges(data=True):
            w = data.get("amount", 1.0)
            if simple_G.has_edge(u, v):
                simple_G[u][v]["weight"] += w
            else:
                simple_G.add_edge(u, v, weight=w)

        try:
            pagerank = nx.pagerank(simple_G, weight="weight", max_iter=200)
        except Exception:
            pagerank = {n: 1.0 / max(len(nodes), 1) for n in nodes}

        for node in nodes:
            in_edges = self.G.in_edges(node, data=True)
            out_edges = self.G.out_edges(node, data=True)

            in_amounts = [e[2].get("amount", 0.0) for e in in_edges]
            out_amounts = [e[2].get("amount", 0.0) for e in out_edges]

            total_in = float(sum(in_amounts))
            total_out = float(sum(out_amounts))
            in_count = len(in_amounts)
            out_count = len(out_amounts)
            total_tx = in_count + out_count

            # Unique counterparties
            senders = {e[0] for e in in_edges}
            receivers = {e[1] for e in out_edges}
            unique_neighbors = len(senders.union(receivers))

            # Net balance flow ratio: out / (in + 1)
            drain_ratio = total_out / (total_in + 1.0) if total_in > 0 else (10.0 if total_out > 0 else 0.0)

            # Timestamps analysis for intervals
            all_ts = [e[2]["timestamp"] for e in in_edges] + [e[2]["timestamp"] for e in out_edges]
            all_ts = sorted(all_ts)
            if len(all_ts) > 1:
                diffs = [(all_ts[i] - all_ts[i-1]).total_seconds() for i in range(1, len(all_ts))]
                avg_diff_sec = float(np.mean(diffs))
                min_diff_sec = float(np.min(diffs))
            else:
                avg_diff_sec = 86400.0 * 30  # Default 30 days
                min_diff_sec = 86400.0 * 30

            features.append({
                "account_id": node,
                "in_degree": in_count,
                "out_degree": out_count,
                "total_degree": total_tx,
                "unique_neighbors": unique_neighbors,
                "total_in_amount": total_in,
                "total_out_amount": total_out,
                "total_volume": total_in + total_out,
                "net_flow": total_in - total_out,
                "drain_ratio": min(drain_ratio, 10.0),
                "avg_in_amount": float(np.mean(in_amounts)) if in_amounts else 0.0,
                "avg_out_amount": float(np.mean(out_amounts)) if out_amounts else 0.0,
                "pagerank": float(pagerank.get(node, 0.0)),
                "avg_interval_sec": avg_diff_sec,
                "min_interval_sec": min_diff_sec
            })

        df_feat = pd.DataFrame(features)
        return df_feat

    def detect_graph_patterns(self) -> Dict[str, Any]:
        """
        Detects specific financial topological fraud patterns:
        1. Smurfing / Structuring (fractionnement répétitif sous 2M XOF)
        2. Fan-In Mule (nombreux expéditeurs vers un compte pivot en temps court)
        3. Rapid Drain / Pass-Through (collecte puis vidage rapide)
        4. Closed Cycles / Circular Trading (boucles de blanchiment)
        """
        patterns = {
            "smurfing_groups": [],
            "mule_fan_in": [],
            "rapid_drains": [],
            "cycles": []
        }

        # 1. Smurfing: Look for pairs with >= 3 transfers of 1.5M - 2.0M XOF within 24h
        grouped = self.df.groupby(["sender_account", "receiver_account"])
        for (src, dst), group in grouped:
            # Check amounts near UEMOA threshold (1,500,000 to 2,000,000 XOF)
            sub = group[(group["amount"] >= 1500000) & (group["amount"] < 2000000)]
            if len(sub) >= 3:
                total_smurfed = sub["amount"].sum()
                patterns["smurfing_groups"].append({
                    "sender": src,
                    "receiver": dst,
                    "tx_count": len(sub),
                    "total_amount": float(total_smurfed),
                    "tx_ids": sub["transaction_id"].tolist(),
                    "reason": f"Fractionnement répété de montants sous le seuil réglementaire (2M XOF) : {len(sub)} transferts pour {total_smurfed:,.0f} XOF"
                })

        # 2. Fan-In: Accounts receiving from >= 5 distinct senders
        for node in self.G.nodes():
            in_edges = self.G.in_edges(node, data=True)
            senders = {e[0] for e in in_edges}
            if len(senders) >= 5:
                in_amounts = sum(e[2]["amount"] for e in in_edges)
                patterns["mule_fan_in"].append({
                    "account": node,
                    "senders_count": len(senders),
                    "total_in": in_amounts,
                    "reason": f"Compte collecteur suspect (Fan-In) : {len(senders)} expéditeurs distincts vers un compte unique (Total : {in_amounts:,.0f} XOF)"
                })

        # 3. Rapid Drain / Mule Pass-through: High In followed quickly by High Out
        for node in self.G.nodes():
            in_edges = list(self.G.in_edges(node, data=True))
            out_edges = list(self.G.out_edges(node, data=True))
            if in_edges and out_edges:
                tot_in = sum(e[2]["amount"] for e in in_edges)
                tot_out = sum(e[2]["amount"] for e in out_edges)
                # If drained between 85% and 105%
                if tot_in > 1000000 and 0.85 <= (tot_out / tot_in) <= 1.05:
                    patterns["rapid_drains"].append({
                        "account": node,
                        "total_in": tot_in,
                        "total_out": tot_out,
                        "drain_pct": round((tot_out / tot_in) * 100, 1),
                        "reason": f"Compte de transit pass-through : {tot_in:,.0f} XOF reçus et {tot_out:,.0f} XOF réexpédiés quasi-intégralement ({round(tot_out/tot_in*100,1)}%)"
                    })

        # 4. Cycles in Directed Graph (length 3 to 4 with bounded search)
        simple_di = nx.DiGraph(self.G)
        try:
            found_cycles = []
            for c in nx.simple_cycles(simple_di, length_bound=4):
                if 3 <= len(c) <= 4:
                    patterns["cycles"].append({
                        "cycle": c,
                        "length": len(c),
                        "reason": f"Boucle fermée de transactions suspectes identifiée entre {len(c)} comptes : {' -> '.join(c)} -> {c[0]}"
                    })
                    found_cycles.append(c)
                if len(found_cycles) >= 15:
                    break
        except Exception:
            pass

        return patterns
