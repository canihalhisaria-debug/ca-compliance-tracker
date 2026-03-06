from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import ComplianceItem, User
from ..schemas import ReminderOut, ReminderSummary

router = APIRouter(prefix="/api/reminders", tags=["reminders"])


def to_reminder(item: ComplianceItem) -> ReminderOut:
    status = item.status
    if status not in ["Completed", "Not Applicable"] and item.due_date and item.due_date < date.today():
        status = "Overdue"
    return ReminderOut(
        client_id=item.client_id,
        client_name=item.client.client_name,
        compliance_type=item.compliance_type,
        due_date=item.due_date,
        status=status,
        assigned_staff=item.client.assigned_staff,
        remarks=item.remarks,
    )


@router.get("", response_model=ReminderSummary)
def get_reminders(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    today = date.today()
    plus3 = today + timedelta(days=3)
    plus7 = today + timedelta(days=7)

    items = db.query(ComplianceItem).filter(ComplianceItem.due_date.is_not(None)).all()

    overdue, due3, due7 = [], [], []
    for item in items:
        if item.status == "Completed" or item.status == "Not Applicable":
            continue
        if item.due_date < today:
            overdue.append(to_reminder(item))
        elif today <= item.due_date <= plus3:
            due3.append(to_reminder(item))
        elif today <= item.due_date <= plus7:
            due7.append(to_reminder(item))

    overdue.sort(key=lambda x: x.due_date)
    due3.sort(key=lambda x: x.due_date)
    due7.sort(key=lambda x: x.due_date)

    return ReminderSummary(overdue=overdue, due_next_3_days=due3, due_next_7_days=due7)
