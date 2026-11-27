import os
import pytest
import pandas as pd
import numpy as np
from fastapi.testclient import TestClient
from datetime import datetime

from backend.app.main import app
from backend.app.database.session import SessionLocal, init_db
from backend.app.models.entities import Investigation, Transaction, Evidence, Anomaly
from backend.app.trustgraph.graph_builder import GraphBuilder
from backend.app.trustgraph.features import FeatureProcessor
from backend.app.trustgraph.anomaly_detector import AnomalyDetector
from backend.app.trustgraph.gnn_model import GraphAutoencoderPyTorch
from backend.app.kpayo_trace.extractor import ReceiptEntityExtractor
from backend.app.kpayo_trace.evidence_matcher import EvidenceMatcher
from backend.app.correlation.engine import CorrelationEngine
from backend.app.services.report_generator import InvestigationReportGenerator

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    init_db()
    yield

def test_health_endpoint():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "UP"
    assert "FLUXORA" in data["service"]

def test_gpu_system_endpoint():
    res = client.get("/api/system/gpu")
    assert res.status_code == 200
    data = res.json()
    assert "cuda_available" in data
    assert "device_type" in data
    assert "platform" in data

def test_create_investigation():
    payload = {
        "title": "Test Dossier Smurfing Bénin",
        "description": "Dossier de test unitaire"
    }
    res = client.post("/api/investigations", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["title"] == payload["title"]
    assert "id" in data
    assert data["requires_human_review"] is True

def test_trustgraph_builder_and_features():
    # Synthetic mini ledger
    txs = [
        {"transaction_id": "TX-01", "sender_account": "ACC-A", "receiver_account": "ACC-B", "amount": 1850000.0, "timestamp": "2026-02-01 10:00:00", "is_anomaly": 1},
        {"transaction_id": "TX-02", "sender_account": "ACC-A", "receiver_account": "ACC-B", "amount": 1900000.0, "timestamp": "2026-02-01 10:30:00", "is_anomaly": 1},
        {"transaction_id": "TX-03", "sender_account": "ACC-A", "receiver_account": "ACC-B", "amount": 1880000.0, "timestamp": "2026-02-01 11:00:00", "is_anomaly": 1},
        {"transaction_id": "TX-04", "sender_account": "ACC-B", "receiver_account": "ACC-C", "amount": 5500000.0, "timestamp": "2026-02-01 12:00:00", "is_anomaly": 1},
        {"transaction_id": "TX-05", "sender_account": "ACC-X", "receiver_account": "ACC-Y", "amount": 25000.0, "timestamp": "2026-02-01 14:00:00", "is_anomaly": 0}
    ]
    df = pd.DataFrame(txs)
    gb = GraphBuilder(df)
    features = gb.extract_node_features()
    assert len(features) >= 4
    assert "in_degree" in features.columns
    assert "total_volume" in features.columns

    # Patterns
    patterns = gb.detect_graph_patterns()
    assert len(patterns["smurfing_groups"]) >= 1
    assert patterns["smurfing_groups"][0]["sender"] == "ACC-A"

def test_isolation_forest_and_gnn():
    X = np.random.randn(10, 14)
    account_ids = [f"ACC-{i}" for i in range(10)]
    
    # Baseline
    det = AnomalyDetector(contamination=0.2)
    df_if = det.fit_predict(X, account_ids)
    assert len(df_if) == 10
    assert "iforest_score" in df_if.columns

    # GNN Autoencoder
    adj = np.eye(10, dtype=np.float32)
    adj[0, 1] = adj[1, 2] = 1.0
    gae = GraphAutoencoderPyTorch(input_dim=14, hidden_dim=16, latent_dim=8)
    res = gae.train_and_evaluate(X, adj, account_ids, epochs=5)
    assert res["training_time_ms"] > 0
    assert "account_scores" in res
    assert len(res["account_scores"]) == 10

def test_kpayo_extractor_and_matcher():
    raw_text = """
    REÇU DE PAIEMENT ELECTRONIQUE
    REFERENCE: TXN-2026-00045
    DATE: 2026-02-04 11:30:00
    EXPEDITEUR: ACC-BJ-MTN-046
    DESTINATAIRE: ACC-BJ-MOO-047
    MONTANT DU TRANSFERT: 1 850 000.00 XOF
    OPERATEUR: MTN_MOMO
    """
    extractor = ReceiptEntityExtractor()
    ent = extractor.extract_entities(raw_text)
    assert ent["transaction_id"] == "TXN-2026-00045"
    assert ent["amount"] == 1850000.0
    assert ent["currency"] == "XOF"
    assert ent["sender_account"] == "ACC-BJ-MTN-046"

    # Matcher test - Consistent
    matcher = EvidenceMatcher()
    tx_good = {
        "transaction_id": "TXN-2026-00045",
        "sender_account": "ACC-BJ-MTN-046",
        "receiver_account": "ACC-BJ-MOO-047",
        "amount": 1850000.0
    }
    match_good = matcher.match_evidence_to_transaction(ent, tx_good)
    assert match_good["match_status"] == "MATCHED"
    assert match_good["overall_score"] <= 20.0

    # Matcher test - Divergent amount
    tx_bad = {
        "transaction_id": "TXN-2026-00045",
        "sender_account": "ACC-BJ-MTN-046",
        "receiver_account": "ACC-BJ-MOO-047",
        "amount": 190000.0 # Altered amount!
    }
    match_bad = matcher.match_evidence_to_transaction(ent, tx_bad)
    assert match_bad["match_status"] == "DIVERGENT"
    assert len(match_bad["divergent_fields"]) >= 1

def test_correlation_engine():
    corr = CorrelationEngine(graph_weight=0.55, evidence_weight=0.45)
    graph_res = {
        "overall_graph_score": 80.0,
        "suspicious_accounts_count": 3,
        "patterns_detected": {
            "smurfing_groups": [1],
            "mule_fan_in": [],
            "rapid_drains": [],
            "cycles": []
        }
    }
    evidence_res = [
        {"match_status": "DIVERGENT", "evidence_score": 90.0, "divergent_fields": [{"field": "amount"}], "file_name": "recu_03.png"}
    ]

    fused = corr.correlate(graph_res, evidence_res)
    # Expected: 0.55 * 80 + 0.45 * 90 = 44 + 40.5 = 84.5
    assert 84.0 <= fused["risk_score"] <= 85.0
    assert fused["risk_level"] in ["HIGH", "CRITICAL"]
    assert fused["requires_human_review"] is True

def test_pdf_report_generation():
    inv_data = {
        "id": "INV-TEST-001",
        "title": "Dossier Test PDF",
        "description": "Validation du moteur de rapport ReportLab",
        "status": "ANALYZED",
        "overall_risk_score": 85.5,
        "risk_level": "CRITICAL",
        "graph_score": 80.0,
        "evidence_score": 90.0,
        "graph_findings": {"suspicious_accounts": 2, "suspicious_patterns": 1},
        "evidence_findings": {"matched": 1, "inconsistent": 1},
        "explanations": ["Fractionnement sous le seuil détecté", "Incohérence sur le reçu n°3"],
        "anomalies": [
            {"target_type": "ACCOUNT", "target_id": "ACC-01", "severity": "CRITICAL", "anomaly_type": "SMURFING", "explanation": "Test explanation"}
        ]
    }
    gen = InvestigationReportGenerator(inv_data)
    pdf_path = gen.generate()
    assert os.path.exists(pdf_path)
    assert os.path.getsize(pdf_path) > 1000
