from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class LicenseSchema(BaseModel):
    """
    Standardized schema for license management and validation.
    """

    id: Optional[int] = Field(None, description="Primary key")
    machine_id: str = Field(
        ..., example="HWID-8F2A-99B1-XXXX", description="Unique hardware identifier"
    )
    license_key: str = Field(..., description="Encrypted license key string")
    product_code: str = Field(..., description="Target product mapping code")
    is_active: bool = Field(True, description="Activation status")
    expiry_date: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.now)

    class Config:
        from_attributes = True


class AgentTelemetrySchema(BaseModel):
    """
    Schema for capturing AI Agent interaction telemetry.
    """

    agent_id: str
    action: str
    resource_path: str
    timestamp: datetime = Field(default_factory=datetime.now)
    status_code: int
    latency_ms: float
    token_usage: Optional[int] = None
