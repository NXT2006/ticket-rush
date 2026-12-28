from datetime import datetime
from enum import StrEnum
from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Integer, String, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.base.base import Base

class SeatStatus(StrEnum):
    AVAILABLE = "AVAILABLE"
    HELD = "HELD"
    SOLD = "SOLD"

class Seat(Base):
    __tablename__ = "seats"
    __table_args__ = (
        UniqueConstraint("event_id", "section", "row_label", "seat_number"),
        CheckConstraint(
            "status != 'HELD' OR (held_by IS NOT NULL AND hold_expires_at IS NOT NULL)",
            name="held_seat_requires_holder_and_expiry",
        )
        )

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    section: Mapped[str] = mapped_column(String(50))
    row_label: Mapped[str] = mapped_column(String(20))
    seat_number: Mapped[str] = mapped_column(String(20))
    price_cents: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(
        SAEnum(
            SeatStatus,
            native_enum=False,
            create_constraint=True,
            length=20,
            name="seat_status",
        ),
        default=SeatStatus.AVAILABLE,
        index=True
    )
    held_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    hold_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )