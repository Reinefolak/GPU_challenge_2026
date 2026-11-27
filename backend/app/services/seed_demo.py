import os
import json
import pandas as pd
from datetime import datetime
from backend.app.database.session import SessionLocal, init_db
from backend.app.models.entities import Investigation, Transaction, Evidence
from backend.app.trustgraph.analyzer import TrustGraphAnalyzer
from backend.app.kpayo_trace.analyzer import KpayoTraceAnalyzer
from backend.app.correlation.engine import CorrelationEngine
from backend.app.api.endpoints import analyze_investigation

def seed_demo_data():
    print("Initialisation de la base et chargement du dossier de démonstration...")
    init_db()
    db = SessionLocal()

    # Check if demo investigation already exists
    existing = db.query(Investigation).filter(Investigation.title.like("%Opération MULE-BJ-2026%")).first()
    if existing:
        print(f"Dossier démo déjà présent (ID: {existing.id}).")
        db.close()
        return existing.id

    inv = Investigation(
        title="Opération MULE-BJ-2026 : Réseau Smurfing & Fraude Documentaire",
        description="Audit des flux Mobile Money suspects entre Cotonou et Dakar. Détection de transferts fractionnés sous 2M XOF et discordances documentaires.",
        status="CREATED"
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)

    # 1. Load 500 transactions
    csv_path = "sample_data/transactions.csv"
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        tx_objs = []
        for idx, row in df.iterrows():
            tx_ref = str(row.get("transaction_id", f"TXN-{idx+1:05d}"))
            snd = str(row["sender_account"]).strip()
            rcv = str(row["receiver_account"]).strip()
            amount = float(row["amount"])
            raw_ts = row.get("timestamp")
            try:
                ts = pd.to_datetime(raw_ts).to_pydatetime() if pd.notna(raw_ts) else datetime.utcnow()
            except Exception:
                ts = datetime.utcnow()

            tx = Transaction(
                investigation_id=inv.id,
                transaction_ref=tx_ref,
                sender_account=snd,
                receiver_account=rcv,
                amount=amount,
                currency=str(row.get("currency", "XOF")),
                timestamp=ts,
                channel=str(row.get("channel", "MOBILE_APP")),
                fee=float(row.get("fee", 0.0)),
                status=str(row.get("status", "COMPLETED")),
                is_anomaly=bool(row.get("is_anomaly", 0)),
                anomaly_type=str(row.get("anomaly_type", "NONE")) if pd.notna(row.get("anomaly_type")) else None,
                raw_metadata={"csv_row": idx}
            )
            tx_objs.append(tx)
        db.bulk_save_objects(tx_objs)
        inv.status = "IMPORTED"
        db.commit()
        print(f"Importé {len(tx_objs)} transactions.")

    # 2. Load 5 sample evidence receipts
    evidence_dir = "sample_data/evidence"
    if os.path.exists(evidence_dir):
        files = [
            "recu_01_valide_normal.png",
            "recu_02_valide_smurfing.png",
            "recu_03_incoherent_montant.png",
            "recu_04_incoherent_destinataire.png",
            "recu_05_incoherent_reference_inconnue.png"
        ]
        kpayo = KpayoTraceAnalyzer()
        tx_df = pd.read_csv(csv_path) if os.path.exists(csv_path) else pd.DataFrame()

        for fname in files:
            fpath = os.path.join(evidence_dir, fname)
            if os.path.exists(fpath):
                fsize = os.path.getsize(fpath)
                analysis = kpayo.analyze_document(fpath, tx_df)
                ev = Evidence(
                    investigation_id=inv.id,
                    filename=fname,
                    file_path=os.path.abspath(fpath),
                    file_type="image/png",
                    file_size=fsize,
                    ocr_raw_text=analysis["raw_text"],
                    ocr_extracted_data=analysis["extracted_data"],
                    ocr_confidence=analysis["ocr_confidence"],
                    match_status=analysis["match_status"],
                    divergent_fields=analysis["divergent_fields"],
                    match_score=analysis["evidence_score"]
                )
                db.add(ev)
        db.commit()
        print("Importé 5 justificatifs de paiement.")

    # 3. Run Analysis
    print("Exécution de l'analyse croisée TrustGraph + KpayoTrace + Correlation...")
    analyze_investigation(inv.id, db)
    db.refresh(inv)
    print(f"Analyse terminée avec succès ! Score de risque global : {inv.overall_risk_score}/100, Niveau : {inv.risk_level}")

    db.close()
    return inv.id

if __name__ == "__main__":
    seed_demo_data()
