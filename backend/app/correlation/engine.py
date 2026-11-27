from typing import Dict, Any, List, Optional
from backend.app.core.config import settings

class CorrelationEngine:
    """
    Central Fusion Engine of FLUXORA AI:
    Combines Relational Intelligence (TrustGraph) and Document Intelligence (KpayoTrace)
    into an explainable, auditable global risk assessment.
    
    Formula:
    risk_score = w_graph * graph_score + w_evidence * evidence_score
    (Default: 0.55 * graph_score + 0.45 * evidence_score)
    
    Ethical Safeguard:
    The engine NEVER declares a suspect guilty; it highlights anomaly indicators
    mandating human compliance review (requires_human_review = True).
    """
    def __init__(
        self,
        graph_weight: float = settings.GRAPH_WEIGHT,
        evidence_weight: float = settings.EVIDENCE_WEIGHT
    ):
        self.graph_weight = graph_weight
        self.evidence_weight = evidence_weight

    def correlate(
        self,
        graph_results: Dict[str, Any],
        evidence_results: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        graph_score = float(graph_results.get("overall_graph_score", 0.0))
        explanations = []

        # 1. Process Evidence Findings
        has_evidence = evidence_results is not None and len(evidence_results) > 0
        evidence_score = 0.0
        matched_count = 0
        inconsistent_count = 0
        unverified_count = 0

        if has_evidence:
            doc_scores = []
            for doc in evidence_results:
                status = doc.get("match_status", "UNVERIFIED")
                score = float(doc.get("evidence_score", 50.0))
                doc_scores.append(score)

                if status == "MATCHED":
                    matched_count += 1
                elif status in ["DIVERGENT", "NOT_VERIFIABLE"]:
                    inconsistent_count += 1
                    div_fields = doc.get("divergent_fields", [])
                    field_desc = ", ".join([d.get("field", "champ") for d in div_fields]) if div_fields else "données discordantes"
                    explanations.append(
                        f"Justificatif '{doc.get('file_name')}': Incohérence détectée ({field_desc}). {doc.get('explanation', '')}"
                    )
                else:
                    unverified_count += 1

            # Evidence risk score is the average of uploaded documents (or max if critical fraud found)
            if inconsistent_count > 0:
                evidence_score = max(doc_scores)
            else:
                evidence_score = sum(doc_scores) / max(len(doc_scores), 1)

            # Combined weighted score
            total_weight = self.graph_weight + self.evidence_weight
            norm_gw = self.graph_weight / total_weight
            norm_ew = self.evidence_weight / total_weight
            risk_score = round(norm_gw * graph_score + norm_ew * evidence_score, 1)
        else:
            # No evidence uploaded: rely solely on graph score without inventing evidence scores
            risk_score = round(graph_score, 1)
            explanations.append("Aucun justificatif documentaire fourni pour cette analyse : évaluation basée exclusivement sur la topologie du graphe relationnel.")

        # 2. Integrate Graph Explanations
        patterns = graph_results.get("patterns_detected", {})
        smurf_len = len(patterns.get("smurfing_groups", []))
        fan_in_len = len(patterns.get("mule_fan_in", []))
        drain_len = len(patterns.get("rapid_drains", []))
        cycles_len = len(patterns.get("cycles", []))

        if smurf_len > 0:
            explanations.append(f"TrustGraph a identifié {smurf_len} schéma(s) de fractionnement (Smurfing sous le seuil UEMOA de 2M XOF).")
        if fan_in_len > 0:
            explanations.append(f"TrustGraph a identifié {fan_in_len} compte(s) pivot collecteur(s) recevant de multiples transferts rapides (Fan-In).")
        if drain_len > 0:
            explanations.append(f"TrustGraph a identifié {drain_len} compte(s) de transit avec vidage quasi-intégral immédiat (Rapid Drain).")
        if cycles_len > 0:
            explanations.append(f"TrustGraph a détecté {cycles_len} circuit(s) fermé(s) de circulation de fonds (Boucles de dissimulation).")

        # 3. Determine Risk Level
        if risk_score >= 80.0:
            risk_level = "CRITICAL"
        elif risk_score >= 60.0:
            risk_level = "HIGH"
        elif risk_score >= 40.0:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        # 4. Synthesize conclusion
        if risk_level in ["CRITICAL", "HIGH"]:
            conclusion = (
                f"Forte présomption d'irrégularité financière (Score: {risk_score}/100, Niveau: {risk_level}). "
                "La convergence des anomalies relationnelles et/ou documentaires justifie un gel conservatoire "
                "et une vérification approfondie par un analyste de conformité."
            )
        elif risk_level == "MEDIUM":
            conclusion = (
                f"Risque modéré (Score: {risk_score}/100, Niveau: {risk_level}). "
                "Certains indicateurs nécessitent des pièces complémentaires avant clôture."
            )
        else:
            conclusion = (
                f"Faible niveau de risque (Score: {risk_score}/100, Niveau: {risk_level}). "
                "Transactions cohérentes avec les profils habituels et justificatifs conformes."
            )

        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "graph_score": graph_score,
            "evidence_score": round(evidence_score, 1) if has_evidence else None,
            "weights_used": {
                "graph_weight": self.graph_weight,
                "evidence_weight": self.evidence_weight if has_evidence else 0.0
            },
            "graph_findings": {
                "suspicious_accounts": graph_results.get("suspicious_accounts_count", 0),
                "suspicious_patterns": smurf_len + fan_in_len + drain_len + cycles_len,
                "smurfing_groups": smurf_len,
                "fan_in_mules": fan_in_len,
                "rapid_drains": drain_len,
                "cycles": cycles_len
            },
            "evidence_findings": {
                "has_evidence": has_evidence,
                "total_documents": len(evidence_results) if evidence_results else 0,
                "matched": matched_count,
                "inconsistent": inconsistent_count,
                "unverified": unverified_count
            },
            "explanations": explanations,
            "conclusion": conclusion,
            "requires_human_review": True
        }
