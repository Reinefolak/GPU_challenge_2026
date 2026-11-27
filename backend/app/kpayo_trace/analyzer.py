import os
import pandas as pd
from typing import Dict, Any, List, Optional
from backend.app.kpayo_trace.ocr_engine import OCREngine
from backend.app.kpayo_trace.extractor import ReceiptEntityExtractor
from backend.app.kpayo_trace.evidence_matcher import EvidenceMatcher

class KpayoTraceAnalyzer:
    """
    KPAYOTRACE Document Intelligence Engine:
    - Runs OCR on uploaded receipts (PDF/PNG/JPG)
    - Extracts structured metadata
    - Matches with database transactions
    - Computes document anomaly scores
    """
    def __init__(self):
        self.ocr_engine = OCREngine()
        self.extractor = ReceiptEntityExtractor()
        self.matcher = EvidenceMatcher()

    def analyze_document(
        self, 
        file_path: str, 
        transactions_df: Optional[pd.DataFrame] = None,
        existing_evidences: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        # 1. OCR Extraction
        ocr_result = self.ocr_engine.extract_text(file_path)
        raw_text = ocr_result["raw_text"]

        # 2. Key-Entity Extraction
        extracted_entities = self.extractor.extract_entities(raw_text)

        # 3. Match against transaction
        matched_tx = None
        if transactions_df is not None and not transactions_df.empty:
            tx_id = extracted_entities.get("transaction_id")
            if tx_id:
                # search in dataframe
                matches = transactions_df[transactions_df["transaction_id"] == tx_id]
                if not matches.empty:
                    matched_tx = matches.iloc[0].to_dict()
                else:
                    # try reference match
                    ref_col = "transaction_ref" if "transaction_ref" in transactions_df.columns else "transaction_id"
                    matches = transactions_df[transactions_df[ref_col] == tx_id]
                    if not matches.empty:
                        matched_tx = matches.iloc[0].to_dict()

        reconciliation = self.matcher.match_evidence_to_transaction(extracted_entities, matched_tx)

        # 4. Check for duplicate receipt reuse (P0 MVP requirement)
        if existing_evidences:
            curr_tx_id = extracted_entities.get("transaction_id")
            for prev in existing_evidences:
                prev_extracted = prev.get("extracted_data") or prev.get("ocr_extracted_data") or {}
                if curr_tx_id and prev_extracted.get("transaction_id") == curr_tx_id:
                    prev_name = prev.get("filename") or prev.get("file_name", "justificatif existant")
                    reconciliation["match_status"] = "DUPLICATE"
                    reconciliation["overall_score"] = 95.0
                    reconciliation["divergent_fields"].append({
                        "field": "duplicate_evidence",
                        "extracted_value": curr_tx_id,
                        "status": "DUPLICATE_DETECTED",
                        "message": f"Alerte Fraude : Justificatif dupliqué détecté. La référence '{curr_tx_id}' est déjà utilisée par '{prev_name}'."
                    })
                    reconciliation["explanation"] = f"Justificatif dupliqué : réutilisation frauduleuse de la même pièce de paiement pour plusieurs transactions."
                    break

        return {
            "file_name": os.path.basename(file_path),
            "file_path": file_path,
            "ocr_backend": ocr_result.get("backend", "FALLBACK"),
            "ocr_confidence": ocr_result.get("confidence", 0.8),
            "raw_text": raw_text,
            "extracted_data": extracted_entities,
            "match_status": reconciliation["match_status"],
            "evidence_score": reconciliation["overall_score"],
            "field_evaluations": reconciliation["field_evaluations"],
            "divergent_fields": reconciliation["divergent_fields"],
            "matched_fields": reconciliation["matched_fields"],
            "explanation": reconciliation["explanation"],
            "matched_transaction": matched_tx
        }
