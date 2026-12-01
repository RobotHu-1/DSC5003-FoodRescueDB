import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import case, cast, exists, func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_role
from app.database import get_db
from app.models import (
    FoodBatch,
    FoodBatchStatus,
    Reservation,
    ReservationStatus,
    User,
    UserRole,
)
from app.schemas import (
    ReservationCollect,
    ReservationCreate,
    ReservationRead,
)


router = APIRouter(prefix="/reservations", tags=["reservations"])

_CODE_ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"  # Digits and uppercase letters, excluding 0, 1, O, I, and L.


def _generate_pickup_code() -> str:
    """Six-character code (digits + uppercase letters, ambiguous chars removed)."""
    return "".join(secrets.choice(_CODE_ALPHABET) for _ in range(6))


def _reservation_for_view(
    reservation: Reservation,
    current_user: User,
) -> ReservationRead:
    """Return a response without mutating the ORM object.

    Pickup codes are secrets owned by the student. Providers verify a code
    supplied by the student at collection time; admins never need the code.
    """
    response = ReservationRead.model_validate(reservation)
    if current_user.role != UserRole.STUDENT:
        return response.model_copy(update={"pickup_code": None})
    return response


@router.post("", response_model=ReservationRead, status_code=status.HTTP_201_CREATED)
def create_reservation(
    reservation_data: ReservationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("student")),
):
    student_id = current_user.id
    acting_as = None

    now = datetime.now(timezone.utc)

    # Atomic conditional decrement (no SELECT ... FOR UPDATE).
    result = db.execute(
        update(FoodBatch)
        .where(
            FoodBatch.id == reservation_data.food_batch_id,
            FoodBatch.status == FoodBatchStatus.AVAILABLE,
            FoodBatch.quantity_available >= 1,
            FoodBatch.pickup_end > now,
        )
        .values(
            quantity_available=FoodBatch.quantity_available - 1,
            status=cast(
                case(
                    (
                        FoodBatch.quantity_available - 1 == 0,
                        FoodBatchStatus.EXHAUSTED.value,
                    ),
                    else_=FoodBatchStatus.AVAILABLE.value,
                ),
                FoodBatch.status.type,
            ),
            updated_at=now,
        )
        .returning(FoodBatch.id)
    )
    if result.first() is None:
        db.rollback()
        batch = db.get(FoodBatch, reservation_data.food_batch_id)
        if batch is None:
            raise HTTPException(status_code=404, detail="Food batch not found")
        if batch.status != FoodBatchStatus.AVAILABLE:
            raise HTTPException(status_code=409, detail="Food batch is not available")
        if batch.quantity_available < 1:
            raise HTTPException(status_code=409, detail="Insufficient available quantity")
        raise HTTPException(status_code=409, detail="Food batch pickup window has ended")

    for _ in range(3):
        code = _generate_pickup_code()
        stmt = (
            pg_insert(Reservation)
            .values(
                food_batch_id=reservation_data.food_batch_id,
                student_id=student_id,
                pickup_code=code,
                status=ReservationStatus.RESERVED,
                created_by_user_id=current_user.id,
                acting_as_user_id=acting_as,
            )
            .on_conflict_do_nothing(index_elements=["pickup_code"])
            .returning(Reservation.id)
        )
        try:
            row = db.execute(stmt).first()
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Student already reserved this batch",
            ) from None
        if row is not None:
            db.commit()
            return db.get(Reservation, row.id)

    db.rollback()
    raise HTTPException(status_code=409, detail="System busy, please try again")


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    student_id: int | None = Query(default=None, gt=0),
    provider_id: int | None = Query(default=None, gt=0),
    reservation_status: ReservationStatus | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now(timezone.utc)
    # Lazy-update expired reservations so lists show the correct status.
    db.execute(
        update(Reservation)
        .where(
            Reservation.status == ReservationStatus.RESERVED,
            exists().where(
                (FoodBatch.id == Reservation.food_batch_id)
                & (FoodBatch.pickup_end <= now)
            ),
        )
        .values(status=ReservationStatus.EXPIRED, updated_at=now)
    )
    db.commit()

    query = select(Reservation)
    if current_user.role == UserRole.STUDENT:
        query = query.where(Reservation.student_id == current_user.id)
    if student_id is not None:
        query = query.where(Reservation.student_id == student_id)
    if current_user.role == UserRole.PROVIDER or provider_id is not None:
        query = query.join(FoodBatch)
        if current_user.role == UserRole.PROVIDER:
            query = query.where(FoodBatch.provider_id == current_user.id)
        if provider_id is not None:
            query = query.where(FoodBatch.provider_id == provider_id)
    if reservation_status is not None:
        query = query.where(Reservation.status == reservation_status)
    query = query.order_by(Reservation.created_at.desc(), Reservation.id.desc())
    reservations = list(db.scalars(query).all())
    return [_reservation_for_view(r, current_user) for r in reservations]


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reservation = db.get(Reservation, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    # Only the owner student, the owning provider, or an admin may view it.
    if current_user.role == UserRole.STUDENT and reservation.student_id != current_user.id:
        raise HTTPException(status_code=404, detail="Reservation not found")
    if current_user.role == UserRole.PROVIDER:
        batch = db.get(FoodBatch, reservation.food_batch_id)
        if batch.provider_id != current_user.id:
            raise HTTPException(status_code=404, detail="Reservation not found")
    return _reservation_for_view(reservation, current_user)


@router.post("/{reservation_id}/collect", response_model=ReservationRead)
def collect_reservation(
    reservation_id: int,
    action: ReservationCollect,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("provider")),
):
    now = datetime.now(timezone.utc)
    code = action.pickup_code.strip()

    conditions = [
        Reservation.id == reservation_id,
        Reservation.pickup_code == code,
        Reservation.status == ReservationStatus.RESERVED,
        exists().where(
            (FoodBatch.id == Reservation.food_batch_id)
            & (FoodBatch.pickup_start <= now)
            & (FoodBatch.pickup_end > now)
        ),
        exists().where(
            (FoodBatch.id == Reservation.food_batch_id)
            & (FoodBatch.provider_id == current_user.id)
        ),
    ]

    result = db.execute(
        update(Reservation)
        .where(*conditions)
        .values(
            status=ReservationStatus.COLLECTED,
            collected_at=now,
            updated_at=func.now(),
        )
        .returning(Reservation.id)
    )
    if result.first() is not None:
        db.commit()
        return _reservation_for_view(db.get(Reservation, reservation_id), current_user)

    db.rollback()
    reservation = db.get(Reservation, reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    if reservation.pickup_code != code:
        raise HTTPException(status_code=403, detail="Invalid pickup code")
    if reservation.status != ReservationStatus.RESERVED:
        raise HTTPException(status_code=409, detail="Reservation is no longer active")
    batch = db.get(FoodBatch, reservation.food_batch_id)
    if batch.provider_id != current_user.id:
        raise HTTPException(status_code=403, detail="Provider does not own this batch")
    if batch.pickup_start > now:
        raise HTTPException(status_code=409, detail="Pickup window has not started")
    if batch.pickup_end <= now:
        reservation.status = ReservationStatus.EXPIRED
        reservation.updated_at = now
        db.commit()
        raise HTTPException(status_code=409, detail="Pickup window has ended")
    raise HTTPException(status_code=409, detail="Pickup window has ended")
