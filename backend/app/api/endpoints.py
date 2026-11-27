import os
import shutil
import io
import pandas as pd
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.app.database.session import get_db
from backend.app.models.entities import (
    Investigation, Transaction, Evidence, Anomaly, ModelRun, Report, Account, AuditLog
)
from backend.app.schemas.schemas import (
    InvestigationCreate, InvestigationUpdate, InvestigationResponse, TransactionImportResponse,
    GraphDataResponse, EvidenceItemResponse, AnalysisResultResponse,
    TimelineResponse, SystemGpuResponse, DashboardOverviewResponse,
    AccountStoryResponse, ChronologyItem, BlockFundsRequest, BlockFundsResponse
)
from backend.app.core.config import settings
from backend.app.core.gpu import get_hardware_info
from backend.app.trustgraph.analyzer import TrustGraphAnalyzer
from backend.app.trustgraph.story_engine import FinancialStoryEngine
from backend.app.kpayo_trace.analyzer import KpayoTraceAnalyzer
from backend.app.correlation.engine import CorrelationEngine
from backend.app.services.report_generator import InvestigationReportGenerator

router = APIRouter()

# 1. System & Health
@router.get("/health", tags=["System"])
def health_check():
    return {
        "status": "UP",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/system/gpu", response_model=SystemGpuResponse, tags=["System"])
def get_system_gpu():
    return get_hardware_info()

@router.get("/overview", response_model=DashboardOverviewResponse, tags=["System"])
def get_dashboard_overview(db: Session = Depends(get_db)):
    """Global multi-investigation dashboard statistics derived from real database records."""
    total_tx = db.query(Transaction).count()
    total_alerts = db.query(Anomaly).count()
    
    # Calculate total volume
    txs = db.query(Transaction).all()
    total_vol = sum(float(t.amount) for t in txs) if txs else 0.0
    
    # Unique accounts
    all_acc = set()
    for t in txs:
        all_acc.add(t.sender_account)
        all_acc.add(t.receiver_account)
        
    # Document inconsistencies
    doc_inconsistencies = db.query(Evidence).filter(Evidence.match_status.in_(["DIVERGENT", "NOT_VERIFIABLE", "DUPLICATE"])).count()
    
    # Circuits to examine
    circuits_count = db.query(Anomaly).filter(Anomaly.anomaly_type.in_(["SMURFING", "MULE_FAN_IN", "RAPID_DRAIN", "CIRCULAR"])).count()
    
    # Recent investigations
    recent_invs = db.query(Investigation).order_by(Investigation.updated_at.desc()).limit(5).all()
    recent_list = []
    for inv in recent_invs:
        recent_list.append({
            "id": inv.id,
            "title": inv.title,
            "status": inv.status,
            "risk_score": inv.overall_risk_score or 0.0,
            "risk_level": inv.risk_level or "LOW",
            "updated_at": inv.updated_at.isoformat() if inv.updated_at else datetime.utcnow().isoformat()
        })
        
    return DashboardOverviewResponse(
        total_transactions=total_tx,
        total_volume=round(total_vol, 2),
        total_accounts=len(all_acc),
        total_alerts=total_alerts,
        circuits_to_examine=circuits_count,
        document_inconsistencies=doc_inconsistencies,
        recent_investigations=recent_list
    )

# 2. Investigations CRUD
@router.post("/investigations", response_model=InvestigationResponse, tags=["Investigations"])
def create_investigation(payload: InvestigationCreate, db: Session = Depends(get_db)):
    inv = Investigation(
        title=payload.title,
        description=payload.description,
        status="CREATED"
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)

    log = AuditLog(
        investigation_id=inv.id,
        action="INVESTIGATION_CREATED",
        details={"title": inv.title}
    )
    db.add(log)
    db.commit()

    return InvestigationResponse(
        id=inv.id,
        title=inv.title,
        description=inv.description,
        status=inv.status,
        overall_risk_score=inv.overall_risk_score,
        risk_level=inv.risk_level,
        requires_human_review=inv.requires_human_review,
        created_at=inv.created_at,
        updated_at=inv.updated_at,
        transaction_count=0,
        evidence_count=0,
        anomaly_count=0
    )

@router.get("/investigations", response_model=List[InvestigationResponse], tags=["Investigations"])
def list_investigations(db: Session = Depends(get_db)):
    invs = db.query(Investigation).order_by(Investigation.created_at.desc()).all()
    results = []
    for inv in invs:
        t_count = db.query(Transaction).filter(Transaction.investigation_id == inv.id).count()
        e_count = db.query(Evidence).filter(Evidence.investigation_id == inv.id).count()
        a_count = db.query(Anomaly).filter(Anomaly.investigation_id == inv.id).count()
        results.append(InvestigationResponse(
            id=inv.id,
            title=inv.title,
            description=inv.description,
            status=inv.status,
            overall_risk_score=inv.overall_risk_score,
            risk_level=inv.risk_level or "UNKNOWN",
            requires_human_review=inv.requires_human_review,
            created_at=inv.created_at,
            updated_at=inv.updated_at,
            transaction_count=t_count,
            evidence_count=e_count,
            anomaly_count=a_count
        ))
    return results

@router.get("/investigations/{id}", response_model=InvestigationResponse, tags=["Investigations"])
def get_investigation(id: str, db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation non trouvée")
    t_count = db.query(Transaction).filter(Transaction.investigation_id == inv.id).count()
    e_count = db.query(Evidence).filter(Evidence.investigation_id == inv.id).count()
    a_count = db.query(Anomaly).filter(Anomaly.investigation_id == inv.id).count()
    return InvestigationResponse(
        id=inv.id,
        title=inv.title,
        description=inv.description,
        status=inv.status,
        analyst_notes=inv.analyst_notes,
        closure_reason=inv.closure_reason,
        overall_risk_score=inv.overall_risk_score,
        risk_level=inv.risk_level or "UNKNOWN",
        requires_human_review=inv.requires_human_review,
        created_at=inv.created_at,
        updated_at=inv.updated_at,
        transaction_count=t_count,
        evidence_count=e_count,
        anomaly_count=a_count
    )

@router.patch("/investigations/{id}", response_model=InvestigationResponse, tags=["Investigations"])
def update_investigation(id: str, payload: InvestigationUpdate, db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation non trouvée")
    
    if payload.title is not None:
        inv.title = payload.title
    if payload.description is not None:
        inv.description = payload.description
    if payload.status is not None:
        inv.status = payload.status
    if payload.analyst_notes is not None:
        inv.analyst_notes = payload.analyst_notes
    if payload.closure_reason is not None:
        inv.closure_reason = payload.closure_reason
        
    inv.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(inv)
    
    t_count = db.query(Transaction).filter(Transaction.investigation_id == inv.id).count()
    e_count = db.query(Evidence).filter(Evidence.investigation_id == inv.id).count()
    a_count = db.query(Anomaly).filter(Anomaly.investigation_id == inv.id).count()
    return InvestigationResponse(
        id=inv.id,
        title=inv.title,
        description=inv.description,
        status=inv.status,
        analyst_notes=inv.analyst_notes,
        closure_reason=inv.closure_reason,
        overall_risk_score=inv.overall_risk_score,
        risk_level=inv.risk_level or "UNKNOWN",
        requires_human_review=inv.requires_human_review,
        created_at=inv.created_at,
        updated_at=inv.updated_at,
        transaction_count=t_count,
        evidence_count=e_count,
        anomaly_count=a_count
    )

# 3. Transaction Import CSV
@router.post("/investigations/{id}/transactions/import", response_model=TransactionImportResponse, tags=["Transactions"])
async def import_transactions(id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation introuvable")

    try:
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Erreur de lecture du fichier CSV: {str(e)}")

    # Column mapping & normalization
    required_cols = ["sender_account", "receiver_account", "amount"]
    for col in required_cols:
        if col not in df.columns:
            raise HTTPException(status_code=400, detail=f"Colonne obligatoire manquante dans le CSV: {col}")

    # Clean existing transactions for this investigation
    db.query(Transaction).filter(Transaction.investigation_id == id).delete()

    created_txs = []
    account_set = set()
    total_amount = 0.0

    for idx, row in df.iterrows():
        tx_ref = str(row.get("transaction_id", f"TXN-{idx+1:05d}"))
        snd = str(row["sender_account"]).strip()
        rcv = str(row["receiver_account"]).strip()
        amount = float(row["amount"])
        total_amount += amount

        account_set.add(snd)
        account_set.add(rcv)

        raw_ts = row.get("timestamp")
        try:
            ts = pd.to_datetime(raw_ts).to_pydatetime() if pd.notna(raw_ts) else datetime.utcnow()
        except Exception:
            ts = datetime.utcnow()

        tx = Transaction(
            investigation_id=id,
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
        created_txs.append(tx)

    db.bulk_save_objects(created_txs)
    inv.status = "IMPORTED"
    db.commit()

    earliest = df["timestamp"].min() if "timestamp" in df.columns else None
    latest = df["timestamp"].max() if "timestamp" in df.columns else None

    return TransactionImportResponse(
        total_imported=len(created_txs),
        total_accounts=len(account_set),
        earliest_date=str(earliest) if pd.notna(earliest) else None,
        latest_date=str(latest) if pd.notna(latest) else None,
        total_amount=round(total_amount, 2),
        currency="XOF"
    )

# 4. Graph Data for Cytoscape.js
@router.get("/investigations/{id}/graph", response_model=GraphDataResponse, tags=["TrustGraph"])
def get_investigation_graph(id: str, db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation introuvable")

    txs = db.query(Transaction).filter(Transaction.investigation_id == id).all()
    if not txs:
        return GraphDataResponse(nodes=[], edges=[], stats={"total_nodes": 0, "total_edges": 0})

    # Query anomalies for accounts
    anomalies = db.query(Anomaly).filter(Anomaly.investigation_id == id).all()
    flagged_accounts = {a.target_id: a for a in anomalies if a.target_type == "ACCOUNT"}

    nodes_dict = {}
    edges = []

    for tx in txs:
        s = tx.sender_account
        r = tx.receiver_account
        amt = float(tx.amount)

        if s not in nodes_dict:
            anom = flagged_accounts.get(s)
            nodes_dict[s] = {
                "id": s,
                "label": s,
                "in_degree": 0,
                "out_degree": 0,
                "in_amount": 0.0,
                "out_amount": 0.0,
                "anomaly_score": anom.score if anom else 0.0,
                "is_suspicious": anom is not None,
                "flag_reason": anom.explanation if anom else None
            }
        if r not in nodes_dict:
            anom = flagged_accounts.get(r)
            nodes_dict[r] = {
                "id": r,
                "label": r,
                "in_degree": 0,
                "out_degree": 0,
                "in_amount": 0.0,
                "out_amount": 0.0,
                "anomaly_score": anom.score if anom else 0.0,
                "is_suspicious": anom is not None,
                "flag_reason": anom.explanation if anom else None
            }

        nodes_dict[s]["out_degree"] += 1
        nodes_dict[s]["out_amount"] += amt
        nodes_dict[r]["in_degree"] += 1
        nodes_dict[r]["in_amount"] += amt

        edges.append({
            "id": tx.id,
            "source": s,
            "target": r,
            "amount": amt,
            "currency": tx.currency or "XOF",
            "timestamp": tx.timestamp.isoformat(),
            "is_anomaly": tx.is_anomaly,
            "anomaly_type": tx.anomaly_type
        })

    return GraphDataResponse(
        nodes=list(nodes_dict.values()),
        edges=edges,
        stats={
            "total_nodes": len(nodes_dict),
            "total_edges": len(edges),
            "suspicious_nodes": sum(1 for n in nodes_dict.values() if n["is_suspicious"])
        }
    )

# 5. Evidences Upload & OCR
@router.post("/investigations/{id}/evidences", tags=["KpayoTrace"])
async def upload_evidence(id: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation introuvable")

    inv_upload_dir = os.path.join(settings.UPLOAD_DIR, id)
    os.makedirs(inv_upload_dir, exist_ok=True)
    file_path = os.path.join(inv_upload_dir, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size = os.path.getsize(file_path)

    # Run OCR & entity extraction
    kpayo = KpayoTraceAnalyzer()
    # Get current transactions dataframe for live matching
    txs = db.query(Transaction).filter(Transaction.investigation_id == id).all()
    tx_df = pd.DataFrame([{
        "transaction_id": t.transaction_ref,
        "sender_account": t.sender_account,
        "receiver_account": t.receiver_account,
        "amount": float(t.amount),
        "timestamp": t.timestamp.isoformat()
    } for t in txs]) if txs else pd.DataFrame()

    # Retrieve existing evidences to detect duplicate receipts (P0)
    existing_evs = db.query(Evidence).filter(Evidence.investigation_id == id).all()
    existing_ev_list = [{
        "filename": e.filename,
        "extracted_data": e.ocr_extracted_data
    } for e in existing_evs]

    analysis = kpayo.analyze_document(file_path, tx_df, existing_ev_list)

    evidence = Evidence(
        investigation_id=id,
        filename=file.filename,
        file_path=file_path,
        file_type=file.content_type or "application/octet-stream",
        file_size=file_size,
        ocr_raw_text=analysis["raw_text"],
        ocr_extracted_data=analysis["extracted_data"],
        ocr_confidence=analysis["ocr_confidence"],
        match_status=analysis["match_status"],
        divergent_fields=analysis["divergent_fields"],
        match_score=analysis["evidence_score"]
    )
    db.add(evidence)
    db.commit()
    db.refresh(evidence)

    return {
        "id": evidence.id,
        "filename": evidence.filename,
        "file_path": evidence.file_path,
        "match_status": evidence.match_status,
        "match_score": evidence.match_score,
        "ocr_confidence": evidence.ocr_confidence,
        "extracted_data": evidence.ocr_extracted_data,
        "divergent_fields": evidence.divergent_fields,
        "explanation": analysis["explanation"]
    }

# 6. Analyze Investigation (TrustGraph + KpayoTrace + Correlation Engine)
@router.post("/investigations/{id}/analyze", tags=["Analysis"])
def analyze_investigation(id: str, db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation introuvable")

    txs = db.query(Transaction).filter(Transaction.investigation_id == id).all()
    if not txs:
        raise HTTPException(status_code=400, detail="Aucune transaction importée pour cette investigation.")

    # 1. Prepare transactions DataFrame
    tx_df = pd.DataFrame([{
        "transaction_id": t.transaction_ref,
        "sender_account": t.sender_account,
        "receiver_account": t.receiver_account,
        "amount": float(t.amount),
        "timestamp": t.timestamp.isoformat(),
        "channel": t.channel,
        "fee": float(t.fee or 0.0),
        "is_anomaly": 1 if t.is_anomaly else 0,
        "anomaly_type": t.anomaly_type or "NONE"
    } for t in txs])

    # 2. Run TrustGraph Analyzer
    graph_analyzer = TrustGraphAnalyzer(tx_df)
    graph_results = graph_analyzer.run_analysis()

    # 3. Retrieve or run KpayoTrace on evidences
    evidences = db.query(Evidence).filter(Evidence.investigation_id == id).all()
    evidence_results = []
    kpayo = KpayoTraceAnalyzer()

    for ev in evidences:
        ev_analysis = kpayo.analyze_document(ev.file_path, tx_df)
        ev.ocr_raw_text = ev_analysis["raw_text"]
        ev.ocr_extracted_data = ev_analysis["extracted_data"]
        ev.match_status = ev_analysis["match_status"]
        ev.divergent_fields = ev_analysis["divergent_fields"]
        ev.match_score = ev_analysis["evidence_score"]
        evidence_results.append(ev_analysis)

    # 4. Correlation Engine Fusion
    engine = CorrelationEngine()
    correlation_results = engine.correlate(graph_results, evidence_results)

    # 5. Clear old anomalies & update database records
    db.query(Anomaly).filter(Anomaly.investigation_id == id).delete()
    db.query(ModelRun).filter(ModelRun.investigation_id == id).delete()

    created_anomalies = []
    for ano in graph_results.get("anomalies", []):
        a = Anomaly(
            investigation_id=id,
            target_type=ano["target_type"],
            target_id=ano["target_id"],
            source_engine=ano["source_engine"],
            anomaly_type=ano["anomaly_type"],
            severity=ano["severity"],
            score=ano["score"],
            explanation=ano["explanation"],
            evidence_details=ano.get("evidence_details")
        )
        created_anomalies.append(a)

    for ev_res in evidence_results:
        if ev_res.get("match_status") in ["DIVERGENT", "NOT_VERIFIABLE"]:
            a = Anomaly(
                investigation_id=id,
                target_type="EVIDENCE",
                target_id=ev_res.get("file_name", "UNKNOWN"),
                source_engine="KPAYOTRACE",
                anomaly_type="DOCUMENT_INCONSISTENCY",
                severity="CRITICAL" if ev_res.get("match_status") == "DIVERGENT" else "HIGH",
                score=float(ev_res.get("evidence_score", 80.0)),
                explanation=ev_res.get("explanation", "Incohérence documentaire détectée."),
                evidence_details={"divergent_fields": ev_res.get("divergent_fields")}
            )
            created_anomalies.append(a)

    db.bulk_save_objects(created_anomalies)

    # Record Model Runs
    for m in graph_results.get("models_executed", []):
        mr = ModelRun(
            investigation_id=id,
            model_name=m["model_name"],
            device_used=m.get("device", "CPU"),
            training_time_ms=m.get("training_time_ms", 0.0),
            inference_time_ms=m.get("inference_time_ms", 0.0),
            metrics={"final_loss": m.get("final_loss"), "detected_anomalies": m.get("detected_anomalies")}
        )
        db.add(mr)

    # Update Investigation metadata
    inv.overall_risk_score = correlation_results["risk_score"]
    inv.risk_level = correlation_results["risk_level"]
    inv.requires_human_review = True
    inv.status = "ANALYZED"
    inv.updated_at = datetime.utcnow()

    db.commit()

    return {
        "investigation_id": id,
        "status": inv.status,
        "overall_risk_score": correlation_results["risk_score"],
        "risk_level": correlation_results["risk_level"],
        "graph_score": correlation_results["graph_score"],
        "evidence_score": correlation_results["evidence_score"],
        "requires_human_review": True,
        "graph_findings": correlation_results["graph_findings"],
        "evidence_findings": correlation_results["evidence_findings"],
        "explanations": correlation_results["explanations"],
        "anomalies": [
            {
                "target_type": a.target_type,
                "target_id": a.target_id,
                "source_engine": a.source_engine,
                "anomaly_type": a.anomaly_type,
                "severity": a.severity,
                "score": a.score,
                "explanation": a.explanation,
                "evidence_details": a.evidence_details
            } for a in created_anomalies
        ],
        "model_performance": graph_results.get("models_executed", []),
        "device_used": graph_results.get("hardware_info", {}).get("device_name", "CPU")
    }

# 7. Get Investigation Results
@router.get("/investigations/{id}/results", tags=["Analysis"])
def get_investigation_results(id: str, db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation introuvable")

    anomalies = db.query(Anomaly).filter(Anomaly.investigation_id == id).all()
    evidences = db.query(Evidence).filter(Evidence.investigation_id == id).all()
    models = db.query(ModelRun).filter(ModelRun.investigation_id == id).all()

    # Reconstruct findings
    graph_anomalies = [a for a in anomalies if a.source_engine == "TRUSTGRAPH"]
    doc_anomalies = [a for a in anomalies if a.source_engine == "KPAYOTRACE"]

    return {
        "investigation_id": id,
        "title": inv.title,
        "status": inv.status,
        "overall_risk_score": inv.overall_risk_score or 0.0,
        "risk_level": inv.risk_level or "UNKNOWN",
        "requires_human_review": inv.requires_human_review,
        "anomalies": [
            {
                "target_type": a.target_type,
                "target_id": a.target_id,
                "source_engine": a.source_engine,
                "anomaly_type": a.anomaly_type,
                "severity": a.severity,
                "score": a.score,
                "explanation": a.explanation,
                "evidence_details": a.evidence_details
            } for a in anomalies
        ],
        "evidence_summary": [
            {
                "id": ev.id,
                "filename": ev.filename,
                "match_status": ev.match_status,
                "match_score": ev.match_score,
                "ocr_confidence": ev.ocr_confidence,
                "divergent_fields": ev.divergent_fields,
                "extracted_data": ev.ocr_extracted_data
            } for ev in evidences
        ],
        "models": [
            {
                "model_name": m.model_name,
                "device_used": m.device_used,
                "training_time_ms": m.training_time_ms,
                "inference_time_ms": m.inference_time_ms,
                "metrics": m.metrics
            } for m in models
        ]
    }

# 8. Timeline & Chronology
@router.get("/investigations/{id}/timeline", response_model=TimelineResponse, tags=["Analysis"])
def get_timeline(id: str, db: Session = Depends(get_db)):
    txs = db.query(Transaction).filter(Transaction.investigation_id == id).order_by(Transaction.timestamp.asc()).all()
    events = []
    for t in txs:
        events.append({
            "id": t.id,
            "timestamp": t.timestamp.isoformat(),
            "event_type": "TRANSACTION",
            "source": f"{t.sender_account} -> {t.receiver_account}",
            "description": f"Transfert de {float(t.amount):,.0f} {t.currency} via {t.channel}" + (f" ({t.anomaly_type})" if t.is_anomaly else ""),
            "amount": float(t.amount),
            "currency": t.currency,
            "is_suspicious": t.is_anomaly,
            "related_id": t.transaction_ref
        })
    return TimelineResponse(events=events, total_events=len(events))

@router.get("/investigations/{id}/chronology", response_model=List[ChronologyItem], tags=["Financial Story"])
def get_financial_chronology(
    id: str, 
    account: Optional[str] = Query(None, description="Filtrer par compte"),
    start_date: Optional[str] = Query(None, description="Date de début YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="Date de fin YYYY-MM-DD"),
    db: Session = Depends(get_db)
):
    """Returns chronologically ordered transactions with verification status and sender/receiver details."""
    txs = db.query(Transaction).filter(Transaction.investigation_id == id).all()
    if not txs:
        return []
    
    df = pd.DataFrame([{
        "transaction_id": t.transaction_ref,
        "transaction_ref": t.transaction_ref,
        "sender_account": t.sender_account,
        "receiver_account": t.receiver_account,
        "amount": float(t.amount),
        "currency": t.currency,
        "timestamp": t.timestamp,
        "channel": t.channel,
        "status": t.status,
        "is_funds_blocked": getattr(t, "is_funds_blocked", False) or False,
        "block_reason": getattr(t, "block_reason", None),
        "blocked_at": t.blocked_at.isoformat() if getattr(t, "blocked_at", None) else None,
        "blocked_by": getattr(t, "blocked_by", None),
        "is_anomaly": 1 if t.is_anomaly else 0,
        "anomaly_type": t.anomaly_type
    } for t in txs])
    
    anomalies = db.query(Anomaly).filter(Anomaly.investigation_id == id).all()
    anomalies_list = [{
        "target_id": a.target_id,
        "anomaly_type": a.anomaly_type,
        "severity": a.severity,
        "source_engine": a.source_engine
    } for a in anomalies]
    
    story_engine = FinancialStoryEngine(df, anomalies_list)
    return story_engine.get_chronology(account_filter=account, start_date=start_date, end_date=end_date)

@router.get("/investigations/{id}/story/account/{account_id}", response_model=AccountStoryResponse, tags=["Financial Story"])
def get_account_story(id: str, account_id: str, db: Session = Depends(get_db)):
    """Traces funds flow, intermediate status, in/out paths and narrative for a specific account."""
    txs = db.query(Transaction).filter(Transaction.investigation_id == id).all()
    if not txs:
        raise HTTPException(status_code=404, detail="Aucune transaction pour cette investigation")
    
    df = pd.DataFrame([{
        "transaction_id": t.transaction_ref,
        "transaction_ref": t.transaction_ref,
        "sender_account": t.sender_account,
        "receiver_account": t.receiver_account,
        "amount": float(t.amount),
        "currency": t.currency,
        "timestamp": t.timestamp,
        "channel": t.channel,
        "status": t.status,
        "is_funds_blocked": getattr(t, "is_funds_blocked", False) or False,
        "block_reason": getattr(t, "block_reason", None),
        "blocked_at": t.blocked_at.isoformat() if getattr(t, "blocked_at", None) else None,
        "blocked_by": getattr(t, "blocked_by", None),
        "is_anomaly": 1 if t.is_anomaly else 0,
        "anomaly_type": t.anomaly_type
    } for t in txs])
    
    anomalies = db.query(Anomaly).filter(Anomaly.investigation_id == id).all()
    anomalies_list = [{
        "target_id": a.target_id,
        "anomaly_type": a.anomaly_type,
        "severity": a.severity,
        "score": a.score,
        "explanation": a.explanation,
        "source_engine": a.source_engine
    } for a in anomalies]
    
    story_engine = FinancialStoryEngine(df, anomalies_list)
    story = story_engine.trace_account_story(account_id)
    if not story.get("found"):
        raise HTTPException(status_code=404, detail=f"Compte {account_id} introuvable")
    return story

@router.get("/investigations/{id}/story/transaction/{tx_ref}", tags=["Financial Story"])
def get_transaction_story(id: str, tx_ref: str, db: Session = Depends(get_db)):
    """Traces antecedent origin and subsequent destinations for a specific transaction."""
    txs = db.query(Transaction).filter(Transaction.investigation_id == id).all()
    if not txs:
        raise HTTPException(status_code=404, detail="Aucune transaction pour cette investigation")
        
    df = pd.DataFrame([{
        "transaction_id": t.transaction_ref,
        "transaction_ref": t.transaction_ref,
        "sender_account": t.sender_account,
        "receiver_account": t.receiver_account,
        "amount": float(t.amount),
        "currency": t.currency,
        "timestamp": t.timestamp,
        "channel": t.channel,
        "status": t.status,
        "is_funds_blocked": getattr(t, "is_funds_blocked", False) or False,
        "block_reason": getattr(t, "block_reason", None),
        "blocked_at": t.blocked_at.isoformat() if getattr(t, "blocked_at", None) else None,
        "blocked_by": getattr(t, "blocked_by", None),
        "is_anomaly": 1 if t.is_anomaly else 0,
        "anomaly_type": t.anomaly_type
    } for t in txs])
    
    story_engine = FinancialStoryEngine(df)
    res = story_engine.trace_transaction_story(tx_ref)
    if not res.get("found"):
        raise HTTPException(status_code=404, detail=res.get("message"))
    return res

@router.post("/investigations/{id}/transactions/{tx_ref}/block-funds", response_model=BlockFundsResponse, tags=["Transactions"])
def toggle_block_funds(
    id: str, 
    tx_ref: str, 
    payload: BlockFundsRequest, 
    db: Session = Depends(get_db)
):
    """
    Action de gel conservatoire préventif des fonds d'une transaction suspecte.
    Permet à l'analyste de bloquer ou débloquer les fonds en motivant sa décision.
    """
    tx = db.query(Transaction).filter(
        Transaction.investigation_id == id,
        (Transaction.transaction_ref == tx_ref) | (Transaction.id == tx_ref)
    ).first()
    
    if not tx:
        raise HTTPException(status_code=404, detail=f"Transaction {tx_ref} introuvable dans ce dossier")

    if payload.block:
        tx.is_funds_blocked = True
        tx.status = "BLOCKED"
        tx.block_reason = payload.reason or "Gel conservatoire préventif (Suspicion de fraude)"
        tx.blocked_at = datetime.utcnow()
        tx.blocked_by = payload.blocked_by or "Analyste Conformité"
        action_msg = f"Fonds gelés à titre conservatoire pour {float(tx.amount):,.2f} {tx.currency}"
    else:
        tx.is_funds_blocked = False
        tx.status = "COMPLETED"
        tx.block_reason = None
        tx.blocked_at = None
        tx.blocked_by = None
        action_msg = f"Levée du gel des fonds pour {float(tx.amount):,.2f} {tx.currency}"

    # Log in audit trail
    log = AuditLog(
        investigation_id=id,
        action="FUNDS_BLOCKED" if payload.block else "FUNDS_UNBLOCKED",
        actor=payload.blocked_by or "analyst",
        details={
            "transaction_ref": tx.transaction_ref,
            "amount": float(tx.amount),
            "currency": tx.currency,
            "reason": tx.block_reason
        }
    )
    db.add(log)
    db.commit()
    db.refresh(tx)

    return BlockFundsResponse(
        success=True,
        transaction_ref=tx.transaction_ref,
        is_funds_blocked=tx.is_funds_blocked,
        status=tx.status,
        block_reason=tx.block_reason,
        blocked_at=tx.blocked_at.isoformat() if tx.blocked_at else None,
        blocked_by=tx.blocked_by,
        message=action_msg
    )

# 9. PDF Report Generation & Download
@router.get("/investigations/{id}/report", tags=["Reports"])
def generate_and_download_report(id: str, db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation introuvable")

    anomalies = db.query(Anomaly).filter(Anomaly.investigation_id == id).all()
    evidences = db.query(Evidence).filter(Evidence.investigation_id == id).all()

    inv_data = {
        "id": inv.id,
        "title": inv.title,
        "description": inv.description,
        "status": inv.status,
        "analyst_notes": inv.analyst_notes,
        "overall_risk_score": inv.overall_risk_score or 0.0,
        "risk_level": inv.risk_level or "LOW",
        "graph_score": inv.overall_risk_score or 0.0,
        "evidence_score": 75.0 if evidences else 0.0,
        "graph_findings": {
            "suspicious_accounts": len([a for a in anomalies if a.target_type == "ACCOUNT"]),
            "suspicious_patterns": len(anomalies)
        },
        "evidence_findings": {
            "matched": len([e for e in evidences if e.match_status == "MATCHED"]),
            "inconsistent": len([e for e in evidences if e.match_status in ["DIVERGENT", "NOT_VERIFIABLE"]])
        },
        "explanations": [a.explanation for a in anomalies if a.severity in ["CRITICAL", "HIGH"]],
        "anomalies": [
            {
                "target_type": a.target_type,
                "target_id": a.target_id,
                "severity": a.severity,
                "anomaly_type": a.anomaly_type,
                "explanation": a.explanation
            } for a in anomalies
        ]
    }

    generator = InvestigationReportGenerator(inv_data)
    pdf_path = generator.generate()

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=generator.filename
    )
