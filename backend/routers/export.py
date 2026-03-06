import csv
import io
from datetime import date

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..database import get_db
from ..dependencies import get_current_user
from ..models import Client, User

router = APIRouter(prefix="/api/export", tags=["export"])


def resolved_status(item):
    if item.status in ["Completed", "Not Applicable"]:
        return item.status
    if item.due_date and item.due_date < date.today():
        return "Overdue"
    return item.status


@router.get("/clients.csv")
def export_clients(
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
        clients = [
            client
            for client in clients
            if any(resolved_status(item) == status for item in client.compliance_items)
        ]

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Client Name",
            "Trade Name",
            "GSTIN",
            "PAN",
            "Mobile",
            "Email",
            "Client Type",
            "Assigned Staff",
            "Active",
            "GST Status",
            "GST Due Date",
            "GST Completed Date",
            "GST Remarks",
            "ITR Status",
            "ITR Due Date",
            "ITR Completed Date",
            "ITR Remarks",
            "TDS Status",
            "TDS Due Date",
            "TDS Completed Date",
            "TDS Remarks",
            "ROC Status",
            "ROC Due Date",
            "ROC Completed Date",
            "ROC Remarks",
            "Notes",
        ]
    )

    for client in clients:
        compliance = {item.compliance_type: item for item in client.compliance_items}

        def c_val(c_type, field):
            item = compliance.get(c_type)
            if not item:
                return ""
            if field == "status":
                return resolved_status(item)
            return getattr(item, field) or ""

        writer.writerow(
            [
                client.client_name,
                client.trade_name or "",
                client.gstin or "",
                client.pan or "",
                client.mobile or "",
                client.email or "",
                client.client_type or "",
                client.assigned_staff or "",
                "Active" if client.is_active else "Inactive",
                c_val("GST", "status"),
                c_val("GST", "due_date"),
                c_val("GST", "completed_date"),
                c_val("GST", "remarks"),
                c_val("ITR", "status"),
                c_val("ITR", "due_date"),
                c_val("ITR", "completed_date"),
                c_val("ITR", "remarks"),
                c_val("TDS", "status"),
                c_val("TDS", "due_date"),
                c_val("TDS", "completed_date"),
                c_val("TDS", "remarks"),
                c_val("ROC", "status"),
                c_val("ROC", "due_date"),
                c_val("ROC", "completed_date"),
                c_val("ROC", "remarks"),
                client.notes or "",
            ]
        )

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=client-compliance-export.csv"},
    )
