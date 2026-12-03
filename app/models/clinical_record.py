from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ClinicalRecord(Base):

    __tablename__ = "clinical_records"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    record_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    patient_id: Mapped[int] = mapped_column(
        ForeignKey("patients.id"),
        nullable=False,
        index=True
    )

    doctor_id: Mapped[int] = mapped_column(
        ForeignKey("doctors.id"),
        nullable=False,
        index=True
    )

    record_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    chief_complaint: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    clinical_notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    diagnosis: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    treatment_plan: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    record_status: Mapped[str] = mapped_column(
        String(50),
        default="active",
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )