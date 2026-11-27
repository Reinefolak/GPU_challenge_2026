import pytest
import pandas as pd
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.trustgraph.story_engine import FinancialStoryEngine
from backend.app.kpayo_trace.analyzer import KpayoTraceAnalyzer

client = TestClient(app)

def test_financial_story_engine_logic():
    df = pd.read_csv("sample_data/demo_scenario/scenario_circuit_transactions.csv")
    engine = FinancialStoryEngine(df)
    
    # 1. Metrics
    metrics = engine.get_dashboard_metrics()
    assert metrics["total_transactions"] == 5
    assert metrics["total_accounts"] == 6
    assert metrics["total_volume"] == 6000000.0
    
    # 2. Account D should be identified as an intermediary
    d_story = engine.trace_account_story("ACC-BJ-D04")
    assert d_story["found"] is True
    assert d_story["role"] == "INTERMEDIARY"
    assert d_story["metrics"]["total_in"] == 3000000.0
    assert d_story["metrics"]["total_out"] == 3000000.0
    assert len(d_story["inbound_transfers"]) == 3
    assert len(d_story["outbound_transfers"]) == 2

    # 3. Account A should be emitter
    a_story = engine.trace_account_story("ACC-SN-A01")
    assert a_story["role"] == "EMITTER"
    
    # 4. Account F should be beneficiary
    f_story = engine.trace_account_story("ACC-BJ-F06")
    assert f_story["role"] == "BENEFICIARY"

def test_kpayo_trace_demo_receipt_discrepancy():
    df = pd.read_csv("sample_data/demo_scenario/scenario_circuit_transactions.csv")
    kpayo = KpayoTraceAnalyzer()
    receipt_path = "sample_data/demo_scenario/evidence/recu_demo_ecart_300k.png"
    
    result = kpayo.analyze_document(receipt_path, df)
    assert result["match_status"] == "DIVERGENT"
    assert len(result["divergent_fields"]) >= 1
    
    amt_div = next(d for d in result["divergent_fields"] if d.get("field") == "amount")
    assert amt_div["extracted_value"] == 1500000.0
    assert amt_div["ledger_value"] == 1200000.0
    assert amt_div["difference"] == 300000.0

def test_api_overview_endpoint():
    res = client.get("/api/overview")
    assert res.status_code == 200
    data = res.json()
    assert "total_transactions" in data
    assert "total_alerts" in data
    assert "circuits_to_examine" in data
    assert "document_inconsistencies" in data
    assert "recent_investigations" in data

def test_api_story_and_chronology_endpoints():
    # Create test investigation
    inv_res = client.post("/api/investigations", json={
        "title": "Test Story Engine E2E",
        "description": "Validation circuit A,B,C -> D -> E,F"
    })
    assert inv_res.status_code == 200
    inv_id = inv_res.json()["id"]
    
    # Import scenario CSV
    with open("sample_data/demo_scenario/scenario_circuit_transactions.csv", "rb") as f:
        imp_res = client.post(f"/api/investigations/{inv_id}/transactions/import", files={"file": ("scenario.csv", f, "text/csv")})
    assert imp_res.status_code == 200
    assert imp_res.json()["total_imported"] == 5

    # Test chronology endpoint
    chrono_res = client.get(f"/api/investigations/{inv_id}/chronology")
    assert chrono_res.status_code == 200
    events = chrono_res.json()
    assert len(events) == 5
    assert events[0]["transaction_ref"] == "TXN-DEMO-001"
    assert events[4]["transaction_ref"] == "TXN-DEMO-005"
    
    # Test story account endpoint for Account D
    story_res = client.get(f"/api/investigations/{inv_id}/story/account/ACC-BJ-D04")
    assert story_res.status_code == 200
    story_data = story_res.json()
    assert story_data["role"] == "INTERMEDIARY"
    assert story_data["metrics"]["total_in"] == 3000000.0

    # Test updating investigation status & analyst notes
    patch_res = client.patch(f"/api/investigations/{inv_id}", json={
        "status": "EN_COURS",
        "analyst_notes": "Circuit de collecte et redistribution avec discordance documentaire sous examen."
    })
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "EN_COURS"
    assert patch_res.json()["analyst_notes"] is not None
