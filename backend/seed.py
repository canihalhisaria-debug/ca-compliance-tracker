from datetime import date, timedelta

from sqlalchemy.orm import Session

from .auth import hash_password
from .models import Client, ComplianceItem, User

COMPLIANCE_TYPES = ["GST", "ITR", "TDS", "ROC"]


def seed_data(db: Session) -> None:
    if not db.query(User).first():
        db.add_all(
            [
                User(username="admin", password_hash=hash_password("admin123"), role="admin"),
                User(username="staff1", password_hash=hash_password("staff123"), role="staff"),
            ]
        )

    if db.query(Client).first():
        db.commit()
        return

    today = date.today()
    sample_clients = [
        {
            "client_name": "Apex Manufacturing Pvt Ltd",
            "trade_name": "Apex",
            "gstin": "27AAECA1234F1Z5",
            "pan": "AAECA1234F",
            "mobile": "9876543210",
            "email": "accounts@apexmfg.in",
            "client_type": "Private Limited",
            "assigned_staff": "staff1",
            "notes": "Monthly GST returns and quarterly TDS.",
            "is_active": True,
        },
        {
            "client_name": "BlueWave Traders",
            "trade_name": "BlueWave",
            "gstin": "29AACCB5678M1Z2",
            "pan": "AACCB5678M",
            "mobile": "9988776655",
            "email": "finance@bluewave.in",
            "client_type": "Proprietorship",
            "assigned_staff": "staff1",
            "notes": "Needs follow-up for ITR documents.",
            "is_active": True,
        },
        {
            "client_name": "Crestline Services LLP",
            "trade_name": "Crestline",
            "gstin": "07AAKFC3333R1ZU",
            "pan": "AAKFC3333R",
            "mobile": "9123456780",
            "email": "ops@crestline.in",
            "client_type": "LLP",
            "assigned_staff": "admin",
            "notes": "ROC and annual ITR are critical.",
            "is_active": True,
        },
    ]

    status_map = [
        {
            "GST": ("Pending", today + timedelta(days=2), None, "GST due on 11th"),
            "ITR": ("Completed", today - timedelta(days=10), today - timedelta(days=12), "Filed"),
            "TDS": ("Pending", today + timedelta(days=5), None, "Awaiting bank challans"),
            "ROC": ("Not Applicable", None, None, "N/A this cycle"),
        },
        {
            "GST": ("Completed", today - timedelta(days=2), today - timedelta(days=1), "Filed with payment"),
            "ITR": ("Pending", today + timedelta(days=1), None, "Collect audited statements"),
            "TDS": ("Completed", today - timedelta(days=4), today - timedelta(days=3), "Q3 filing done"),
            "ROC": ("Pending", today + timedelta(days=7), None, "Board resolution pending"),
        },
        {
            "GST": ("Overdue", today - timedelta(days=3), None, "Client to share purchase register"),
            "ITR": ("Pending", today + timedelta(days=6), None, "Draft return ready"),
            "TDS": ("Overdue", today - timedelta(days=1), None, "Late fee risk"),
            "ROC": ("Pending", today + timedelta(days=3), None, "Need DSC renewal"),
        },
    ]

    for idx, client_data in enumerate(sample_clients):
        client = Client(**client_data)
        db.add(client)
        db.flush()
        for c_type in COMPLIANCE_TYPES:
            status, due_date, completed_date, remarks = status_map[idx][c_type]
            db.add(
                ComplianceItem(
                    client_id=client.id,
                    compliance_type=c_type,
                    status=status,
                    due_date=due_date,
                    completed_date=completed_date,
                    remarks=remarks,
                )
            )

    db.commit()
