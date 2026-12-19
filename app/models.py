from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
  pass


class User(Base):
  __tablename__ = "users"

  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str] = mapped_column(String(100), index=True)
  email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
  department: Mapped[str] = mapped_column(String(100), index=True)
  role: Mapped[str] = mapped_column(String(20), index=True, comment="Allowed values: 'requester', 'fulfiller'")
  team: Mapped[str | None] = mapped_column(String(100), index=True, comment="Support team name for fulfillers e.g. Network, Cloud, Desktop")


class Incident(Base):
  __tablename__ = "incidents"

  id: Mapped[int] = mapped_column(primary_key=True)
  ticket_number: Mapped[str] = mapped_column(String(20), unique=True, index=True, comment="Format: INC-1001")
  title: Mapped[str] = mapped_column(String(255))
  priority: Mapped[str] = mapped_column(String(10), index=True, comment="Allowed values: 'P1', 'P2', 'P3'")
  status: Mapped[str] = mapped_column(String(20), index=True, comment="Allowed values: 'open', 'in_progress', 'resolved', 'closed'")
  sla_breached: Mapped[bool] = mapped_column(Boolean, default=False, index=True)

  requester_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, comment="FK to users.id (person who reported the incident)")
  assigned_to_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True, comment="FK to users.id (fulfiller assigned to the incident)")

  # timestamps
  created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
  resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

  # orm relationships
  requester: Mapped["User"] = relationship(foreign_keys=[requester_id])
  assigned_to: Mapped["User | None"] = relationship(
      foreign_keys=[assigned_to_id]
  )


class ServiceRequest(Base):
  __tablename__ = "service_requests"

  id: Mapped[int] = mapped_column(primary_key=True)
  ticket_number: Mapped[str] = mapped_column(String(20), unique=True, index=True, comment="Format: SR-2001")
  title: Mapped[str] = mapped_column(String(255))
  catalog_item: Mapped[str] = mapped_column(String(100), index=True, comment="Values e.g. 'VPN Access', 'Laptop Replacement', 'Azure Role'")
  approval_status: Mapped[str] = mapped_column(String(20), index=True, default="pending", comment="Allowed values: 'pending', 'approved', 'rejected'")
  status: Mapped[str] = mapped_column(String(20), index=True, default="open", comment="Allowed values: 'open', 'in_progress', 'fulfilled'")

  requester_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, comment="FK to users.id (person who submitted the request)")
  assigned_to_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True, comment="FK to users.id (fulfiller handling the request)")

  # timestamps
  created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
  fulfilled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

  # orm relationships
  requester: Mapped["User"] = relationship(foreign_keys=[requester_id])
  assigned_to: Mapped["User | None"] = relationship(
      foreign_keys=[assigned_to_id]
  )