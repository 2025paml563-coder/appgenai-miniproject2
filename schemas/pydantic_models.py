from enum import Enum
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator

class ExtractedEntity(BaseModel):
    sender_name: str = Field(..., description="Full name of the sender")
    recipient_name: str = Field(..., description="Name of recipient/beneficiary")
    transaction_amount: float = Field(..., ge=0.0)
    transaction_date: str = Field(..., pattern=r'^\d{4}-\d{2}-\d{2}$')

class ExtractedOutput(BaseModel):
    entities: ExtractedEntity
    reported_claim_type: Literal["unauthorized_access", "scam_inducement", "accidental_transfer", "other"]
    confidence_score: float = Field(ge=0.0, le=1.0)
    missing_fields: List[str]

class SeverityLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class RiskClassifierOutput(BaseModel):
    primary_fraud_vector: Literal["phishing", "social_engineering", "credential_stuffing", "authorized_user_scam", "unknown"]
    risk_severity: SeverityLevel
    anomaly_flags: List[str]
    suspicious_patterns_detected: bool
    confidence: float = Field(ge=0.0, le=1.0)

class PolicyValidatorOutput(BaseModel):
    reg_e_eligible: bool
    requires_immediate_escalation: bool
    escalation_reason: Optional[str] = None
    liability_assignment: Literal["bank_liable", "customer_liable", "split_liability"]
    policy_rationale: str = Field(min_length=20, max_length=500)

    @model_validator(mode="after")
    def validate_escalation_rules(self):
        if self.requires_immediate_escalation and not self.escalation_reason:
            raise ValueError("If immediate escalation is triggered, an escalation_reason must be provided.")
        return self

class SummarizerOutput(BaseModel):
    executive_summary: str = Field(..., min_length=50)
    actionable_next_steps: List[str]
    risk_remediation_recommendation: str
