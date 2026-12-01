import enum
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class UserRole(str, enum.Enum):
    STUDENT = "student"
    PROVIDER = "provider"
    ADMIN = "admin"


class FoodBatchStatus(str, enum.Enum):
    AVAILABLE = "available"
    EXHAUSTED = "exhausted"
    CLOSED = "closed"


class ReservationStatus(str, enum.Enum):
    RESERVED = "reserved"
    COLLECTED = "collected"
    EXPIRED = "expired"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    provided_batches: Mapped[list["FoodBatch"]] = relationship(
        back_populates="provider",
        lazy="raise",
        foreign_keys="FoodBatch.provider_id",
    )
    reservations: Mapped[list["Reservation"]] = relationship(
        back_populates="student",
        lazy="raise",
        foreign_keys="Reservation.student_id",
    )


class FoodBatch(Base):
    __tablename__ = "food_batches"
    __table_args__ = (
        CheckConstraint("quantity_total > 0", name="ck_food_batches_total_positive"),
        CheckConstraint(
            "quantity_available >= 0 AND quantity_available <= quantity_total",
            name="ck_food_batches_available_range",
        ),
        Index("ix_food_batches_status_pickup_end", "status", "pickup_end"),
        Index(
            "ix_batches_available_deadline",
            "pickup_end",
            postgresql_where=text("status = 'available'"),
        ),
        Index("ix_batches_provider_created", "provider_id", text("created_at DESC")),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    quantity_total: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity_available: Mapped[int] = mapped_column(Integer, nullable=False)
    unit: Mapped[str] = mapped_column(String(30), nullable=False, default="serving")
    pickup_location: Mapped[str] = mapped_column(String(255), nullable=False)
    pickup_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    pickup_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[FoodBatchStatus] = mapped_column(
        Enum(
            FoodBatchStatus,
            name="food_batch_status",
            values_callable=lambda enum_class: [item.value for item in enum_class],
        ),
        nullable=False,
        default=FoodBatchStatus.AVAILABLE,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    acting_as_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    provider: Mapped[User] = relationship(
        back_populates="provided_batches",
        lazy="raise",
        foreign_keys="FoodBatch.provider_id",
    )
    reservations: Mapped[list["Reservation"]] = relationship(
        back_populates="food_batch",
        cascade="all, delete-orphan",
        lazy="raise",
    )


class Reservation(Base):
    __tablename__ = "reservations"
    __table_args__ = (
        Index("ix_reservations_food_batch_id", "food_batch_id"),
        Index(
            "uq_reservation_student_batch",
            "student_id",
            "food_batch_id",
            unique=True,
        ),
        Index(
            "ix_reservations_student_reserved",
            "student_id",
            text("created_at DESC"),
        ),
        Index(
            "ix_reservations_status_reserved",
            "status",
            text("created_at DESC"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    food_batch_id: Mapped[int] = mapped_column(
        ForeignKey("food_batches.id", ondelete="CASCADE"), nullable=False
    )
    student_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    pickup_code: Mapped[str] = mapped_column(
        String(16), unique=True, nullable=False
    )
    status: Mapped[ReservationStatus] = mapped_column(
        Enum(
            ReservationStatus,
            name="reservation_status",
            values_callable=lambda enum_class: [item.value for item in enum_class],
        ),
        nullable=False,
        default=ReservationStatus.RESERVED,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    collected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_by_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    acting_as_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    food_batch: Mapped[FoodBatch] = relationship(
        back_populates="reservations",
        lazy="raise",
    )
    student: Mapped[User] = relationship(
        back_populates="reservations",
        lazy="raise",
        foreign_keys="Reservation.student_id",
    )
