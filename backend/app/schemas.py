from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

# --- User ---
class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: int
    role: str
    is_active: bool
    license_number: Optional[str] = None
    clinic_name: Optional[str] = None
    signature_text: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    password: Optional[str] = None
    license_number: Optional[str] = None
    clinic_name: Optional[str] = None
    signature_text: Optional[str] = None

# --- Auth ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None

# --- Message ---
class MessageCreate(BaseModel):
    content: str
    doc_name: Optional[str] = None

class MessageResponse(BaseModel):
    id: int
    session_id: str
    role: str
    content: str
    domain: str
    doc_name: Optional[str] = None
    recommendation: Optional[str] = None  # JSON string
    created_at: datetime

    class Config:
        from_attributes = True

# --- Session ---
class ChatSessionCreate(BaseModel):
    title: Optional[str] = "New Conversation"

class ChatSessionResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: List[MessageResponse] = []

    class Config:
        from_attributes = True

class ChatSessionListResponse(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# --- Analytics ---
class AdminUserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str] = None
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

class AnalyticsSummary(BaseModel):
    total_users: int
    total_messages: int
    total_sessions: int
    average_response_time: float
    domain_counts: Dict[str, int]
    recent_activity: List[Dict[str, Any]]

# --- Prescription ---
class PrescriptionCreate(BaseModel):
    patient_name: str
    patient_age: int
    patient_gender: str
    vitals_bp: Optional[str] = None
    vitals_pulse: Optional[int] = None
    symptoms: str
    diagnosis: str
    medications: str # JSON-serialized list

class PrescriptionResponse(BaseModel):
    id: str
    user_id: int
    patient_name: str
    patient_age: int
    patient_gender: str
    vitals_bp: Optional[str] = None
    vitals_pulse: Optional[int] = None
    symptoms: str
    diagnosis: str
    medications: str
    created_at: datetime

    class Config:
        from_attributes = True
