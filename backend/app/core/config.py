import os

class Settings:
    PROJECT_NAME: str = "FLUXORA AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./trusttrace.db")
    
    # Uploads & Storage
    UPLOAD_DIR: str = os.path.abspath(os.getenv("UPLOAD_DIR", "./uploads"))
    REPORTS_DIR: str = os.path.abspath(os.getenv("REPORTS_DIR", "./generated_reports"))
    
    # Correlation Engine Default Weights
    GRAPH_WEIGHT: float = float(os.getenv("GRAPH_WEIGHT", "0.55"))
    EVIDENCE_WEIGHT: float = float(os.getenv("EVIDENCE_WEIGHT", "0.45"))
    
    # CORS
    ALLOWED_ORIGINS: list = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ]

settings = Settings()
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.REPORTS_DIR, exist_ok=True)
