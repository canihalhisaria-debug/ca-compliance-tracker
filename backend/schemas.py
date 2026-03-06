from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict

ComplianceStatus = Literal["Pending", "Completed", "Overdue", "Not Applicable"]
ComplianceType = Literal["GST", "ITR", "TDS", "ROC"]


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    username: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str


class ComplianceBase(BaseModel):
    status: ComplianceStatus
    due_date: Optional[date] = None
    completed_date: Optional[date] = None
    remarks: Optional[str] = None


class ComplianceUpdate(ComplianceBase):
    pass


class ComplianceOut(ComplianceBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    compliance_type: ComplianceType


class ClientBase(BaseModel):
    client_name: str
    trade_name: Optional[str] = None
    gstin: Optional[str] = None
    pan: Optional[str] = None
    mobile: Optional[str] = None
    email: Optional[str] = None
    client_type: Optional[str] = None
    assigned_staff: Optional[str] = None
    notes: Optional[str] = None
    is_active: bool = True


class ClientCreate(ClientBase):
    compliances: dict[ComplianceType, ComplianceBase]


class ClientUpdate(ClientBase):
    compliances: Optional[dict[ComplianceType, ComplianceBase]] = None


class ClientOut(ClientBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    compliances: dict[ComplianceType, ComplianceOut]


class DashboardSummary(BaseModel):
    total_clients: int
    gst_pending: int
    itr_pending: int
    tds_pending: int
    roc_pending: int
    overdue_count: int
    upcoming_due_dates: list[dict]


class ReminderOut(BaseModel):
    client_id: int
    client_name: str
    compliance_type: ComplianceType
    due_date: date
    status: ComplianceStatus
    assigned_staff: Optional[str] = None
    remarks: Optional[str] = None


class ReminderSummary(BaseModel):
    overdue: list[ReminderOut]
    due_next_3_days: list[ReminderOut]
    due_next_7_days: list[ReminderOut]
