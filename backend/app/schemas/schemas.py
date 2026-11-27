from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field

class InvestigationBase(BaseModel):
    title: str
    description: Optional[str] = None

class InvestigationCreate(InvestigationBase):
    pass

class InvestigationUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None  # A_EXAMINER, EN_COURS, CLOTURE, TRANSMIS_EXAMEN, ANALYZED
    analyst_notes: Optional[str] = None
    closure_reason: Optional[str] = None

class InvestigationResponse(InvestigationBase):
    id: str
    status: str
    analyst_notes: Optional[str] = None
    closure_reason: Optional[str] = None
    overall_risk_score: Optional[float] = None
    risk_level: str
    requires_human_review: bool
    created_at: datetime
    updated_at: datetime
    transaction_count: Optional[int] = 0
    evidence_count: Optional[int] = 0
    anomaly_count: Optional[int] = 0

    class Config:
        from_attributes = True

class DashboardOverviewResponse(BaseModel):
    total_transactions: int
    total_volume: float
    total_accounts: int
    total_alerts: int
    circuits_to_examine: int
    document_inconsistencies: int
    recent_investigations: List[Dict[str, Any]]

class StoryNode(BaseModel):
    id: str
    label: str
    is_target: bool = False
    role: str
    in_degree: int = 0
    out_degree: int = 0
    has_alerts: bool = False
    alerts_count: int = 0

class StoryEdge(BaseModel):
    id: str
    source: str
    target: str
    amount: float
    timestamp: str
    is_anomaly: bool = False

class AccountStoryResponse(BaseModel):
    account_id: str
    found: bool
    role: str
    role_description: str
    metrics: Dict[str, Any]
    inbound_transfers: List[Dict[str, Any]]
    outbound_transfers: List[Dict[str, Any]]
    subgraph: Dict[str, Any]
    anomalies: List[Dict[str, Any]]

class ChronologyItem(BaseModel):
    sequence_number: int
    transaction_id: Optional[str] = None
    transaction_ref: str
    timestamp: str
    sender_account: str
    receiver_account: str
    amount: float
    currency: str = "XOF"
    channel: str
    status: Optional[str] = "COMPLETED"
    verification_status: str
    anomaly_type: Optional[str] = None
    has_anomaly: bool = False
    is_funds_blocked: bool = False
    block_reason: Optional[str] = None
    blocked_at: Optional[str] = None
    blocked_by: Optional[str] = None

class BlockFundsRequest(BaseModel):
    block: bool = True
    reason: Optional[str] = "Gel conservatoire préventif pour suspicion de fraude financière"
    blocked_by: Optional[str] = "Analyste Conformité"

class BlockFundsResponse(BaseModel):
    success: bool
    transaction_ref: str
    is_funds_blocked: bool
    status: str
    block_reason: Optional[str] = None
    blocked_at: Optional[str] = None
    blocked_by: Optional[str] = None
    message: str

class TransactionImportResponse(BaseModel):
    total_imported: int
    total_accounts: int
    earliest_date: Optional[str]
    latest_date: Optional[str]
    total_amount: float
    currency: str = "XOF"

class GraphNode(BaseModel):
    id: str
    label: str
    holder_name: Optional[str] = None
    operator: Optional[str] = None
    country: Optional[str] = None
    in_degree: int = 0
    out_degree: int = 0
    in_amount: float = 0.0
    out_amount: float = 0.0
    anomaly_score: float = 0.0
    is_suspicious: bool = False
    flag_reason: Optional[str] = None

class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    amount: float
    currency: str = "XOF"
    timestamp: str
    is_anomaly: bool = False
    anomaly_type: Optional[str] = None

class GraphDataResponse(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    stats: Dict[str, Any]

class EvidenceItemResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    file_size: int
    match_status: str
    match_score: float
    ocr_confidence: float
    ocr_extracted_data: Optional[Dict[str, Any]] = None
    divergent_fields: Optional[List[Dict[str, Any]]] = None
    uploaded_at: datetime

    class Config:
        from_attributes = True

class AnomalyDetail(BaseModel):
    target_type: str
    target_id: str
    source_engine: str
    anomaly_type: str
    severity: str
    score: float
    explanation: str
    evidence_details: Optional[Dict[str, Any]] = None

class AnalysisResultResponse(BaseModel):
    investigation_id: str
    status: str
    overall_risk_score: float
    risk_level: str
    graph_score: float
    evidence_score: Optional[float] = None
    requires_human_review: bool = True
    graph_findings: Dict[str, Any]
    evidence_findings: Dict[str, Any]
    explanations: List[str]
    anomalies: List[AnomalyDetail]
    model_performance: List[Dict[str, Any]]
    device_used: str

class TimelineEvent(BaseModel):
    id: str
    timestamp: str
    event_type: str
    source: str
    description: str
    amount: Optional[float] = None
    currency: Optional[str] = "XOF"
    is_suspicious: bool = False
    related_id: str

class TimelineResponse(BaseModel):
    events: List[TimelineEvent]
    total_events: int

class SystemGpuResponse(BaseModel):
    cuda_available: bool
    device_type: str
    device_name: str
    device_count: int
    platform: str
    processor: str
    torch_version: str
    gpu_details: List[Dict[str, Any]]
    note: str
