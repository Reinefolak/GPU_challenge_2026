from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_block_and_unblock_funds():
    # 1. Create investigation
    inv_res = client.post("/api/investigations", json={
        "title": "Test Gel des Fonds",
        "description": "Validation du gel conservatoire des fonds"
    })
    assert inv_res.status_code == 200
    inv_id = inv_res.json()["id"]

    # 2. Import scenario CSV
    with open("sample_data/demo_scenario/scenario_circuit_transactions.csv", "rb") as f:
        imp_res = client.post(f"/api/investigations/{inv_id}/transactions/import", files={"file": ("scenario.csv", f, "text/csv")})
    assert imp_res.status_code == 200

    # 3. Block funds on transaction TXN-DEMO-005
    block_res = client.post(f"/api/investigations/{inv_id}/transactions/TXN-DEMO-005/block-funds", json={
        "block": True,
        "reason": "Suspicion de discordance documentaire de 300 000 FCFA sur le reçu",
        "blocked_by": "Officier Conformité"
    })
    assert block_res.status_code == 200
    b_data = block_res.json()
    assert b_data["success"] is True
    assert b_data["is_funds_blocked"] is True
    assert b_data["status"] == "BLOCKED"
    assert "discordance documentaire" in b_data["block_reason"]

    # 4. Verify in chronology
    chrono_res = client.get(f"/api/investigations/{inv_id}/chronology")
    assert chrono_res.status_code == 200
    events = chrono_res.json()
    tx5 = next(e for e in events if e["transaction_ref"] == "TXN-DEMO-005")
    assert tx5["is_funds_blocked"] is True
    assert tx5["status"] == "BLOCKED"

    # 5. Unblock funds
    unblock_res = client.post(f"/api/investigations/{inv_id}/transactions/TXN-DEMO-005/block-funds", json={
        "block": False,
        "blocked_by": "Officier Conformité"
    })
    assert unblock_res.status_code == 200
    ub_data = unblock_res.json()
    assert ub_data["is_funds_blocked"] is False
    assert ub_data["status"] == "COMPLETED"
