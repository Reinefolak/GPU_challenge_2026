import os
import io
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_full_investigation_e2e_scenario():
    # 1. Create Investigation
    inv_res = client.post("/api/investigations", json={
        "title": "Opération MULE-BJ-2026 E2E Test",
        "description": "Validation end-to-end complète du pipeline d'investigation"
    })
    assert inv_res.status_code == 200
    inv_id = inv_res.json()["id"]

    # 2. Import CSV transactions
    with open("sample_data/transactions.csv", "rb") as f:
        csv_bytes = f.read()
    import_res = client.post(
        f"/api/investigations/{inv_id}/transactions/import",
        files={"file": ("transactions.csv", io.BytesIO(csv_bytes), "text/csv")}
    )
    assert import_res.status_code == 200
    import_data = import_res.json()
    assert import_data["total_imported"] >= 500
    assert import_data["total_accounts"] >= 50

    # 3. Check Cytoscape Graph Data endpoint
    graph_res = client.get(f"/api/investigations/{inv_id}/graph")
    assert graph_res.status_code == 200
    graph_data = graph_res.json()
    assert len(graph_data["nodes"]) >= 50
    assert len(graph_data["edges"]) >= 500

    # 4. Upload evidence receipt (tampered amount receipt)
    with open("sample_data/evidence/recu_03_incoherent_montant.png", "rb") as f:
        png_bytes = f.read()
    ev_res = client.post(
        f"/api/investigations/{inv_id}/evidences",
        files={"file": ("recu_03_incoherent_montant.png", io.BytesIO(png_bytes), "image/png")}
    )
    assert ev_res.status_code == 200
    ev_data = ev_res.json()
    assert ev_data["match_status"] == "DIVERGENT"

    # 5. Run Analyze (TrustGraph + KpayoTrace + Correlation Engine)
    analyze_res = client.post(f"/api/investigations/{inv_id}/analyze")
    assert analyze_res.status_code == 200
    res_data = analyze_res.json()
    assert res_data["status"] == "ANALYZED"
    assert res_data["overall_risk_score"] > 50.0
    assert res_data["requires_human_review"] is True
    assert len(res_data["anomalies"]) > 0

    # 6. Timeline check
    time_res = client.get(f"/api/investigations/{inv_id}/timeline")
    assert time_res.status_code == 200
    assert time_res.json()["total_events"] >= 500

    # 7. Generate & Download PDF Report
    report_res = client.get(f"/api/investigations/{inv_id}/report")
    assert report_res.status_code == 200
    assert report_res.headers["content-type"] == "application/pdf"
    assert len(report_res.content) > 2000
