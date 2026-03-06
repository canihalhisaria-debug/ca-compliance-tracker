from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Client, ComplianceItem, User
from ..schemas import ClientCreate, ClientOut, ClientUpdate

router = APIRouter(prefix="/api/clients", tags=["clients"])
COMPLIANCE_TYPES = ["GST", "ITR", "TDS", "ROC"]


def normalize_status(item: ComplianceItem):
    if item.status == "Completed" or item.status == "Not Applicable":
        return item.status
    if item.due_date and item.due_date < date.today():
        return "Overdue"
    return item.status


def serialize_client(client: Client) -> ClientOut:
    comp_map = {}
    for item in client.compliance_items:
        comp_map[item.compliance_type] = {
            "id": item.id,
            "compliance_type": item.compliance_type,
            "status": normalize_status(item),
            "due_date": item.due_date,
            "completed_date": item.completed_date,
            "remarks": item.remarks,
        }

    return ClientOut(
        id=client.id,
        client_name=client.client_name,
        trade_name=client.trade_name,
        gstin=client.gstin,
        pan=client.pan,
        mobile=client.mobile,
        email=client.email,
        client_type=client.client_type,
        assigned_staff=client.assigned_staff,
        notes=client.notes,
        is_active=client.is_active,
        compliances=comp_map,
    )


@router.get("", response_model=list[ClientOut])
def list_clients(
    search: str | None = None,
    staff: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Client)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Client.client_name.ilike(pattern),
                Client.trade_name.ilike(pattern),
                Client.email.ilike(pattern),
                Client.gstin.ilike(pattern),
            )
        )
    if staff:
        query = query.filter(Client.assigned_staff == staff)

    clients = query.order_by(Client.client_name).all()

    if status:
        status = status.strip()
        filtered = []
        for client in clients:
            if any(normalize_status(c) == status for c in client.compliance_items):
                filtered.append(client)
        clients = filtered

    return [serialize_client(c) for c in clients]


@router.post("", response_model=ClientOut)
def create_client(payload: ClientCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    client = Client(**payload.model_dump(exclude={"compliances"}))
    db.add(client)
    db.flush()

    for compliance_type in COMPLIANCE_TYPES:
        info = payload.compliances[compliance_type]
        db.add(
            ComplianceItem(
                client_id=client.id,
                compliance_type=compliance_type,
                status=info.status,
                due_date=info.due_date,
                completed_date=info.completed_date,
                remarks=info.remarks,
            )
        )

    db.commit()
    db.refresh(client)
    return serialize_client(client)


@router.put("/{client_id}", response_model=ClientOut)
def update_client(client_id: int, payload: ClientUpdate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    for key, value in payload.model_dump(exclude={"compliances"}, exclude_unset=True).items():
        setattr(client, key, value)

    if payload.compliances:
        for compliance_type, info in payload.compliances.items():
            item = (
                db.query(ComplianceItem)
                .filter(
                    ComplianceItem.client_id == client.id,
                    ComplianceItem.compliance_type == compliance_type,
                )
                .first()
            )
            if item:
                item.status = info.status
                item.due_date = info.due_date
                item.completed_date = info.completed_date
                item.remarks = info.remarks

    db.commit()
    db.refresh(client)
    return serialize_client(client)


@router.delete("/{client_id}")
def delete_client(client_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    db.delete(client)
    db.commit()
    return {"message": "Client deleted"}
