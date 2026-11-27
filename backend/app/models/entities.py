import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Float, Integer, Boolean, DateTime,
    ForeignKey, Text, JSON, Numeric
)
from sqlalchemy.orm import relationship
from backend.app.database.session import Base

def gen_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    role = Column(String(50), default="investigator")
    created_at = Column(DateTime, default=datetime.utcnow)

class Investigation(Base):
    __tablename__ = "investigations"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="CREATED")  # CREATED, IMPORTED, ANALYZED, A_EXAMINER, EN_COURS, CLOTURE, TRANSMIS_EXAMEN, CLOSED
    analyst_notes = Column(Text, nullable=True)
    closure_reason = Column(Text, nullable=True)
    overall_risk_score = Column(Float, nullable=True)
    risk_level = Column(String(20), default="UNKNOWN")  # LOW, MEDIUM, HIGH, CRITICAL
    requires_human_review = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    transactions = relationship("Transaction", back_populates="investigation", cascade="all, delete-orphan")
    evidences = relationship("Evidence", back_populates="investigation", cascade="all, delete-orphan")
    anomalies = relationship("Anomaly", back_populates="investigation", cascade="all, delete-orphan")
    model_runs = relationship("ModelRun", back_populates="investigation", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="investigation", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="investigation", cascade="all, delete-orphan")

class Account(Base):
    __tablename__ = "accounts"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    account_number = Column(String(100), unique=True, nullable=False, index=True)
    holder_name = Column(String(255), nullable=True)
    operator = Column(String(50), nullable=True)
    country = Column(String(10), default="BJ")
    kyc_level = Column(String(50), default="TIER_1")
    risk_score = Column(Float, default=0.0)
    is_flagged = Column(Boolean, default=False)
    flag_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    transaction_ref = Column(String(100), nullable=False, index=True)
    sender_account = Column(String(100), nullable=False, index=True)
    receiver_account = Column(String(100), nullable=False, index=True)
    amount = Column(Numeric(18, 2), nullable=False)
    currency = Column(String(10), default="XOF")
    timestamp = Column(DateTime, nullable=False, index=True)
    channel = Column(String(50), default="MOBILE_APP")
    fee = Column(Numeric(18, 2), default=0.0)
    status = Column(String(50), default="COMPLETED")  # COMPLETED, BLOCKED, UNDER_REVIEW
    is_funds_blocked = Column(Boolean, default=False)
    block_reason = Column(Text, nullable=True)
    blocked_at = Column(DateTime, nullable=True)
    blocked_by = Column(String(100), nullable=True)
    is_anomaly = Column(Boolean, default=False)
    anomaly_type = Column(String(100), nullable=True)
    anomaly_score = Column(Float, default=0.0)
    raw_metadata = Column(JSON, nullable=True)

    investigation = relationship("Investigation", back_populates="transactions")
    evidences = relationship("TransactionEvidence", back_populates="transaction")

class Evidence(Base):
    __tablename__ = "evidences"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    file_type = Column(String(50), nullable=False)  # image/png, application/pdf
    file_size = Column(Integer, nullable=False)
    ocr_raw_text = Column(Text, nullable=True)
    ocr_extracted_data = Column(JSON, nullable=True)
    ocr_confidence = Column(Float, default=0.0)
    match_status = Column(String(50), default="PENDING")  # MATCHED, DIVERGENT, NOT_FOUND, UNVERIFIED
    divergent_fields = Column(JSON, nullable=True)
    match_score = Column(Float, default=0.0)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    investigation = relationship("Investigation", back_populates="evidences")
    transactions = relationship("TransactionEvidence", back_populates="evidence")

class TransactionEvidence(Base):
    __tablename__ = "transaction_evidences"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    transaction_id = Column(String(36), ForeignKey("transactions.id"), nullable=False)
    evidence_id = Column(String(36), ForeignKey("evidences.id"), nullable=False)
    match_type = Column(String(50), default="DIRECT_REF")
    details = Column(JSON, nullable=True)

    transaction = relationship("Transaction", back_populates="evidences")
    evidence = relationship("Evidence", back_populates="transactions")

class Anomaly(Base):
    __tablename__ = "anomalies"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    target_type = Column(String(50), nullable=False)  # ACCOUNT, TRANSACTION, SUBGRAPH
    target_id = Column(String(100), nullable=False)
    source_engine = Column(String(50), nullable=False)  # TRUSTGRAPH, KPAYOTRACE, CORRELATION
    anomaly_type = Column(String(100), nullable=False)  # SMURFING, FAN_IN, RAPID_DRAIN, CIRCULAR, MISMATCH
    severity = Column(String(20), default="HIGH")  # LOW, MEDIUM, HIGH, CRITICAL
    score = Column(Float, default=0.0)
    explanation = Column(Text, nullable=False)
    evidence_details = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    investigation = relationship("Investigation", back_populates="anomalies")

class ModelRun(Base):
    __tablename__ = "model_runs"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    model_name = Column(String(100), nullable=False)  # ISOLATION_FOREST, GNN_AUTOENCODER, KPAYO_OCR, CORRELATION
    device_used = Column(String(50), nullable=False)  # CPU, CUDA:0
    training_time_ms = Column(Float, default=0.0)
    inference_time_ms = Column(Float, default=0.0)
    parameters = Column(JSON, nullable=True)
    metrics = Column(JSON, nullable=True)
    executed_at = Column(DateTime, default=datetime.utcnow)

    investigation = relationship("Investigation", back_populates="model_runs")

class Report(Base):
    __tablename__ = "reports"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)
    summary = Column(Text, nullable=True)
    overall_score = Column(Float, nullable=False)
    generated_at = Column(DateTime, default=datetime.utcnow)

    investigation = relationship("Investigation", back_populates="reports")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String(36), primary_key=True, default=gen_uuid)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=True, index=True)
    action = Column(String(100), nullable=False)
    actor = Column(String(100), default="system")
    details = Column(JSON, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

    investigation = relationship("Investigation", back_populates="audit_logs")
