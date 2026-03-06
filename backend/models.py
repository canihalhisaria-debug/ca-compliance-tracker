from sqlalchemy import Boolean, Column, Date, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(128), nullable=False)
    role = Column(String(20), nullable=False, default="staff")


class Client(Base):
    __tablename__ = "clients"

    id = Column(Integer, primary_key=True, index=True)
    client_name = Column(String(120), nullable=False, index=True)
    trade_name = Column(String(120), nullable=True)
    gstin = Column(String(20), nullable=True)
    pan = Column(String(20), nullable=True)
    mobile = Column(String(20), nullable=True)
    email = Column(String(120), nullable=True)
    client_type = Column(String(80), nullable=True)
    assigned_staff = Column(String(80), nullable=True, index=True)
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)

    compliance_items = relationship(
        "ComplianceItem", back_populates="client", cascade="all, delete-orphan"
    )


class ComplianceItem(Base):
    __tablename__ = "compliance_items"
    __table_args__ = (UniqueConstraint("client_id", "compliance_type", name="uq_client_compliance"),)

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id", ondelete="CASCADE"), nullable=False)
    compliance_type = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False, default="Pending")
    due_date = Column(Date, nullable=True)
    completed_date = Column(Date, nullable=True)
    remarks = Column(Text, nullable=True)

    client = relationship("Client", back_populates="compliance_items")
