from typing import Dict, Any, List, Optional
import math

class EvidenceMatcher:
    """
    KPAYOTRACE Evidence Matcher:
    Reconciles OCR extracted document entities against recorded transactions.
    Classifies every field:
    - VERIFIED: Exact match with ledger transaction
    - MATCHED: Near match within accepted tolerance (e.g., small timestamp delta)
    - DIVERGENT: Value is present on document but conflicts with transaction record
    - ABSENT: Field not detected on document
    - NOT_VERIFIABLE: Transaction or field not found in ledger database
    """
    def __init__(self, amount_tolerance: float = 1.0):
        self.amount_tolerance = amount_tolerance

    def match_evidence_to_transaction(
        self,
        extracted: Dict[str, Any],
        transaction: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Cross-checks extracted document fields against transaction.
        Returns match status, field breakdown, and evidence anomaly score (0-100).
        """
        if not transaction:
            return {
                "match_status": "NOT_VERIFIABLE",
                "overall_score": 85.0, # High risk: receipt claims a transaction that doesn't exist
                "matched_fields": [],
                "divergent_fields": [{
                    "field": "transaction_reference",
                    "extracted_value": extracted.get("transaction_id"),
                    "ledger_value": None,
                    "status": "NOT_FOUND_IN_LEDGER",
                    "message": "Référence introuvable dans le grand livre des transactions (justificatif ne correspondant à aucune transaction enregistrée)."
                }],
                "field_evaluations": {
                    "transaction_id": {"status": "NOT_VERIFIABLE", "note": "Référence introuvable dans le grand livre"},
                    "amount": {"status": "NOT_VERIFIABLE", "note": "Non vérifiable sans transaction associée"},
                    "sender_account": {"status": "NOT_VERIFIABLE", "note": "Non vérifiable"},
                    "receiver_account": {"status": "NOT_VERIFIABLE", "note": "Non vérifiable"}
                },
                "explanation": "Le justificatif mentionne une référence introuvable dans le système comptable. Un examen approfondi est recommandé."
            }

        evaluations = {}
        divergences = []
        matches = []

        # 1. Transaction Reference
        ext_ref = extracted.get("transaction_id")
        leg_ref = transaction.get("transaction_id") or transaction.get("transaction_ref")
        if ext_ref and leg_ref:
            if ext_ref.strip() == leg_ref.strip():
                evaluations["transaction_id"] = {"status": "VERIFIED", "value": ext_ref}
                matches.append("transaction_id")
            else:
                evaluations["transaction_id"] = {"status": "DIVERGENT", "extracted": ext_ref, "ledger": leg_ref}
                divergences.append({
                    "field": "transaction_id",
                    "extracted_value": ext_ref,
                    "ledger_value": leg_ref,
                    "message": f"Référence divergente : '{ext_ref}' sur justificatif vs '{leg_ref}' sur grand livre."
                })
        else:
            evaluations["transaction_id"] = {"status": "ABSENT"}

        # 2. Amount
        ext_amt = extracted.get("amount")
        leg_amt = float(transaction.get("amount", 0.0))
        if ext_amt is not None:
            diff = abs(ext_amt - leg_amt)
            if diff <= self.amount_tolerance:
                evaluations["amount"] = {"status": "VERIFIED", "value": ext_amt}
                matches.append("amount")
            else:
                evaluations["amount"] = {"status": "DIVERGENT", "extracted": ext_amt, "ledger": leg_amt}
                divergences.append({
                    "field": "amount",
                    "extracted_value": ext_amt,
                    "ledger_value": leg_amt,
                    "difference": round(abs(ext_amt - leg_amt), 2),
                    "message": f"Différence constatée sur le montant : {ext_amt:,.2f} XOF sur le justificatif vs {leg_amt:,.2f} XOF enregistré (Écart de {abs(ext_amt - leg_amt):,.2f} XOF)."
                })
        else:
            evaluations["amount"] = {"status": "ABSENT"}

        # 3. Sender Account
        ext_snd = extracted.get("sender_account")
        leg_snd = transaction.get("sender_account")
        if ext_snd and leg_snd:
            if ext_snd.strip() == leg_snd.strip():
                evaluations["sender_account"] = {"status": "VERIFIED", "value": ext_snd}
                matches.append("sender_account")
            else:
                evaluations["sender_account"] = {"status": "DIVERGENT", "extracted": ext_snd, "ledger": leg_snd}
                divergences.append({
                    "field": "sender_account",
                    "extracted_value": ext_snd,
                    "ledger_value": leg_snd,
                    "message": f"Compte émetteur divergent : {ext_snd} vs {leg_snd}."
                })
        else:
            evaluations["sender_account"] = {"status": "ABSENT"}

        # 4. Receiver Account
        ext_rcv = extracted.get("receiver_account")
        leg_rcv = transaction.get("receiver_account")
        if ext_rcv and leg_rcv:
            if ext_rcv.strip() == leg_rcv.strip():
                evaluations["receiver_account"] = {"status": "VERIFIED", "value": ext_rcv}
                matches.append("receiver_account")
            else:
                evaluations["receiver_account"] = {"status": "DIVERGENT", "extracted": ext_rcv, "ledger": leg_rcv}
                divergences.append({
                    "field": "receiver_account",
                    "extracted_value": ext_rcv,
                    "ledger_value": leg_rcv,
                    "message": f"Compte bénéficiaire divergent : {ext_rcv} vs {leg_rcv}."
                })
        else:
            evaluations["receiver_account"] = {"status": "ABSENT"}

        # Overall document reconciliation status and score
        if len(divergences) > 0:
            match_status = "DIVERGENT"
            # Evidence risk score: 75 to 100 based on count of divergences
            overall_score = min(100.0, 70.0 + 15.0 * len(divergences))
            explanation = f"Incohérence documentaire détectée sur {len(divergences)} champ(s) clé(s)."
        elif len(matches) >= 2:
            match_status = "MATCHED"
            overall_score = 10.0  # Clean / low risk evidence
            explanation = f"Justificatif parfaitement concordant avec la transaction ({len(matches)} champs vérifiés)."
        else:
            match_status = "UNVERIFIED"
            overall_score = 45.0
            explanation = "Informations documentaires partielles ne permettant pas une réconciliation complète."

        return {
            "match_status": match_status,
            "overall_score": overall_score,
            "matched_fields": matches,
            "divergent_fields": divergences,
            "field_evaluations": evaluations,
            "explanation": explanation
        }
