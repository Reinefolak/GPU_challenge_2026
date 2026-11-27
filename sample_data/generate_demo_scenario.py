import os
import json
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

def generate_demo_scenario():
    """
    Génère les données du scénario de démonstration synthétique demandé :
    - Compte A (ACC-SN-A01) envoie 1 000 000 FCFA au compte D
    - Compte B (ACC-SN-B02) envoie 1 000 000 FCFA au compte D
    - Compte C (ACC-SN-C03) envoie 1 000 000 FCFA au compte D
    - Compte D (ACC-BJ-D04) redistribue 1 800 000 FCFA au compte E (ACC-BJ-E05)
    - Compte D (ACC-BJ-D04) redistribue 1 200 000 FCFA au compte F (ACC-BJ-F06)
    - Justificatif associé au transfert vers F affiche 1 500 000 FCFA au lieu de 1 200 000 FCFA (Écart : 300 000 FCFA)
    """
    out_dir = "/home/folak-mi/trusttrace-ai/sample_data/demo_scenario"
    frontend_demo_dir = "/home/folak-mi/trusttrace-ai/frontend/public/sample_data/demo_scenario"
    dist_demo_dir = "/home/folak-mi/trusttrace-ai/frontend/dist/sample_data/demo_scenario"
    evidence_dir = os.path.join(out_dir, "evidence")
    frontend_evidence_dir = os.path.join(frontend_demo_dir, "evidence")
    dist_evidence_dir = os.path.join(dist_demo_dir, "evidence")
    
    os.makedirs(evidence_dir, exist_ok=True)
    os.makedirs(frontend_demo_dir, exist_ok=True)
    os.makedirs(dist_demo_dir, exist_ok=True)
    os.makedirs(frontend_evidence_dir, exist_ok=True)
    os.makedirs(dist_evidence_dir, exist_ok=True)

    transactions = [
        {
            "transaction_id": "TXN-DEMO-001",
            "transaction_ref": "TXN-DEMO-001",
            "sender_account": "ACC-SN-A01",
            "receiver_account": "ACC-BJ-D04",
            "amount": 1000000.0,
            "currency": "XOF",
            "timestamp": "2026-03-10 09:15:00",
            "channel": "MOBILE_MONEY",
            "fee": 5000.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "FAN_IN_SOURCE",
            "anomaly_description": "Fractionnement amont vers compte intermédiaire collecteur D"
        },
        {
            "transaction_id": "TXN-DEMO-002",
            "transaction_ref": "TXN-DEMO-002",
            "sender_account": "ACC-SN-B02",
            "receiver_account": "ACC-BJ-D04",
            "amount": 1000000.0,
            "currency": "XOF",
            "timestamp": "2026-03-10 09:22:00",
            "channel": "MOBILE_MONEY",
            "fee": 5000.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "FAN_IN_SOURCE",
            "anomaly_description": "Fractionnement amont vers compte intermédiaire collecteur D"
        },
        {
            "transaction_id": "TXN-DEMO-003",
            "transaction_ref": "TXN-DEMO-003",
            "sender_account": "ACC-SN-C03",
            "receiver_account": "ACC-BJ-D04",
            "amount": 1000000.0,
            "currency": "XOF",
            "timestamp": "2026-03-10 09:30:00",
            "channel": "MOBILE_MONEY",
            "fee": 5000.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "FAN_IN_SOURCE",
            "anomaly_description": "Fractionnement amont vers compte intermédiaire collecteur D"
        },
        {
            "transaction_id": "TXN-DEMO-004",
            "transaction_ref": "TXN-DEMO-004",
            "sender_account": "ACC-BJ-D04",
            "receiver_account": "ACC-BJ-E05",
            "amount": 1800000.0,
            "currency": "XOF",
            "timestamp": "2026-03-10 09:45:00",
            "channel": "MOBILE_MONEY",
            "fee": 9000.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "RAPID_DRAIN_PASS_THROUGH",
            "anomaly_description": "Redistribution rapide post-collecte vers bénéficiaire E"
        },
        {
            "transaction_id": "TXN-DEMO-005",
            "transaction_ref": "TXN-DEMO-005",
            "sender_account": "ACC-BJ-D04",
            "receiver_account": "ACC-BJ-F06",
            "amount": 1200000.0,
            "currency": "XOF",
            "timestamp": "2026-03-10 09:50:00",
            "channel": "MOBILE_MONEY",
            "fee": 6000.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "RAPID_DRAIN_PASS_THROUGH",
            "anomaly_description": "Redistribution rapide post-collecte vers bénéficiaire F (Justificatif discordant de 300 000 XOF)"
        }
    ]

    df = pd.DataFrame(transactions)
    csv_paths = [
        os.path.join(out_dir, "scenario_circuit_transactions.csv"),
        os.path.join(frontend_demo_dir, "scenario_circuit_transactions.csv"),
        os.path.join(dist_demo_dir, "scenario_circuit_transactions.csv")
    ]
    for p in csv_paths:
        df.to_csv(p, index=False)
        print(f"Transactions CSV générées : {p}")

    # Création du justificatif synthétique de démonstration pour TXN-DEMO-005
    # Affiche 1 500 000 XOF au lieu de 1 200 000 XOF
    img = Image.new("RGB", (650, 850), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Header de reçu
    draw.rectangle([(0, 0), (650, 110)], fill=(11, 18, 32))
    draw.text((30, 25), "FLUXORA FINANCIAL NETWORK — REÇU DE PAIEMENT", fill=(255, 255, 255))
    draw.text((30, 60), "SPÉCIMEN DE DÉMONSTRATION — DOCUMENT SYNTHÉTIQUE NON AUTHENTIQUE", fill=(239, 68, 68))

    # Corps du reçu
    y = 150
    lines = [
        ("CANAL", "Mobile Money UEMOA (Transfert Rapide)"),
        ("STATUT OPÉRATION", "CONFIRMÉE (SUCCÈS)"),
        ("RÉFÉRENCE TRANSACTION", "TXN-DEMO-005"),
        ("DATE & HEURE", "2026-03-10 09:50:00"),
        ("COMPTE ÉMETTEUR", "ACC-BJ-D04"),
        ("COMPTE BÉNÉFICIAIRE", "ACC-BJ-F06"),
        ("MONTANT MENTIONNÉ SUR LE REÇU", "1 500 000 XOF"),
        ("FRAIS ESTIMÉS", "6 000 XOF"),
        ("CODE D'AUTHENTIFICATION", "AUTH-DEMO-9941-OK")
    ]

    for label, val in lines:
        draw.text((40, y), f"{label} :", fill=(71, 85, 105))
        draw.text((280, y), str(val), fill=(15, 23, 42))
        y += 45

    # Encart Avertissement
    draw.rectangle([(30, 620), (620, 780)], outline=(220, 38, 38), width=2, fill=(254, 242, 242))
    draw.text((50, 635), "AVERTISSEMENT DE CONTRÔLE DE CONFORMITÉ :", fill=(185, 28, 28))
    draw.text((50, 665), "Montant affiché sur ce justificatif : 1 500 000 XOF", fill=(15, 23, 42))
    draw.text((50, 695), "Montant débité dans le grand livre : 1 200 000 XOF", fill=(15, 23, 42))
    draw.text((50, 725), "Écart constaté à réconcilier : +300 000 XOF", fill=(185, 28, 28))

    receipt_text = """REFERENCE TRANSACTION: TXN-DEMO-005
DATE & HEURE: 2026-03-10 09:50:00
STATUT: CONFIRMEE
EXPEDITEUR (NOM): Compte Intermédiaire D
COMPTE SOURCE: ACC-BJ-D04
DESTINATAIRE (NOM): Bénéficiaire F
COMPTE DESTINATION: ACC-BJ-F06
MONTANT DU TRANSFERT: 1,500,000.00 XOF
FRAIS DE SERVICE: 6,000.00 XOF
CANAL D'INITIATION: MOBILE_MONEY
AUTHENTIFICATION: AUTH-DEMO-9941-OK
AVERTISSEMENT: SPECIMEN SYNTHETIQUE DE DEMONSTRATION
"""
    from PIL import PngImagePlugin
    pnginfo = PngImagePlugin.PngInfo()
    pnginfo.add_text("receipt_text", receipt_text)

    png_name = "recu_demo_ecart_300k.png"
    receipt_paths = [
        os.path.join(evidence_dir, png_name),
        os.path.join(frontend_evidence_dir, png_name),
        os.path.join(dist_evidence_dir, png_name)
    ]
    for p in receipt_paths:
        img.save(p, "PNG", pnginfo=pnginfo)
        print(f"Justificatif sauvegardé : {p}")

    manifest = {
        "title": "Dossier de Démonstration : Circuit Multi-Comptes & Écart Documentaire",
        "scenario_type": "SYNTHETIC_SIMULATION",
        "description": "Simulation synthétique : Collecte de 3M XOF depuis A, B, C vers D, suivie d'une redistribution vers E (1.8M) et F (1.2M), avec justificatif altéré affichant 1.5M XOF (écart 300 000 XOF).",
        "accounts": ["ACC-SN-A01", "ACC-SN-B02", "ACC-SN-C03", "ACC-BJ-D04", "ACC-BJ-E05", "ACC-BJ-F06"],
        "transactions_file": "scenario_circuit_transactions.csv",
        "evidence_file": png_name,
        "expected_discrepancy": {
            "transaction_ref": "TXN-DEMO-005",
            "extracted_amount": 1500000.0,
            "recorded_amount": 1200000.0,
            "difference": 300000.0
        }
    }
    manifest_paths = [
        os.path.join(out_dir, "scenario_manifest.json"),
        os.path.join(frontend_demo_dir, "scenario_manifest.json"),
        os.path.join(dist_demo_dir, "scenario_manifest.json")
    ]
    for mp in manifest_paths:
        with open(mp, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
    print("Manifeste du scénario généré avec succès dans tous les dossiers.")

if __name__ == "__main__":
    generate_demo_scenario()
