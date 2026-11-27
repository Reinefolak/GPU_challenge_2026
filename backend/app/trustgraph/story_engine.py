import networkx as nx
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime

class FinancialStoryEngine:
    """
    Financial Story Engine:
    Reconstructs the origin, routing, intermediaries, and destination of funds
    from raw transaction streams, providing an explainable financial narrative.
    
    Principles:
    - Neutral and factual: indicates detected circuit topologies and chronological flows.
    - Never declares fraud or guilt algorithmically.
    """
    def __init__(self, transactions_df: pd.DataFrame, anomalies_list: Optional[List[Dict[str, Any]]] = None):
        self.df = transactions_df.copy()
        if not self.df.empty:
            if not pd.api.types.is_datetime64_any_dtype(self.df["timestamp"]):
                self.df["timestamp"] = pd.to_datetime(self.df["timestamp"])
            self.df = self.df.sort_values("timestamp").reset_index(drop=True)
        
        self.anomalies_map = {}
        if anomalies_list:
            for a in anomalies_list:
                tid = a.get("target_id")
                if tid:
                    if tid not in self.anomalies_map:
                        self.anomalies_map[tid] = []
                    self.anomalies_map[tid].append(a)

        self.G = nx.MultiDiGraph()
        self._build_network()

    def _build_network(self):
        for _, row in self.df.iterrows():
            src = str(row["sender_account"])
            dst = str(row["receiver_account"])
            amt = float(row["amount"])
            ts = row["timestamp"]
            tx_id = str(row.get("transaction_id") or row.get("transaction_ref") or f"tx_{_}")
            channel = str(row.get("channel", "MOBILE_MONEY"))
            is_ano = bool(row.get("is_anomaly", 0))

            if not self.G.has_node(src):
                self.G.add_node(src)
            if not self.G.has_node(dst):
                self.G.add_node(dst)

            self.G.add_edge(
                src, dst,
                key=tx_id,
                amount=amt,
                timestamp=ts,
                tx_id=tx_id,
                channel=channel,
                is_anomaly=is_ano
            )

    def get_dashboard_metrics(self) -> Dict[str, Any]:
        """Calculates global investigation overview statistics from real data."""
        if self.df.empty:
            return {
                "total_transactions": 0,
                "total_volume": 0.0,
                "total_accounts": 0,
                "total_alerts": 0,
                "circuits_to_examine": 0,
                "document_inconsistencies": 0
            }

        total_tx = len(self.df)
        total_vol = float(self.df["amount"].sum())
        all_accounts = set(self.df["sender_account"]).union(set(self.df["receiver_account"]))
        
        # Count fan-in / intermediate circuits
        intermediates = 0
        for node in self.G.nodes():
            in_deg = self.G.in_degree(node)
            out_deg = self.G.out_degree(node)
            if in_deg >= 1 and out_deg >= 1:
                intermediates += 1

        total_alerts = len(self.anomalies_map)
        doc_inconsistencies = 0
        for anomalies in self.anomalies_map.values():
            for a in anomalies:
                if a.get("source_engine") == "KPAYOTRACE" or "DOCUMENT" in str(a.get("anomaly_type")):
                    doc_inconsistencies += 1

        return {
            "total_transactions": total_tx,
            "total_volume": round(total_vol, 2),
            "total_accounts": len(all_accounts),
            "total_alerts": total_alerts,
            "circuits_to_examine": intermediates,
            "document_inconsistencies": doc_inconsistencies
        }

    def trace_account_story(self, account_id: str, depth: int = 2) -> Dict[str, Any]:
        """
        Explores the full financial story of a selected account:
        - Inbound paths (who sent money to this account)
        - Outbound paths (who received money from this account)
        - Role identification: Emitter, Intermediary, Beneficiary
        - Direct and indirect flows with timestamps and amounts
        """
        if account_id not in self.G:
            return {
                "account_id": account_id,
                "found": False,
                "message": f"Compte {account_id} introuvable dans le jeu de transactions."
            }

        in_edges = list(self.G.in_edges(account_id, data=True, keys=True))
        out_edges = list(self.G.out_edges(account_id, data=True, keys=True))

        total_in = sum(d.get("amount", 0.0) for _, _, _, d in in_edges)
        total_out = sum(d.get("amount", 0.0) for _, _, _, d in out_edges)

        in_degree = len(in_edges)
        out_degree = len(out_edges)

        # Categorize role factually
        if in_degree > 0 and out_degree > 0:
            role = "INTERMEDIARY" # Compte intermédiaire / pivot / relais
            role_fr = "Compte Intermédiaire (Relais / Pivot)"
        elif in_degree > 0 and out_degree == 0:
            role = "BENEFICIARY" # Bénéficiaire final du circuit
            role_fr = "Bénéficiaire Final (Destination des flux)"
        elif in_degree == 0 and out_degree > 0:
            role = "EMITTER" # Émetteur initial
            role_fr = "Émetteur Initial (Source des fonds)"
        else:
            role = "ISOLATED"
            role_fr = "Compte Isolé"

        # Direct inbound transfers
        inbound_transfers = []
        for u, v, k, d in sorted(in_edges, key=lambda x: x[3].get("timestamp")):
            ts_str = str(d.get("timestamp"))
            inbound_transfers.append({
                "transaction_ref": k,
                "sender": u,
                "amount": d.get("amount", 0.0),
                "timestamp": ts_str,
                "channel": d.get("channel", "MOBILE_MONEY"),
                "is_anomaly": d.get("is_anomaly", False)
            })

        # Direct outbound transfers
        outbound_transfers = []
        for u, v, k, d in sorted(out_edges, key=lambda x: x[3].get("timestamp")):
            ts_str = str(d.get("timestamp"))
            outbound_transfers.append({
                "transaction_ref": k,
                "receiver": v,
                "amount": d.get("amount", 0.0),
                "timestamp": ts_str,
                "channel": d.get("channel", "MOBILE_MONEY"),
                "is_anomaly": d.get("is_anomaly", False)
            })

        # Calculate transit / pass-through metric if intermediary
        rapid_drain_ratio = round((total_out / total_in * 100), 1) if total_in > 0 else 0.0

        # Subgraph extraction for Cytoscape story rendering
        nodes_in_story = {account_id}
        for u, _, _, _ in in_edges:
            nodes_in_story.add(u)
        for _, v, _, _ in out_edges:
            nodes_in_story.add(v)

        sub_nodes = []
        for nid in nodes_in_story:
            deg_in = self.G.in_degree(nid)
            deg_out = self.G.out_degree(nid)
            n_role = "INTERMEDIARY" if (deg_in > 0 and deg_out > 0) else ("EMITTER" if deg_out > 0 else "BENEFICIARY")
            anomalies = self.anomalies_map.get(nid, [])
            sub_nodes.append({
                "id": nid,
                "label": nid,
                "is_target": (nid == account_id),
                "role": n_role,
                "in_degree": deg_in,
                "out_degree": deg_out,
                "has_alerts": len(anomalies) > 0,
                "alerts_count": len(anomalies)
            })

        sub_edges = []
        for u, v, k, d in self.G.edges(data=True, keys=True):
            if u in nodes_in_story and v in nodes_in_story:
                sub_edges.append({
                    "id": k,
                    "source": u,
                    "target": v,
                    "amount": d.get("amount", 0.0),
                    "timestamp": str(d.get("timestamp")),
                    "is_anomaly": d.get("is_anomaly", False)
                })

        return {
            "account_id": account_id,
            "found": True,
            "role": role,
            "role_description": role_fr,
            "metrics": {
                "total_in": round(total_in, 2),
                "total_out": round(total_out, 2),
                "net_flow": round(total_in - total_out, 2),
                "in_count": in_degree,
                "out_count": out_degree,
                "pass_through_ratio": rapid_drain_ratio
            },
            "inbound_transfers": inbound_transfers,
            "outbound_transfers": outbound_transfers,
            "subgraph": {
                "nodes": sub_nodes,
                "edges": sub_edges
            },
            "anomalies": self.anomalies_map.get(account_id, [])
        }

    def trace_transaction_story(self, tx_ref: str) -> Dict[str, Any]:
        """Traces the upstream and downstream context of a single transaction."""
        matching_rows = self.df[
            (self.df["transaction_id"] == tx_ref) | 
            (self.df.get("transaction_ref", pd.Series([None]*len(self.df))) == tx_ref)
        ]
        if matching_rows.empty:
            return {"found": False, "message": f"Transaction {tx_ref} introuvable."}

        row = matching_rows.iloc[0]
        sender = str(row["sender_account"])
        receiver = str(row["receiver_account"])
        amount = float(row["amount"])
        timestamp = row["timestamp"]

        # Find antecedent transactions for sender (where did sender get money before this tx)
        antecedents = []
        if self.G.has_node(sender):
            for u, _, k, d in self.G.in_edges(sender, data=True, keys=True):
                if d.get("timestamp") <= timestamp:
                    antecedents.append({
                        "transaction_ref": k,
                        "from_account": u,
                        "amount": d.get("amount", 0.0),
                        "timestamp": str(d.get("timestamp"))
                    })

        # Find subsequent transactions for receiver (where did money go after this tx)
        subsequents = []
        if self.G.has_node(receiver):
            for _, v, k, d in self.G.out_edges(receiver, data=True, keys=True):
                if d.get("timestamp") >= timestamp:
                    subsequents.append({
                        "transaction_ref": k,
                        "to_account": v,
                        "amount": d.get("amount", 0.0),
                        "timestamp": str(d.get("timestamp"))
                    })

        return {
            "found": True,
            "transaction_ref": tx_ref,
            "sender": sender,
            "receiver": receiver,
            "amount": amount,
            "timestamp": str(timestamp),
            "antecedents_count": len(antecedents),
            "subsequents_count": len(subsequents),
            "antecedent_transfers": sorted(antecedents, key=lambda x: x["timestamp"], reverse=True)[:5],
            "subsequent_transfers": sorted(subsequents, key=lambda x: x["timestamp"])[:5]
        }

    def get_chronology(
        self,
        account_filter: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Returns sorted chronological timeline with verification status and role."""
        if self.df.empty:
            return []

        filtered = self.df.copy()
        if account_filter:
            filtered = filtered[
                (filtered["sender_account"] == account_filter) | 
                (filtered["receiver_account"] == account_filter)
            ]
        if start_date:
            filtered = filtered[filtered["timestamp"] >= pd.to_datetime(start_date)]
        if end_date:
            filtered = filtered[filtered["timestamp"] <= pd.to_datetime(end_date)]

        filtered = filtered.sort_values("timestamp", ascending=True)

        timeline = []
        for idx, row in filtered.iterrows():
            tx_id = str(row.get("transaction_id") or row.get("transaction_ref") or f"TXN-{idx}")
            src = str(row["sender_account"])
            dst = str(row["receiver_account"])
            amt = float(row["amount"])
            ts = row["timestamp"]
            is_ano = bool(row.get("is_anomaly", 0))
            ano_type = str(row.get("anomaly_type", "")) if pd.notna(row.get("anomaly_type")) else None

            # Determine verification status
            if is_ano:
                verif_status = "ALERT_FLAGGED"
            else:
                verif_status = "RECORDED"

            timeline.append({
                "sequence_number": len(timeline) + 1,
                "transaction_ref": tx_id,
                "timestamp": ts.isoformat() if hasattr(ts, "isoformat") else str(ts),
                "sender_account": src,
                "receiver_account": dst,
                "amount": amt,
                "currency": str(row.get("currency", "XOF")),
                "channel": str(row.get("channel", "MOBILE_MONEY")),
                "status": str(row.get("status", "COMPLETED")),
                "verification_status": verif_status,
                "anomaly_type": ano_type,
                "has_anomaly": is_ano,
                "is_funds_blocked": bool(row.get("is_funds_blocked", False) if pd.notna(row.get("is_funds_blocked")) else False),
                "block_reason": str(row.get("block_reason")) if pd.notna(row.get("block_reason")) and row.get("block_reason") is not None else None,
                "blocked_at": str(row.get("blocked_at")) if pd.notna(row.get("blocked_at")) and row.get("blocked_at") is not None else None,
                "blocked_by": str(row.get("blocked_by")) if pd.notna(row.get("blocked_by")) and row.get("blocked_by") is not None else None
            })

        return timeline
