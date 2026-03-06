from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Client, ComplianceItem, User
from ..schemas import DashboardSummary

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


def resolved_status(item: ComplianceItem) -> str:
    if item.status in ["Completed", "Not Applicable"]:
        return item.status
    if item.due_date and item.due_date < date.today():
        return "Overdue"
    return item.status


@router.get("/summary", response_model=DashboardSummary)
def get_summary(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    clients = db.query(Client).all()
    items = db.query(ComplianceItem).all()

    pending_counts = {"GST": 0, "ITR": 0, "TDS": 0, "ROC": 0}
    overdue_count = 0
    upcoming = []
    today = date.today()
    window = today + timedelta(days=7)

    for item in items:
        status = resolved_status(item)
        if status in ["Pending", "Overdue"]:
            pending_counts[item.compliance_type] += 1
        if status == "Overdue":
            overdue_count += 1
        if item.due_date and today <= item.due_date <= window and status != "Completed":
            upcoming.append(
                {
                    "client_name": item.client.client_name,
                    "compliance_type": item.compliance_type,
                    "due_date": item.due_date.isoformat(),
                    "status": status,
                }
            )

    upcoming.sort(key=lambda x: x["due_date"])

    return DashboardSummary(
        total_clients=len(clients),
        gst_pending=pending_counts["GST"],
        itr_pending=pending_counts["ITR"],
        tds_pending=pending_counts["TDS"],
        roc_pending=pending_counts["ROC"],
        overdue_count=overdue_count,
        upcoming_due_dates=upcoming,
    )
