import re
from typing import Dict, Any, Optional

class ReceiptEntityExtractor:
    """
    Parses unstructured OCR text output into normalized financial entities:
    - Amount & Currency
    - Transaction Reference
    - Date & Time
    - Sender (Account & Name)
    - Receiver (Account & Name)
    - Channel & Operator
    """
    def __init__(self):
        pass

    def extract_entities(self, raw_text: str) -> Dict[str, Any]:
        text_upper = raw_text.upper()
        entities = {
            "transaction_id": None,
            "amount": None,
            "currency": "XOF",
            "timestamp": None,
            "sender_account": None,
            "sender_name": None,
            "receiver_account": None,
            "receiver_name": None,
            "operator": None,
            "channel": None,
            "auth_code": None
        }

        # 1. Transaction Reference (e.g., TXN-2026-00045, TXN-DEMO-005, TXN-2026-99999-FAUX)
        tx_match = re.search(r'TXN-(?:\d{4}|DEMO)-[\w\-]+', raw_text)
        if not tx_match:
            tx_match = re.search(r'TXN-[\w\-]+', raw_text)
        if tx_match:
            entities["transaction_id"] = tx_match.group(0)

        # 2. Currency
        if "XOF" in text_upper or "FCFA" in text_upper or "CFA" in text_upper:
            entities["currency"] = "XOF"

        # 3. Amount extraction
        # Look for patterns like "1 850 000.00", "190 000", "1,850,000.00", "450000"
        amt_match = re.search(r'(?:MONTANT|TOTAL|MONTANT DU TRANSFERT)?[^\d]*([0-9]{1,3}(?:[,\s][0-9]{3})*(?:\.[0-9]{2})?)\s*(?:XOF|FCFA|CFA)', raw_text, re.IGNORECASE)
        if amt_match:
            amt_str = amt_match.group(1).replace(" ", "").replace(",", "")
            try:
                entities["amount"] = float(amt_str)
            except ValueError:
                pass
        else:
            # Fallback direct numeric pattern
            candidates = re.findall(r'\b([0-9]{1,3}(?:[,\s][0-9]{3})+(?:\.[0-9]{2})?)\b', raw_text)
            if candidates:
                for c in candidates:
                    val = float(c.replace(" ", "").replace(",", ""))
                    if val >= 1000: # realistic mobile money transfer
                        entities["amount"] = val
                        break

        # 4. Accounts (e.g., ACC-BJ-MTN-046, ACC-SN-ORA-048)
        acc_matches = re.findall(r'ACC-[A-Z]{2}-[A-Z0-9]{3,8}-\d{3}', raw_text)
        if len(acc_matches) >= 2:
            entities["sender_account"] = acc_matches[0]
            entities["receiver_account"] = acc_matches[1]
        elif len(acc_matches) == 1:
            entities["sender_account"] = acc_matches[0]

        # 5. Timestamp (e.g., 2026-02-04 09:18:22)
        ts_match = re.search(r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})', raw_text)
        if ts_match:
            entities["timestamp"] = ts_match.group(1)

        # 6. Operator
        for op in ["MTN_MOMO", "MOOV_MONEY", "ORANGE_MONEY", "WAVE"]:
            if op in text_upper:
                entities["operator"] = op
                break

        # 7. Auth Code
        auth_match = re.search(r'AUTH-[\w\-]+', raw_text)
        if auth_match:
            entities["auth_code"] = auth_match.group(0)

        return entities
