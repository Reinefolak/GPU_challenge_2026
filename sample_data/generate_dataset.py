"""
TRUSTTRACE AI - Synthetic Dataset Generator
Context: West African Mobile Money (UEMOA - Bénin, Sénégal, Côte d'Ivoire, Togo...)
Currency: XOF (Franc CFA)
Generates realistic normal transactions and specific financial crime typologies:
- Smurfing / Structuring (fractionnement de transactions sous les seuils réglementaires)
- Fan-in / Fan-out (mule accounts collecting from many and immediately dispersing)
- Circular transactions (cycles to disguise origin of funds)
- High velocity burst transactions
- Inconsistent documentary evidence
"""

import os
import random
import datetime
import uuid
import json
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

RANDOM_SEED = 2026

def generate_synthetic_dataset(output_dir="sample_data", seed=RANDOM_SEED, num_normal_tx=470):
    random.seed(seed)
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(os.path.join(output_dir, "evidence"), exist_ok=True)

    # 1. Generate Accounts
    # West African Mobile Money operators: MTN MoMo, Moov Money, Orange Money, Wave
    operators = ["MTN_MOMO", "MOOV_MONEY", "ORANGE_MONEY", "WAVE"]
    countries = ["BJ", "SN", "CI", "TG"] # Benin, Senegal, Cote d'Ivoire, Togo
    
    first_names = [
        "Koffi", "Ablan", "Moussa", "Fatou", "Babacar", "Sokhna", "Yao", "Aya",
        "Bio", "Imorou", "Dossou", "Sena", "Mahugnon", "Kossi", "Afia", "Idriss",
        "Mariam", "Cheikh", "Awa", "Ousmane", "Aminata", "Gaston", "Blandine", "Espoir"
    ]
    last_names = [
        "Mensah", "Toure", "Diop", "Kone", "Soglo", "Bio", "Biao", "Gbaguidi",
        "Adanlete", "Traore", "Ndiaye", "Cisse", "Quenum", "Hounkanrin", "Lawson", "Diallo"
    ]

    accounts = []
    # Create 65 accounts
    account_ids = []
    for i in range(1, 66):
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        op = random.choice(operators)
        cc = random.choice(countries)
        phone = f"+229{random.randint(90000000, 99999999)}" if cc == "BJ" else f"+221{random.randint(70000000, 78999999)}"
        acc_id = f"ACC-{cc}-{op[:3]}-{i:03d}"
        account_ids.append(acc_id)
        accounts.append({
            "account_id": acc_id,
            "holder_name": f"{fn} {ln}",
            "operator": op,
            "country": cc,
            "phone_number": phone,
            "kyc_level": random.choice(["TIER_1", "TIER_2", "TIER_3"]),
            "created_at": (datetime.datetime(2025, 1, 1) + datetime.timedelta(days=random.randint(0, 300))).strftime("%Y-%m-%d %H:%M:%S")
        })

    accounts_df = pd.DataFrame(accounts)
    accounts_df.to_csv(os.path.join(output_dir, "accounts.csv"), index=False)

    transactions = []
    base_time = datetime.datetime(2026, 2, 1, 8, 0, 0)
    tx_counter = 1

    # Typology 1: Normal everyday commercial and personal transactions (450 tx)
    normal_accounts = account_ids[:45]
    for _ in range(num_normal_tx):
        src, dst = random.sample(normal_accounts, 2)
        amount = round(random.choice([
            random.randint(1500, 25000),     # small transfers / everyday purchases
            random.randint(25000, 150000),   # bills, salary advances
            random.randint(150000, 500000)   # monthly salaries or supplier payments
        ]), -2)
        dt = base_time + datetime.timedelta(
            days=random.randint(0, 15),
            hours=random.randint(0, 12),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )
        tx_id = f"TXN-2026-{tx_counter:05d}"
        tx_counter += 1
        transactions.append({
            "transaction_id": tx_id,
            "sender_account": src,
            "receiver_account": dst,
            "amount": float(amount),
            "currency": "XOF",
            "timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "channel": "MOBILE_APP",
            "fee": float(round(amount * 0.01, -1)),
            "status": "COMPLETED",
            "is_anomaly": 0,
            "anomaly_type": "NONE",
            "anomaly_description": "Normal peer-to-peer or merchant transaction"
        })

    # Typology 2: Smurfing / Structuring (Fractionnement de montants)
    # Regulatory reporting threshold in UEMOA is 2,000,000 XOF (or ~5,000,000 XOF).
    # Sender ACC-BJ-MTN-046 sends multiple transfers of 1,850,000 XOF, 1,900,000 XOF, 1,800,000 XOF
    # to intermediary account ACC-BJ-MOO-047 within 4 hours.
    smurf_sender = account_ids[45] # ACC-46
    smurf_mule = account_ids[46]   # ACC-47
    burst_start = base_time + datetime.timedelta(days=3, hours=9)
    for k in range(5):
        dt = burst_start + datetime.timedelta(minutes=15 * k + random.randint(1, 5))
        amount = random.choice([1850000.0, 1920000.0, 1890000.0, 1950000.0, 1875000.0])
        tx_id = f"TXN-2026-{tx_counter:05d}"
        tx_counter += 1
        transactions.append({
            "transaction_id": tx_id,
            "sender_account": smurf_sender,
            "receiver_account": smurf_mule,
            "amount": amount,
            "currency": "XOF",
            "timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "channel": "USSD_AGENT",
            "fee": 5000.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "SMURFING",
            "anomaly_description": f"Fractionnement suspect sous le seuil réglementaire (9.48M XOF en 5 transferts répétés)"
        })

    # Typology 3: Rapid Fan-In Fan-Out (Compte Mule de Transit Rapide)
    # 8 different accounts send money to Mule ACC-SN-ORA-048 within 3 hours,
    # and ACC-SN-ORA-048 immediately drains all funds to offshore/high-risk account ACC-CI-WAV-049.
    collector_mule = account_ids[47]
    exit_account = account_ids[48]
    t3_start = base_time + datetime.timedelta(days=5, hours=14)
    total_collected = 0.0
    for idx, feeder in enumerate(account_ids[49:57]):
        dt = t3_start + datetime.timedelta(minutes=12 * idx)
        amount = float(random.choice([650000, 750000, 820000, 950000, 1100000]))
        total_collected += amount
        tx_id = f"TXN-2026-{tx_counter:05d}"
        tx_counter += 1
        transactions.append({
            "transaction_id": tx_id,
            "sender_account": feeder,
            "receiver_account": collector_mule,
            "amount": amount,
            "currency": "XOF",
            "timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "channel": "WEB_PORTAL",
            "fee": 1500.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "FAN_IN",
            "anomaly_description": "Entrée rapide d'argent depuis de multiples sources distinctes vers un compte pivot"
        })

    # Rapid drain (Fan-out) 20 minutes later
    tx_id = f"TXN-2026-{tx_counter:05d}"
    tx_counter += 1
    transactions.append({
        "transaction_id": tx_id,
        "sender_account": collector_mule,
        "receiver_account": exit_account,
        "amount": round(total_collected * 0.98, -2), # 98% drained immediately
        "currency": "XOF",
        "timestamp": (t3_start + datetime.timedelta(hours=2, minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
        "channel": "API_EXPRESS",
        "fee": 15000.0,
        "status": "COMPLETED",
        "is_anomaly": 1,
        "anomaly_type": "RAPID_DRAIN",
        "anomaly_description": "Vidage quasi-intégral immédiat du compte mule (Fan-out rapide)"
    })

    # Typology 4: Circular Fund Movement (Boucle de dissimulation)
    # A -> B -> C -> D -> A to artificially inflate volume or disguise stolen funds
    cycle_accs = account_ids[57:61] # 4 accounts
    cycle_amount = 3200000.0
    t4_start = base_time + datetime.timedelta(days=7, hours=10)
    for step in range(len(cycle_accs)):
        s = cycle_accs[step]
        d = cycle_accs[(step + 1) % len(cycle_accs)]
        dt = t4_start + datetime.timedelta(minutes=30 * step)
        tx_id = f"TXN-2026-{tx_counter:05d}"
        tx_counter += 1
        transactions.append({
            "transaction_id": tx_id,
            "sender_account": s,
            "receiver_account": d,
            "amount": cycle_amount - (step * 25000), # Slight deduction for transaction fees
            "currency": "XOF",
            "timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "channel": "MOBILE_APP",
            "fee": 3200.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "CIRCULAR_WASH",
            "anomaly_description": f"Cycle fermé de transferts financiers dissimulant l'origine des fonds ({s} -> {d})"
        })

    # Typology 5: Velocity Burst / High frequency surge
    # Burst of 12 rapid transactions between ACC-62 and ACC-63 in under 15 minutes
    burst_s = account_ids[61]
    burst_d = account_ids[62]
    t5_start = base_time + datetime.timedelta(days=9, hours=22)
    for b in range(12):
        dt = t5_start + datetime.timedelta(minutes=b + 1, seconds=random.randint(5, 45))
        tx_id = f"TXN-2026-{tx_counter:05d}"
        tx_counter += 1
        transactions.append({
            "transaction_id": tx_id,
            "sender_account": burst_s,
            "receiver_account": burst_d,
            "amount": float(random.choice([450000, 480000, 500000, 520000])),
            "currency": "XOF",
            "timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "channel": "USSD_AGENT",
            "fee": 1200.0,
            "status": "COMPLETED",
            "is_anomaly": 1,
            "anomaly_type": "VELOCITY_BURST",
            "anomaly_description": "Fréquence anormale de transactions rapprochées en dehors des heures ouvrées"
        })

    # Sort transactions chronologically
    df_tx = pd.DataFrame(transactions)
    df_tx = df_tx.sort_values("timestamp").reset_index(drop=True)
    df_tx.to_csv(os.path.join(output_dir, "transactions.csv"), index=False)

    print(f"Generated {len(df_tx)} transactions across {len(accounts)} accounts.")
    print(f"Anomalies: {df_tx['is_anomaly'].sum()} marked anomalies ({df_tx['is_anomaly'].mean()*100:.1f}%).")

    # Generate 5 realistic synthetic payment receipts (PDF / PNG)
    generate_synthetic_evidence_documents(output_dir, df_tx)
    return df_tx, accounts_df

def generate_receipt_image(file_path, details, is_fraudulent=False):
    """Generate a clean visual payment receipt as PNG"""
    w, h = 600, 800
    bg_color = (255, 255, 255) if not is_fraudulent else (255, 250, 250)
    img = Image.new("RGB", (w, h), bg_color)
    draw = ImageDraw.Draw(img)

    # Header banner
    primary_color = (37, 99, 235) # Trust blue
    draw.rectangle([0, 0, w, 110], fill=primary_color)
    
    # We can use default bitmap font or load basic drawing
    # Header text
    draw.text((25, 25), "REÇU DE TRANSFERT ELECTRONIQUE", fill=(255, 255, 255))
    draw.text((25, 55), "PLATEFORME REGIONALE MOBILE MONEY UEMOA", fill=(200, 225, 255))
    draw.text((25, 80), f"OPERATEUR: {details.get('operator', 'UEMOA FINTECH')}", fill=(200, 225, 255))

    # Watermark if tampered/inconsistent
    if is_fraudulent:
        draw.text((380, 25), "[INCOHERENCE]", fill=(239, 68, 68))

    # Receipt Body Frame
    draw.rectangle([20, 130, w - 20, h - 30], outline=(203, 213, 225), width=2)
    
    y = 150
    fields = [
        ("REFERENCE TRANSACTION", details.get("transaction_id", "N/A")),
        ("DATE & HEURE", details.get("timestamp", "N/A")),
        ("STATUT", details.get("status", "SUCCES")),
        ("EXPEDITEUR (NOM)", details.get("sender_name", "N/A")),
        ("COMPTE SOURCE", details.get("sender_account", "N/A")),
        ("DESTINATAIRE (NOM)", details.get("receiver_name", "N/A")),
        ("COMPTE DESTINATION", details.get("receiver_account", "N/A")),
        ("MONTANT DU TRANSFERT", f"{details.get('amount', 0):,.2f} {details.get('currency', 'XOF')}"),
        ("FRAIS DE SERVICE", f"{details.get('fee', 0):,.2f} {details.get('currency', 'XOF')}"),
        ("CANAL D'INITIATION", details.get("channel", "APPLICATION")),
        ("AUTHENTIFICATION", details.get("auth_code", "TOKEN-AUTH-VALIDATED"))
    ]

    for label, val in fields:
        draw.text((40, y), label, fill=(100, 116, 139))
        draw.text((40, y + 20), str(val), fill=(15, 23, 42))
        draw.line([40, y + 45, w - 40, y + 45], fill=(241, 245, 249), width=1)
        y += 52

    # Bottom notice
    draw.text((40, y + 10), "Ce justificatif est emis a titre de confirmation electronique.", fill=(148, 163, 184))
    draw.text((40, y + 30), "Vérifiable aupres de l'etablissement de paiement autorise.", fill=(148, 163, 184))

    from PIL import PngImagePlugin
    pnginfo = PngImagePlugin.PngInfo()
    text_content = "\n".join([f"{label}: {val}" for label, val in fields])
    pnginfo.add_text("receipt_text", text_content)

    img.save(file_path, pnginfo=pnginfo)
    return file_path

def generate_synthetic_evidence_documents(output_dir, df_tx):
    """
    Generate 5 distinct evidence receipts:
    1. Perfectly matching normal transaction
    2. Perfectly matching smurfing transaction
    3. INCONSISTENT AMOUNT receipt (fraudulent attempt: receipt claims 185,000 XOF but tx was 1,850,000 XOF)
    4. INCONSISTENT RECIPIENT receipt (name/account altered on receipt)
    5. INCONSISTENT DATE/REFERENCE receipt (fabricated non-existent tx ID)
    """
    evidence_meta = []
    evidence_dir = os.path.join(output_dir, "evidence")

    # Document 1: Valid Normal receipt
    normal_row = df_tx[df_tx["is_anomaly"] == 0].iloc[0]
    p1 = os.path.join(evidence_dir, "recu_01_valide_normal.png")
    generate_receipt_image(p1, {
        "transaction_id": normal_row["transaction_id"],
        "timestamp": normal_row["timestamp"],
        "sender_name": "Koffi Mensah",
        "sender_account": normal_row["sender_account"],
        "receiver_name": "Moussa Diop",
        "receiver_account": normal_row["receiver_account"],
        "amount": normal_row["amount"],
        "currency": "XOF",
        "fee": normal_row["fee"],
        "channel": normal_row["channel"],
        "operator": "MTN_MOMO",
        "auth_code": "AUTH-78921-OK"
    }, is_fraudulent=False)
    evidence_meta.append({
        "file_name": "recu_01_valide_normal.png",
        "related_tx_id": normal_row["transaction_id"],
        "expected_match_status": "MATCHED",
        "description": "Justificatif conforme en tout point à la transaction normale enregistrée."
    })

    # Document 2: Valid Smurfing receipt (Receipt is authentic, but transaction is part of smurfing network)
    smurf_row = df_tx[df_tx["anomaly_type"] == "SMURFING"].iloc[0]
    p2 = os.path.join(evidence_dir, "recu_02_valide_smurfing.png")
    generate_receipt_image(p2, {
        "transaction_id": smurf_row["transaction_id"],
        "timestamp": smurf_row["timestamp"],
        "sender_name": "Bio Soglo",
        "sender_account": smurf_row["sender_account"],
        "receiver_name": "Sena Biao",
        "receiver_account": smurf_row["receiver_account"],
        "amount": smurf_row["amount"],
        "currency": "XOF",
        "fee": smurf_row["fee"],
        "channel": smurf_row["channel"],
        "operator": "MOOV_MONEY",
        "auth_code": "AUTH-44129-OK"
    }, is_fraudulent=False)
    evidence_meta.append({
        "file_name": "recu_02_valide_smurfing.png",
        "related_tx_id": smurf_row["transaction_id"],
        "expected_match_status": "MATCHED",
        "description": "Reçu formellement authentique pour un transfert de 1 850 000 XOF, correspondant à la transaction, mais impliqué dans un fractionnement."
    })

    # Document 3: Inconsistent Amount (Montant altéré sur le reçu pour tromper l'auditeur)
    smurf_row_2 = df_tx[df_tx["anomaly_type"] == "SMURFING"].iloc[1]
    p3 = os.path.join(evidence_dir, "recu_03_incoherent_montant.png")
    generate_receipt_image(p3, {
        "transaction_id": smurf_row_2["transaction_id"], # Actual tx amount is ~1,900,000 XOF
        "timestamp": smurf_row_2["timestamp"],
        "sender_name": "Bio Soglo",
        "sender_account": smurf_row_2["sender_account"],
        "receiver_name": "Sena Biao",
        "receiver_account": smurf_row_2["receiver_account"],
        "amount": 190000.0, # Falsified to 190,000 XOF (removed a zero!)
        "currency": "XOF",
        "fee": 500.0,
        "channel": smurf_row_2["channel"],
        "operator": "MOOV_MONEY",
        "auth_code": "AUTH-ALTERED-99"
    }, is_fraudulent=True)
    evidence_meta.append({
        "file_name": "recu_03_incoherent_montant.png",
        "related_tx_id": smurf_row_2["transaction_id"],
        "expected_match_status": "AMOUNT_MISMATCH",
        "description": "Reçu falsifié affichant 190 000 XOF alors que le système bancaire a débité 1 920 000 XOF (altération d'un zéro)."
    })

    # Document 4: Inconsistent Beneficiary (Destinataire usurpé)
    fan_in_row = df_tx[df_tx["anomaly_type"] == "FAN_IN"].iloc[0]
    p4 = os.path.join(evidence_dir, "recu_04_incoherent_destinataire.png")
    generate_receipt_image(p4, {
        "transaction_id": fan_in_row["transaction_id"],
        "timestamp": fan_in_row["timestamp"],
        "sender_name": "Awa Ndiaye",
        "sender_account": fan_in_row["sender_account"],
        "receiver_name": "Pharmacie Centrale Cotonou", # Fabricated recipient name
        "receiver_account": "ACC-BJ-MERCHANT-999", # Altered account ID
        "amount": fan_in_row["amount"],
        "currency": "XOF",
        "fee": fan_in_row["fee"],
        "channel": fan_in_row["channel"],
        "operator": "ORANGE_MONEY",
        "auth_code": "AUTH-FRAUD-DEST"
    }, is_fraudulent=True)
    evidence_meta.append({
        "file_name": "recu_04_incoherent_destinataire.png",
        "related_tx_id": fan_in_row["transaction_id"],
        "expected_match_status": "RECIPIENT_MISMATCH",
        "description": "Justificatif maquillé au nom d'un commerce légitime alors que les fonds ont été dirigés vers le compte mule."
    })

    # Document 5: Fabricated Reference (Référence introuvable dans le journal de transactions)
    p5 = os.path.join(evidence_dir, "recu_05_incoherent_reference_inconnue.png")
    generate_receipt_image(p5, {
        "transaction_id": "TXN-2026-99999-FAUX", # Fictitious ID
        "timestamp": "2026-02-12 11:45:00",
        "sender_name": "Dossou Quenum",
        "sender_account": "ACC-BJ-UNKNOWN-000",
        "receiver_name": "Fatou Diallo",
        "receiver_account": "ACC-SN-UNKNOWN-111",
        "amount": 4500000.0,
        "currency": "XOF",
        "fee": 15000.0,
        "channel": "MOBILE_APP",
        "operator": "WAVE",
        "auth_code": "AUTH-GHOST-REF"
    }, is_fraudulent=True)
    evidence_meta.append({
        "file_name": "recu_05_incoherent_reference_inconnue.png",
        "related_tx_id": "TXN-2026-99999-FAUX",
        "expected_match_status": "TX_NOT_FOUND",
        "description": "Justificatif entièrement forgé: aucune transaction correspondante n'existe dans le grand livre."
    })

    with open(os.path.join(output_dir, "evidence_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(evidence_meta, f, indent=2, ensure_ascii=False)

    print(f"Generated 5 synthetic evidence receipts in {evidence_dir}")

if __name__ == "__main__":
    generate_synthetic_dataset()
