"""Configuration management for the backend service."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration."""

    # API Configuration
    API_TITLE = "Loan Approval System - Microservice API"
    API_VERSION = "1.0.0"
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"

    # Anthropic Configuration
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    ANTHROPIC_MODEL_SPECIALIST = os.getenv("ANTHROPIC_MODEL_SPECIALIST", "global.anthropic.claude-sonnet-4-6")
    ANTHROPIC_MODEL_DECISION = os.getenv("ANTHROPIC_MODEL_DECISION", "global.anthropic.claude-opus-4-5-20251101-v1:0")

    # Database Configuration
    DATABASE_PATH = os.getenv("DATABASE_PATH", "./applications.json")
    STATE_DB_PATH = os.getenv("STATE_DB_PATH", "./application_states.json")

    # Service Configuration
    SERVICE_HOST = os.getenv("SERVICE_HOST", "127.0.0.1")
    SERVICE_PORT = int(os.getenv("SERVICE_PORT", 8000))

    # MCP Servers Configuration
    MCP_APPLICANT_DB_URL = os.getenv("MCP_APPLICANT_DB_URL", "http://localhost:8001")
    MCP_RISK_RULES_URL = os.getenv("MCP_RISK_RULES_URL", "http://localhost:8002")
    MCP_DECISION_SYNTHESIS_URL = os.getenv("MCP_DECISION_SYNTHESIS_URL", "http://localhost:8003")
    MCP_NOTIFICATION_URL = os.getenv("MCP_NOTIFICATION_URL", "http://localhost:8004")

    # Logging Configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    @classmethod
    def validate(cls):
        """Validate required configuration."""
        if not cls.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        return True


config = Config()
