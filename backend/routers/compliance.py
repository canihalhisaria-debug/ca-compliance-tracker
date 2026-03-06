from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Client, ComplianceItem, User
from ..schemas import ComplianceUpdate

router = APIRouter(prefix="/api/compliance", tags=["compliance"])


@router.put("/{client_id}/{compliance_type}")
def update_compliance(
    client_id: int,
    compliance_type: str,
    payload: ComplianceUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    compliance_type = compliance_type.upper()
    if compliance_type not in ["GST", "ITR", "TDS", "ROC"]:
        raise HTTPException(status_code=400, detail="Invalid compliance type")

    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    item = (
        db.query(ComplianceItem)
        .filter(ComplianceItem.client_id == client_id, ComplianceItem.compliance_type == compliance_type)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Compliance item not found")

    item.status = payload.status
    item.due_date = payload.due_date
    item.completed_date = payload.completed_date
    item.remarks = payload.remarks

    if item.status == "Completed" and not item.completed_date:
        item.completed_date = date.today()

    db.commit()

    return {
        "message": "Compliance updated",
        "client_id": client_id,
        "compliance_type": compliance_type,
    }
