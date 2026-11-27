import os
import json
import pandas as pd
from PIL import Image, ImageDraw, PngImagePlugin

def generate_realtime_test_files():
    out_dirs = [
        "/home/folak-mi/trusttrace-ai/sample_data",
        "/home/folak-mi/trusttrace-ai/frontend/public/sample_data",
        "/home/folak-mi/trusttrace-ai/frontend/dist/sample_data"
    ]
    
    for d in out_dirs:
        os.makedirs(d, exist_ok=True)
        os.makedirs(os.path.join(d, "evidence"), exist_ok=True)

    # 1. Dataset de transactions de test temps réel
    transactions = [
        {
            "transaction_id": "TXN-LIVE-101",
            "transaction_ref": "TXN-LIVE-101",
            "sender_account": "ACC-CI-SENDER-01",
            "receiver_account": "ACC-BJ-RELAY-99",
            "amount": 2500000.0,
            "currency": "XOF",
            "timestamp": "2026-03-15 10:10:00",
            "channel": "MOBILE_MONEY",
            "fee": 12500.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "FAN_IN_SOURCE",
            "anomaly_description": "Fractionnement amont transfrontalier (Côte d'Ivoire -> Bénin)"
        },
        {
            "transaction_id": "TXN-LIVE-102",
            "transaction_ref": "TXN-LIVE-102",
            "sender_account": "ACC-TG-SENDER-02",
            "receiver_account": "ACC-BJ-RELAY-99",
            "amount": 1800000.0,
            "currency": "XOF",
            "timestamp": "2026-03-15 10:25:00",
            "channel": "INSTANT_TRANSFER",
            "fee": 9000.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "FAN_IN_SOURCE",
            "anomaly_description": "Collecte rapide vers compte relais (Togo -> Bénin)"
        },
        {
            "transaction_id": "TXN-LIVE-103",
            "transaction_ref": "TXN-LIVE-103",
            "sender_account": "ACC-SN-SENDER-03",
            "receiver_account": "ACC-BJ-RELAY-99",
            "amount": 3200000.0,
            "currency": "XOF",
            "timestamp": "2026-03-15 10:40:00",
            "channel": "MOBILE_MONEY",
            "fee": 16000.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "FAN_IN_SOURCE",
            "anomaly_description": "Collecte multi-origine rapide (Sénégal -> Bénin)"
        },
        {
            "transaction_id": "TXN-LIVE-104",
            "transaction_ref": "TXN-LIVE-104",
            "sender_account": "ACC-BJ-RELAY-99",
            "receiver_account": "ACC-BJ-EXIT-01",
            "amount": 4500000.0,
            "currency": "XOF",
            "timestamp": "2026-03-15 11:05:00",
            "channel": "AGENT_CASH_OUT",
            "fee": 22500.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "RAPID_DRAIN_PASS_THROUGH",
            "anomaly_description": "Vidage rapide post-collecte vers compte de sortie / Agent Cash-Out"
        },
        {
            "transaction_id": "TXN-LIVE-105",
            "transaction_ref": "TXN-LIVE-105",
            "sender_account": "ACC-BJ-RELAY-99",
            "receiver_account": "ACC-BJ-EXIT-02",
            "amount": 2950000.0,
            "currency": "XOF",
            "timestamp": "2026-03-15 11:15:00",
            "channel": "MOBILE_MONEY",
            "fee": 14750.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "RAPID_DRAIN_PASS_THROUGH",
            "anomaly_description": "Vidage du solde résiduel vers second compte bénéficiaire"
        }
    ]

    df = pd.DataFrame(transactions)
    for d in out_dirs:
        p = os.path.join(d, "transactions_test_temps_reel.csv")
        df.to_csv(p, index=False)
        print(f"CSV de test temps réel généré : {p}")

    # 2. Image de justificatif de test avec écart de 1 000 000 XOF
    # Grand livre : 4 500 000 XOF | Reçu altéré : 5 500 000 XOF
    img = Image.new("RGB", (650, 850), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Entête
    draw.rectangle([(0, 0), (650, 110)], fill=(15, 23, 42))
    draw.text((30, 25), "UEMOA INTERBANK NETWORK — BORDEREAU DE PAIEMENT", fill=(255, 255, 255))
    draw.text((30, 60), "JUSTIFICATIF D'OPÉRATION TEMPS RÉEL (TEST DE CONTRÔLE)", fill=(56, 189, 248))

    y = 150
    lines = [
        ("CANAL", "Point de Distribution Mobile Money / Agent Agréé"),
        ("STATUT OPÉRATION", "CONFIRMÉE (SUCCÈS)"),
        ("RÉFÉRENCE TRANSACTION", "TXN-LIVE-104"),
        ("DATE & HEURE", "2026-03-15 11:05:00"),
        ("COMPTE SOURCE", "ACC-BJ-RELAY-99"),
        ("COMPTE BÉNÉFICIAIRE", "ACC-BJ-EXIT-01"),
        ("MONTANT MENTIONNÉ SUR LE REÇU", "5 500 000 XOF"),
        ("FRAIS ESTIMÉS", "22 500 XOF"),
        ("CODE GUICHET", "AG-COTONOU-048")
    ]

    for label, val in lines:
        draw.text((40, y), f"{label} :", fill=(71, 85, 105))
        draw.text((280, y), str(val), fill=(15, 23, 42))
        y += 45

    # Encart Avertissement
    draw.rectangle([(30, 620), (620, 780)], outline=(220, 38, 38), width=2, fill=(254, 242, 242))
    draw.text((50, 635), "ANALYSE DE CONTRÔLE KPAYOTRACE :", fill=(185, 28, 28))
    draw.text((50, 665), "Montant affiché sur ce justificatif : 5 500 000 XOF", fill=(15, 23, 42))
    draw.text((50, 695), "Montant réel inscrit au grand livre : 4 500 000 XOF", fill=(15, 23, 42))
    draw.text((50, 725), "Écart constaté à examiner : +1 000 000 XOF", fill=(185, 28, 28))

    receipt_text = """REFERENCE TRANSACTION: TXN-LIVE-104
DATE & HEURE: 2026-03-15 11:05:00
STATUT: CONFIRMEE
EXPEDITEUR: Compte Relais 99
COMPTE SOURCE: ACC-BJ-RELAY-99
DESTINATAIRE: Agent Cash-Out 01
COMPTE DESTINATION: ACC-BJ-EXIT-01
MONTANT DU TRANSFERT: 5,500,000.00 XOF
FRAIS: 22,500.00 XOF
CANAL: AGENT_CASH_OUT
GUICHET: AG-COTONOU-048
AVERTISSEMENT: PIECE DE TEST REEL
"""
    pnginfo = PngImagePlugin.PngInfo()
    pnginfo.add_text("receipt_text", receipt_text)

    img_name = "recu_test_temps_reel.png"
    for d in out_dirs:
        p = os.path.join(d, "evidence", img_name)
        img.save(p, "PNG", pnginfo=pnginfo)
        # Également à la racine de sample_data pour accès direct
        p2 = os.path.join(d, img_name)
        img.save(p2, "PNG", pnginfo=pnginfo)
        print(f"Reçu de test temps réel généré : {p}")

if __name__ == "__main__":
    generate_realtime_test_files()
